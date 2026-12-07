"""YouTube Shorts upload for Mía và Nóc (channel @MiaVaNoc).

Each video is uploaded as *private* with publishAt = its time slot, so YouTube makes it public
at the same minute Facebook does. Turned off (returns None) until the three secrets exist:
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN  (see SETUP.md → YouTube).
"""
import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

SERIES_NAME = {"hoc-ngoan": "Mía học ngoan", "funny": "Nhà có Nóc", "bo-hay-me": "Bố hay Mẹ?"}
TAGS = ["Mía và Nóc", "MiaVaNoc", "hoạt hình", "hoạt hình gia đình", "dạy con", "gia đình", "chó poodle", "shorts"]


def enabled() -> bool:
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def _flag(name: str, default: str) -> bool:
    return os.environ.get(name, default).strip().lower() in ("1", "true", "yes")


SHORTS_MAX = 180   # YouTube only counts videos up to 3 minutes as Shorts


def made_for_kids() -> bool:
    return _flag("YT_MADE_FOR_KIDS", "false")


def duration(video: Path) -> float:
    """Length in seconds (0 when ffprobe can't tell)."""
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(video)],
                             capture_output=True, text=True, check=True).stdout
        return float(json.loads(out)["format"]["duration"])
    except Exception:
        return 0.0


class YouTube:
    def __init__(self):
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
                            token_uri="https://oauth2.googleapis.com/token",
                            client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
        self.yt = build("youtube", "v3", credentials=creds, cache_discovery=False)

    @staticmethod
    def texts(ep_data: dict, short: bool = True) -> tuple[str, str]:
        """Title (max 100 chars) and description for one episode script."""
        series = SERIES_NAME.get(ep_data.get("series", ""), "Mía và Nóc")
        title = f"{ep_data.get('title', '').strip()} | {series}" + (" #shorts" if short else "")
        if len(title) > 100:
            title = title[:97] + "..."
        desc = (ep_data.get("caption", "").strip() + "\n\n"
                "Mía và Nóc — chuyện nhà Mía (3 tuổi), bố Ỉn, mẹ Heo và chú poodle Nóc.\n"
                "Tập mới mỗi ngày lúc 7h, 12h và 18h. Đăng ký kênh để không bỏ lỡ nhé! 🐷🐶")
        return title.replace("<", "").replace(">", ""), desc.replace("<", "").replace(">", "")

    def upload(self, video: Path, ep_data: dict, when: datetime, thumb: Path | None = None) -> str:
        from googleapiclient.errors import HttpError
        from googleapiclient.http import MediaFileUpload
        short = duration(video) <= SHORTS_MAX   # 0 (unknown) counts as a Short
        title, desc = self.texts(ep_data, short)
        tags = TAGS if short else [t for t in TAGS if t != "shorts"]
        body = {
            "snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "1",  # Film & Animation
                        "defaultLanguage": "vi", "defaultAudioLanguage": "vi"},
            "status": {"privacyStatus": "private", "publishAt": when.isoformat(),
                       "selfDeclaredMadeForKids": made_for_kids(),
                       "containsSyntheticMedia": _flag("AI_LABEL", "true")},
        }
        media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=4 * 1024 * 1024, resumable=True)
        req = self.yt.videos().insert(part="snippet,status", body=body, media_body=media)
        resp, tries = None, 0
        while resp is None:
            try:
                _, resp = req.next_chunk()
            except HttpError as e:
                if e.resp.status in (500, 502, 503, 504) and tries < 5:
                    tries += 1
                    time.sleep(2 ** tries)
                    continue
                raise
        vid = resp["id"]
        if thumb and Path(thumb).exists():
            try:
                self.yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb), mimetype="image/jpeg")).execute()
            except HttpError as e:
                # Usually: channel not phone-verified yet (youtube.com/verify). The video is still fine.
                print(f"::warning::YouTube cover not set for {vid} ({e.resp.status}). Verify the channel at youtube.com/verify.")
        return vid

    def sync_status(self, ids: list[str], lines: list[str]) -> None:
        """Bring already-uploaded videos in line with YT_MADE_FOR_KIDS, and report videos that are
        stuck private after their publish time (usually: the Google project is not audited, so
        YouTube locks API uploads as private)."""
        want_kids = made_for_kids()
        now = time.time()
        stuck, fixed = [], 0
        for i in range(0, len(ids), 50):
            resp = self.yt.videos().list(part="status", id=",".join(ids[i:i + 50])).execute()
            for item in resp.get("items", []):
                st = item["status"]
                pub = st.get("publishAt")
                if st.get("privacyStatus") == "private" and (
                        not pub or datetime.fromisoformat(pub.replace("Z", "+00:00")).timestamp() < now - 3600):
                    stuck.append(item["id"])
                if st.get("madeForKids") != want_kids:
                    new = {"privacyStatus": st["privacyStatus"], "selfDeclaredMadeForKids": want_kids}
                    for k in ("publishAt", "embeddable", "license", "publicStatsViewable", "containsSyntheticMedia"):
                        if k in st and (k != "publishAt" or st["privacyStatus"] == "private"):
                            new[k] = st[k]
                    try:
                        self.yt.videos().update(part="status", body={"id": item["id"], "status": new}).execute()
                        fixed += 1
                    except Exception as e:
                        lines.append(f"- ⚠️ YouTube {item['id']}: could not change 'made for kids': {str(e)[:150]}")
        if fixed:
            lines.append(f"- 👶 YouTube: set 'made for kids' = {want_kids} on {fixed} older video(s)")
        if stuck:
            lines.append(f"- 🔒 YouTube: {len(stuck)} video(s) still PRIVATE after their publish time — "
                         "probably 'Locked as private' (Google project not audited). Publish them in YouTube Studio "
                         "or send the YouTube API audit form. e.g. " + ", ".join(f"https://youtu.be/{v}" for v in stuck[:3]))

    def delete(self, video_id: str) -> None:
        self.yt.videos().delete(id=video_id).execute()


def connect():
    """YouTube client, or None when the secrets are not set or the login fails (Facebook keeps working)."""
    if not enabled():
        return None
    try:
        return YouTube()
    except Exception as e:
        print(f"::warning::YouTube login failed, skipping YouTube: {e}")
        return None
