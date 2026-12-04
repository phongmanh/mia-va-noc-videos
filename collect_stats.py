"""Save how every posted episode is doing, so the nightly script writer can learn from real viewers.

Reads state/made.json (Facebook video_id + YouTube youtube_id of each episode) and writes
state/stats.json: plays, reach, average watch time, likes, comments and shares per episode.
Only reads from Facebook and YouTube; it never changes a post.

Needs FB_PAGE_TOKEN (and YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN for YouTube).
A metric the API refuses is simply left out, so one missing permission never breaks the run.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).parent
MADE = ROOT / "state" / "made.json"
OUT = ROOT / "state" / "stats.json"
GRAPH = f"https://graph.facebook.com/{os.environ.get('GRAPH_VERSION', 'v25.0')}"

# Reels insights (each asked for on its own, so an unsupported one doesn't break the others).
FB_METRICS = {
    "blue_reels_play_count": "plays",
    "post_impressions_unique": "reach",
    "post_video_avg_time_watched": "avg_watch_ms",
    "post_video_followers": "new_followers",
}


def fb_stats(video_id: str, token: str) -> dict:
    out: dict = {}
    for metric, name in FB_METRICS.items():
        try:
            r = requests.get(f"{GRAPH}/{video_id}/video_insights",
                             params={"metric": metric, "access_token": token}, timeout=30)
            data = r.json().get("data") or []
            if r.ok and data:
                value = (data[0].get("values") or [{}])[0].get("value")
                if isinstance(value, (int, float)):
                    out[name] = value
        except (requests.RequestException, ValueError):
            pass
    try:
        r = requests.get(f"{GRAPH}/{video_id}", timeout=30, params={
            "fields": "likes.summary(true).limit(0),comments.summary(true).limit(0)", "access_token": token})
        if r.ok:
            j = r.json()
            out["likes"] = j.get("likes", {}).get("summary", {}).get("total_count")
            out["comments"] = j.get("comments", {}).get("summary", {}).get("total_count")
    except (requests.RequestException, ValueError):
        pass
    return {k: v for k, v in out.items() if v is not None}


def yt_stats(ids: list[str]) -> dict[str, dict]:
    if not ids or not all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")):
        return {}
    from youtube import YouTube
    yt = YouTube().yt
    result: dict[str, dict] = {}
    for i in range(0, len(ids), 50):
        resp = yt.videos().list(part="statistics", id=",".join(ids[i:i + 50])).execute()
        for item in resp.get("items", []):
            s = item.get("statistics", {})
            result[item["id"]] = {k: int(s[k]) for k in ("viewCount", "likeCount", "commentCount") if k in s}
    return result


def main() -> None:
    made = json.loads(MADE.read_text(encoding="utf-8"))
    token = os.environ.get("FB_PAGE_TOKEN", "")
    now = datetime.now(timezone.utc)
    yt = {}
    try:
        yt = yt_stats([m["youtube_id"] for m in made.values() if m.get("youtube_id")])
    except Exception as e:  # YouTube is a bonus; Facebook stats are still saved
        print("YouTube stats skipped:", e)

    episodes = {}
    for ep_id, m in made.items():
        slot = datetime.fromisoformat(m["slot"]) if m.get("slot") else None
        if not slot or slot > now:
            continue  # not posted yet
        script = ROOT / "episodes" / f"{ep_id}.json"
        meta = json.loads(script.read_text(encoding="utf-8")) if script.exists() else {}
        row = {
            "series": meta.get("series"),
            "title": meta.get("title"),
            "posted": m["slot"],
            "age_hours": round((now - slot).total_seconds() / 3600, 1),
            "length_s": round(sum(s.get("length", 0) for s in meta.get("scenes", []))),
        }
        if token and m.get("video_id"):
            row["facebook"] = fb_stats(m["video_id"], token)
        if m.get("youtube_id") in yt:
            row["youtube"] = yt[m["youtube_id"]]
        episodes[ep_id] = row

    OUT.write_text(json.dumps({"updated": now.isoformat(timespec="seconds"), "episodes": episodes},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Saved stats for {len(episodes)} posted episodes.")


if __name__ == "__main__":
    main()
