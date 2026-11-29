"""YouTube Shorts upload for Mía và Nóc (channel @MiaVaNoc).

Each video is uploaded as *private* with publishAt = its time slot, so YouTube makes it public
at the same minute Facebook does. Turned off (returns None) until the three secrets exist:
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN  (see SETUP.md → YouTube).
"""
import os
import time
from datetime import datetime
from pathlib import Path

SERIES_NAME = {"hoc-ngoan": "Mía học ngoan", "funny": "Nhà có Nóc", "bo-hay-me": "Bố hay Mẹ?"}
TAGS = ["Mía và Nóc", "MiaVaNoc", "hoạt hình", "hoạt hình gia đình", "dạy con", "gia đình", "chó poodle", "shorts"]


def enabled() -> bool:
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def _flag(name: str, default: str) -> bool:
    return os.environ.get(name, default).strip().lower() in ("1", "true", "yes")


class YouTube:
    def __init__(self):
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
                            token_uri="https://oauth2.googleapis.com/token",
                            client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
        self.yt = build("youtube", "v3", credentials=creds, cache_discovery=False)

    @staticmethod
    def texts(ep_data: dict) -> tuple[str, str]:
        """Title (max 100 chars) and description for one episode script."""
        series = SERIES_NAME.get(ep_data.get("series", ""), "Mía và Nóc")
        title = f"{ep_data.get('title', '').strip()} | {series} #shorts"
        if len(title) > 100:
            title = title[:97] + "..."
        desc = (ep_data.get("caption", "").strip() + "\n\n"
                "Mía và Nóc — chuyện nhà Mía (3 tuổi), bố Ỉn, mẹ Heo và chú poodle Nóc.\n"
                "Tập mới mỗi ngày lúc 7h, 12h và 18h. Đăng ký kênh để không bỏ lỡ nhé! 🐷🐶")
        return title.replace("<", "").replace(">", ""), desc.replace("<", "").replace(">", "")

    def upload(self, video: Path, ep_data: dict, when: datetime, thumb: Path | None = None) -> str:
        from googleapiclient.errors import HttpError
        from googleapiclient.http import MediaFileUpload
        title, desc = self.texts(ep_data)
        body = {
            "snippet": {"title": title, "description": desc, "tags": TAGS, "categoryId": "1",  # Film & Animation
                        "defaultLanguage": "vi", "defaultAudioLanguage": "vi"},
            "status": {"privacyStatus": "private", "publishAt": when.isoformat(),
                       "selfDeclaredMadeForKids": _flag("YT_MADE_FOR_KIDS", "true"),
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
