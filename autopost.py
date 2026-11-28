#!/usr/bin/env python3
"""
Mía và Nóc — schedule finished videos on the Facebook Page at fixed times every day.

Where videos come from (--source):
  both     (default on GitHub)  the repo's `queue/` folder + files on the GitHub Release with tag `queue`
  release                       only the GitHub Release with tag `queue`
  local                         only the local `queue/` folder

Videos are posted in file-name order: 001_xxx.mp4, 002_xxx.mp4 ...
Caption, first match wins:
  captions/<name>.txt in the repo  ->  <name>.txt attached next to the video  ->  captions/default.txt

Commands:
  python autopost.py plan              show which video goes to which time (uploads nothing)
  python autopost.py schedule          upload + let Facebook publish at the right time
  python autopost.py status            show booked posts

Facebook keeps the schedule itself, so nothing needs to run at 7:00 / 12:00 / 18:00.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
QUEUE_DIR = ROOT / "queue"
DONE_DIR = ROOT / "done"
CAPTIONS_DIR = ROOT / "captions"
STATE_FILE = ROOT / "state" / "booked.json"
VIDEO_EXT = {".mp4", ".mov", ".m4v"}
RELEASE_TAG = "queue"

MIN_LEAD = timedelta(minutes=20)   # Facebook needs at least 10 minutes
FB_MAX_DAYS = 29                   # Facebook allows at most 30 days ahead


# ---------------------------------------------------------------- config ---

def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


@dataclass
class Config:
    page_id: str
    token: str
    times: list[dtime]
    tz: ZoneInfo
    post_type: str
    days_ahead: int
    graph_version: str
    ai_label: bool

    @staticmethod
    def load(need_token: bool) -> "Config":
        load_env(ROOT / ".env")
        e = os.environ
        page_id, token = e.get("FB_PAGE_ID", ""), e.get("FB_PAGE_TOKEN", "")
        if need_token and not (page_id and token):
            sys.exit("ERROR: FB_PAGE_ID and FB_PAGE_TOKEN are not set (GitHub Secrets or .env). See SETUP.md.")
        times = []
        for t in e.get("POST_TIMES", "07:00,12:00,18:00").split(","):
            h, m = t.strip().split(":")
            times.append(dtime(int(h), int(m)))
        post_type = e.get("POST_TYPE", "reel").lower()
        if post_type not in ("reel", "video"):
            sys.exit("ERROR: POST_TYPE must be 'reel' or 'video'.")
        return Config(page_id, token, sorted(times),
                      ZoneInfo(e.get("TIMEZONE", "Asia/Ho_Chi_Minh")), post_type,
                      min(int(e.get("DAYS_AHEAD", "3")), FB_MAX_DAYS),
                      e.get("GRAPH_VERSION", "v25.0"),
                      e.get("AI_LABEL", "true").lower() == "true")


# ----------------------------------------------------------------- state ---

def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"booked": []}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def free_slots(cfg: Config, booked: set[str], now: datetime) -> list[datetime]:
    out = []
    last = now + timedelta(days=cfg.days_ahead)
    for d in range(cfg.days_ahead + 1):
        date = (now + timedelta(days=d)).date()
        for t in cfg.times:
            slot = datetime.combine(date, t, tzinfo=cfg.tz)
            if now + MIN_LEAD <= slot <= last and slot.isoformat() not in booked:
                out.append(slot)
    return out


# --------------------------------------------------------------- sources ---

@dataclass
class Item:
    name: str            # file name, e.g. 001_vase.mp4
    caption_asset: object | None = None
    asset: object | None = None
    path: Path | None = None

    @property
    def stem(self) -> str:
        return Path(self.name).stem


class LocalSource:
    def list(self) -> list[Item]:
        QUEUE_DIR.mkdir(exist_ok=True)
        items = []
        for p in sorted(QUEUE_DIR.iterdir()):
            if p.suffix.lower() in VIDEO_EXT:
                txt = p.with_suffix(".txt")
                items.append(Item(p.name, caption_asset=txt if txt.exists() else None, path=p))
        return items

    def attached_caption(self, item: Item) -> str | None:
        return item.caption_asset.read_text(encoding="utf-8").strip() if item.caption_asset else None

    def fetch(self, item: Item) -> Path:
        return item.path

    def done(self, item: Item) -> None:
        if os.environ.get("GITHUB_ACTIONS"):   # on GitHub: remove from the repo (the workflow commits it)
            item.path.unlink()
            if item.caption_asset:
                item.caption_asset.unlink()
            return
        DONE_DIR.mkdir(exist_ok=True)
        shutil.move(str(item.path), DONE_DIR / item.name)
        if item.caption_asset:
            shutil.move(str(item.caption_asset), DONE_DIR / item.caption_asset.name)


class BothSource:
    """GitHub default: videos committed to queue/ in the repo + files on the `queue` release."""

    def __init__(self):
        self.local, self.release = LocalSource(), ReleaseSource()

    def _src(self, item: Item):
        return self.local if item.path else self.release

    def list(self) -> list[Item]:
        return sorted(self.local.list() + self.release.list(), key=lambda i: i.name)

    def attached_caption(self, item: Item):
        return self._src(item).attached_caption(item)

    def fetch(self, item: Item) -> Path:
        return self._src(item).fetch(item)

    def done(self, item: Item) -> None:
        self._src(item).done(item)


class ReleaseSource:
    """Videos attached to the GitHub Release with tag `queue` (draft or published)."""

    def __init__(self):
        import requests
        self.http = requests
        self.repo = os.environ.get("GITHUB_REPOSITORY") or sys.exit("ERROR: GITHUB_REPOSITORY not set.")
        token = os.environ.get("GITHUB_TOKEN") or sys.exit("ERROR: GITHUB_TOKEN not set.")
        self.api = f"https://api.github.com/repos/{self.repo}"
        self.h = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
        self.tmp = Path(tempfile.mkdtemp(prefix="queue-"))

    def _release(self) -> dict | None:
        r = self.http.get(f"{self.api}/releases", headers=self.h, params={"per_page": 100}, timeout=60)
        r.raise_for_status()
        return next((x for x in r.json() if x["tag_name"] == RELEASE_TAG), None)

    def list(self) -> list[Item]:
        rel = self._release()
        if not rel:
            print(f"::warning::No release with tag '{RELEASE_TAG}' yet. See SETUP.md step 3.")
            return []
        assets, page = [], 1
        while True:
            r = self.http.get(f"{self.api}/releases/{rel['id']}/assets", headers=self.h,
                              params={"per_page": 100, "page": page}, timeout=60)
            r.raise_for_status()
            batch = r.json()
            assets += batch
            if len(batch) < 100:
                break
            page += 1
        txts = {Path(a["name"]).stem: a for a in assets if a["name"].lower().endswith(".txt")}
        vids = sorted((a for a in assets if Path(a["name"]).suffix.lower() in VIDEO_EXT), key=lambda a: a["name"])
        return [Item(a["name"], caption_asset=txts.get(Path(a["name"]).stem), asset=a) for a in vids]

    def _download(self, asset: dict, dest: Path) -> Path:
        h = dict(self.h, Accept="application/octet-stream")
        with self.http.get(asset["url"], headers=h, stream=True, timeout=600) as r:
            r.raise_for_status()
            with dest.open("wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
        return dest

    def attached_caption(self, item: Item) -> str | None:
        if not item.caption_asset:
            return None
        p = self._download(item.caption_asset, self.tmp / item.caption_asset["name"])
        return p.read_text(encoding="utf-8").strip()

    def fetch(self, item: Item) -> Path:
        return self._download(item.asset, self.tmp / item.name)

    def done(self, item: Item) -> None:
        for a in (item.asset, item.caption_asset):
            if a:
                self.http.delete(f"{self.api}/releases/assets/{a['id']}", headers=self.h, timeout=60).raise_for_status()
        (self.tmp / item.name).unlink(missing_ok=True)


def caption_for(item: Item, source) -> str:
    repo_txt = CAPTIONS_DIR / f"{item.stem}.txt"
    if repo_txt.exists():
        return repo_txt.read_text(encoding="utf-8").strip()
    attached = source.attached_caption(item)
    if attached is not None:
        return attached
    default = CAPTIONS_DIR / "default.txt"
    return default.read_text(encoding="utf-8").strip() if default.exists() else ""


# ------------------------------------------------------------- Facebook ---

class Facebook:
    def __init__(self, cfg: Config):
        import requests
        self.http, self.cfg = requests, cfg
        self.graph = f"https://graph.facebook.com/{cfg.graph_version}"

    def _ok(self, r):
        if not r.ok:
            raise RuntimeError(f"Facebook error {r.status_code}: {r.text[:500]}")
        return r.json()

    def _with_ai_label(self, send, data: dict):
        """Meta asks for an AI label on AI-made content. Retry without it if refused."""
        if self.cfg.ai_label:
            data["is_ai_generated"] = "true"
        r = send(data)
        if not r.ok and "is_ai_generated" in r.text:
            print("::warning::Facebook refused is_ai_generated; add the AI label in Meta Business Suite.")
            data.pop("is_ai_generated")
            r = send(data)
        return self._ok(r)

    def set_thumbnail(self, video_id: str, image: Path) -> bool:
        """Use our own cover image for a video/reel. Never fatal."""
        try:
            with image.open("rb") as f:
                self._ok(self.http.post(f"{self.graph}/{video_id}/thumbnails", timeout=120,
                                        data={"access_token": self.cfg.token, "is_preferred": "true"},
                                        files={"source": (image.name, f, "image/jpeg")}))
            return True
        except Exception as e:
            print(f"::warning::Cover image not set for {video_id}: {str(e)[:200]}")
            return False

    def reel(self, video: Path, caption: str, when: datetime, thumb: Path | None = None) -> str:
        url = f"{self.graph}/{self.cfg.page_id}/video_reels"
        tok = self.cfg.token
        start = self._ok(self.http.post(url, data={"upload_phase": "start", "access_token": tok}, timeout=60))
        vid = start["video_id"]
        with video.open("rb") as f:
            self._ok(self.http.post(
                f"https://rupload.facebook.com/video-upload/{self.cfg.graph_version}/{vid}", data=f, timeout=1800,
                headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(video.stat().st_size)}))
        if thumb:
            self.set_thumbnail(vid, thumb)
        self._with_ai_label(lambda d: self.http.post(url, data=d, timeout=120), {
            "upload_phase": "finish", "video_id": vid, "access_token": tok,
            "video_state": "SCHEDULED", "scheduled_publish_time": str(int(when.timestamp())),
            "description": caption})
        return vid

    def video(self, video: Path, caption: str, when: datetime, thumb: Path | None = None) -> str:
        url = f"https://graph-video.facebook.com/{self.cfg.graph_version}/{self.cfg.page_id}/videos"

        def send(d):
            with video.open("rb") as f:
                return self.http.post(url, data=d, timeout=1800,
                                      files={"source": (video.name, f, "video/mp4")})
        vid = self._with_ai_label(send, {
            "access_token": self.cfg.token, "description": caption, "published": "false",
            "scheduled_publish_time": str(int(when.timestamp()))})["id"]
        if thumb:
            self.set_thumbnail(vid, thumb)
        return vid

    def delete(self, video_id: str) -> None:
        """Remove a (scheduled) video from the Page."""
        self._ok(self.http.delete(f"{self.graph}/{video_id}", params={"access_token": self.cfg.token}, timeout=60))

    def schedule(self, video: Path, caption: str, when: datetime, thumb: Path | None = None) -> str:
        return (self.reel if self.cfg.post_type == "reel" else self.video)(video, caption, when, thumb)


# ------------------------------------------------------------- commands ---

def fmt(s: datetime) -> str:
    return s.strftime("%a %d/%m %H:%M")


def summary(lines: list[str]) -> None:
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")


def run(cfg: Config, source, dry: bool, limit: int | None) -> None:
    state = load_state()
    now = datetime.now(cfg.tz)
    items = source.list()
    slots = free_slots(cfg, {b["slot"] for b in state["booked"]}, now)
    plan = list(zip(items, slots))
    if limit:
        plan = plan[:limit]

    print(f"Post type: {cfg.post_type} | times: {', '.join(t.strftime('%H:%M') for t in cfg.times)} "
          f"| filling {cfg.days_ahead} days ahead | {len(items)} video(s) waiting\n")
    lines = [f"### Mía và Nóc — {'plan (dry run)' if dry else 'scheduled'}", ""]
    if not plan:
        msg = "Nothing to do: all slots are booked." if items else "Queue is EMPTY — add videos (SETUP.md step 3)."
        print(msg)
        lines.append(f"- {msg}")

    fb = None if dry else Facebook(cfg)
    ok = 0
    for item, slot in plan:
        cap = caption_for(item, source)
        if dry:
            print(f"  {fmt(slot)}  <-  {item.name}   | {cap.replace(chr(10), ' ')[:60]}")
            lines.append(f"- {fmt(slot)} ← `{item.name}`")
            continue
        print(f"Uploading {item.name} for {fmt(slot)} ...", end=" ", flush=True)
        try:
            vid = fb.schedule(source.fetch(item), cap, slot)
        except Exception as e:
            print(f"FAILED\n    {e}")
            lines.append(f"- ❌ {fmt(slot)} `{item.name}`: {str(e)[:200]}")
            continue
        state["booked"].append({"slot": slot.isoformat(), "file": item.name, "video_id": vid})
        save_state(state)          # save after each video so nothing is lost
        source.done(item)
        print(f"OK (id {vid})")
        lines.append(f"- ✅ {fmt(slot)} ← `{item.name}` (id {vid})")
        ok += 1
        time.sleep(2)

    left = len(items) - (ok if not dry else len(plan))
    days_left = left / max(len(cfg.times), 1)
    lines += ["", f"Videos still waiting: **{left}** (≈ {days_left:.1f} days)"]
    if days_left < 2:
        lines.append("⚠️ Queue is low — add new episodes soon.")
        print("::warning::Queue is low — add new episodes soon.")
    summary(lines)
    if not dry and plan and ok == 0:
        sys.exit(1)


def status(cfg: Config) -> None:
    now = datetime.now(cfg.tz)
    up = sorted((b for b in load_state()["booked"] if datetime.fromisoformat(b["slot"]) > now),
                key=lambda b: b["slot"])
    for b in up:
        print(f"  {fmt(datetime.fromisoformat(b['slot']))}  {b['file']}  (id {b['video_id']})")
    print(f"{len(up)} upcoming post(s) booked.")


def main() -> None:
    p = argparse.ArgumentParser(description="Schedule Mía và Nóc videos on Facebook.")
    p.add_argument("cmd", choices=["plan", "schedule", "status"])
    p.add_argument("--source", choices=["local", "release", "both"],
                   default="both" if os.environ.get("GITHUB_ACTIONS") else "local")
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    cfg = Config.load(need_token=(a.cmd == "schedule"))
    if a.cmd == "status":
        return status(cfg)
    source = {"release": ReleaseSource, "both": BothSource, "local": LocalSource}[a.source]()
    run(cfg, source, dry=(a.cmd == "plan"), limit=a.limit)


if __name__ == "__main__":
    main()
