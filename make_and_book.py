#!/usr/bin/env python3
"""Nightly: for each free 07:00 / 12:00 / 18:00 slot, render the next episode script of that slot's series
and book it on the Facebook Page. Records what was made in state/made.json.
When the YouTube secrets are set, every episode also goes to youtube.com/@MiaVaNoc as a Short that
goes public at the same slot; episodes booked before that get uploaded too (YT_BACKFILL per run).

  python make_and_book.py            render + book (needs FB_PAGE_ID / FB_PAGE_TOKEN)
  python make_and_book.py --dry-run  only render the videos that would be booked (into out/)
"""
import argparse
import json
import os
from datetime import datetime
from pathlib import Path

import autopost
import youtube
from engine.episode import RULES, Episode, Renderer

ROOT = Path(__file__).resolve().parent
MADE = ROOT / "state" / "made.json"
REMAKE = ROOT / "state" / "remake.txt"
EPISODES = ROOT / "episodes"


# Test asked for by Liam (24 Dec 2026): is it the 07:00 slot or the hoc-ngoan series that wins on YouTube?
# On these days (first and last included) 07:00 and 18:00 trade series; after that the normal plan returns.
SWAP_DAYS = ("2026-12-28", "2027-01-03")


def slot_series(day=None):
    """Series of each posting time on this day (YYYY-MM-DD)."""
    raw = os.environ.get("SLOT_SERIES", "07:00=hoc-ngoan,12:00=funny,18:00=bo-hay-me")
    ss = dict(p.split("=") for p in raw.split(","))
    if day and SWAP_DAYS[0] <= day <= SWAP_DAYS[1]:
        ss["07:00"], ss["18:00"] = ss["18:00"], ss["07:00"]
    return ss


def load_made():
    return json.loads(MADE.read_text(encoding="utf-8")) if MADE.exists() else {}


def post_on(p):
    """An episode's "post_on" date (YYYY-MM-DD, Vietnam time) or None: holiday stories wait for their day."""
    return json.loads(p.read_text(encoding="utf-8")).get("post_on")


def pick(series, made, taken, urgent=False, day=None):
    """Next unmade script of this series (file-name order). An episode with "post_on" is held until
    that day and goes first on it. Another series only when the slot is less than 18 hours away
    (urgent), so a slot is never left empty at the last moment."""
    day = day.isoformat() if day else None
    files = sorted(p for p in EPISODES.glob("*.json"))
    todo = [p for p in files if p.stem not in made and p.stem not in taken]
    mine = [p for p in todo if json.loads(p.read_text(encoding="utf-8")).get("series") == series]
    for p in mine:                                   # a holiday story booked for this very day
        if day and post_on(p) == day:
            return p
    for p in mine:                                   # otherwise the next one that is not held
        if not (day and post_on(p) and post_on(p) > day):
            return p
    free = [p for p in todo if not (day and post_on(p) and post_on(p) > day)]
    return free[0] if (free and urgent) else None


def remake(cfg, state, made, fb, yt, lines):
    """Episodes listed in state/remake.txt: delete their scheduled Facebook post and make them again."""
    if not REMAKE.exists():
        return
    ids = [l.strip() for l in REMAKE.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    if not ids:
        return
    now = datetime.now(cfg.tz)
    for eid in ids:
        m = made.get(eid)
        if not m:
            lines.append(f"- remake `{eid}`: not booked yet, nothing to delete")
            continue
        slot = datetime.fromisoformat(m["slot"])
        if slot <= now + autopost.MIN_LEAD:
            lines.append(f"- remake `{eid}`: already posted (or too close), kept")
            continue
        if fb:
            try:
                fb.delete(m["video_id"])
            except Exception as e:
                lines.append(f"- ❌ remake `{eid}`: could not delete post {m['video_id']}: {str(e)[:150]}")
                continue
        if fb and m.get("youtube_id"):
            if not yt:
                lines.append(f"- ⚠️ remake `{eid}`: YouTube not connected, delete https://youtu.be/{m['youtube_id']} by hand")
            else:
                try:
                    yt.delete(m["youtube_id"])
                except Exception as e:
                    lines.append(f"- ⚠️ remake `{eid}`: could not delete YouTube {m['youtube_id']}: {str(e)[:150]}")
        state["booked"] = [b for b in state["booked"] if b["slot"] != m["slot"]]
        del made[eid]
        lines.append(f"- ♻️ `{eid}`: removed the post at {autopost.fmt(slot)}, making it again")
    if fb:
        autopost.save_state(state)
        MADE.write_text(json.dumps(made, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        REMAKE.write_text("# Episode ids to delete from Facebook and make again (one per line). Emptied after each run.\n",
                          encoding="utf-8")


def add_covers(cfg, made, fb, lines):
    """Booked episodes from before covers existed: give them the end-card cover now."""
    now = datetime.now(cfg.tz)
    for eid, m in made.items():
        path = EPISODES / f"{eid}.json"
        if m.get("cover") or not path.exists() or datetime.fromisoformat(m["slot"]) <= now:
            continue
        ep = Episode(path)
        if ep.check()[0]:
            continue
        thumb = Renderer(ep).thumbnail(ROOT / "out" / f"{eid}.jpg")
        if fb and fb.set_thumbnail(m["video_id"], thumb):
            m["cover"] = True
            lines.append(f"- 🖼️ cover added to `{eid}` ({autopost.fmt(datetime.fromisoformat(m['slot']))})")
    if fb:
        MADE.write_text(json.dumps(made, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def save_made(made):
    MADE.write_text(json.dumps(made, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def to_youtube(yt, ep, mp4, thumb, slot, m, lines):
    """Upload one rendered episode to YouTube; store the id in its made.json entry."""
    try:
        m["youtube_id"] = yt.upload(mp4, ep.d, slot, thumb)
        lines.append(f"  - ▶️ YouTube: https://youtu.be/{m['youtube_id']}")
        return True
    except Exception as e:
        lines.append(f"  - ❌ YouTube upload failed for `{ep.d.get('id')}`: {str(e)[:200]}")
        return False


def backfill_youtube(cfg, made, yt, lines, limit):
    """Episodes already booked on Facebook but not on YouTube yet: render again and upload."""
    if not yt or limit <= 0:
        return
    now = datetime.now(cfg.tz)
    todo = sorted((datetime.fromisoformat(m["slot"]), eid) for eid, m in made.items()
                  if not m.get("youtube_id") and (EPISODES / f"{eid}.json").exists()
                  and datetime.fromisoformat(m["slot"]) > now + autopost.MIN_LEAD)
    for slot, eid in todo[:limit]:
        ep = Episode(EPISODES / f"{eid}.json")
        if ep.check()[0]:
            continue
        r = Renderer(ep)
        mp4 = r.render(ROOT / "out" / f"{eid}.mp4") or ROOT / "out" / f"{eid}.mp4"
        thumb = r.thumbnail(ROOT / "out" / f"{eid}.jpg")
        lines.append(f"- ⬆️ {autopost.fmt(slot)} `{eid}` (already on Facebook) → YouTube")
        if to_youtube(yt, ep, mp4, thumb, slot, made[eid], lines):
            save_made(made)


def summary(lines):
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max", type=int, default=int(os.environ.get("MAX_PER_RUN", "3")))
    a = ap.parse_args()
    if os.environ.get("MAKE_DRY", "").lower() == "true":
        a.dry_run = True
    cfg = autopost.Config.load(need_token=not a.dry_run)
    state = autopost.load_state()
    made = load_made()
    fb = None if a.dry_run else autopost.Facebook(cfg)
    yt = None if a.dry_run else youtube.connect()
    lines = [f"### Mía và Nóc — episodes {'(dry run)' if a.dry_run else 'made + booked'}", "",
             f"YouTube: {'connected' if yt else 'off (secrets not set)' if not youtube.enabled() else 'login failed'}", ""]
    remake(cfg, state, made, fb, yt, lines)
    add_covers(cfg, made, fb, lines)
    backfill_youtube(cfg, made, yt, lines, int(os.environ.get("YT_BACKFILL", "2")))
    if yt:
        try:
            yt.sync_status([m["youtube_id"] for m in made.values() if m.get("youtube_id")], lines)
        except Exception as e:
            lines.append(f"- ⚠️ YouTube status check failed: {str(e)[:200]}")
    now = datetime.now(cfg.tz)
    slots = autopost.free_slots(cfg, {b["slot"] for b in state["booked"]}, now)[:a.max]
    taken = set()
    for slot in slots:
        series = slot_series(slot.date().isoformat()).get(slot.strftime("%H:%M"), "funny")
        urgent = (slot - now).total_seconds() < 18 * 3600
        path = pick(series, made, taken, urgent, slot.date())
        if not path:
            lines.append(f"- ⏳ {autopost.fmt(slot)}: no {series} script yet (left empty for now)")
            continue
        taken.add(path.stem)
        ep = Episode(path)
        errors, warnings = ep.check()
        if errors:
            lines.append(f"- ❌ `{path.name}` has errors, skipped: " + "; ".join(errors[:3]))
            continue
        r = Renderer(ep)
        problems = ep.audit() + r.eating_audit() + r.first_frame_audit() + r.hug_look_audit() + ep.silence_audit() + ep.english_audit()
        if problems:   # story vs screen: never post a video that talks about something viewers can't see
            lines.append(f"- 🔍 `{path.name}` failed the story audit, skipped: " + "; ".join(problems[:3]))
            continue
        mp4 = ROOT / "out" / f"{path.stem}.mp4"
        r.render(mp4)
        thumb = r.thumbnail(ROOT / "out" / f"{path.stem}.jpg")
        caption = ep.d.get("caption", "")
        if a.dry_run:
            lines.append(f"- 🎬 {autopost.fmt(slot)} ← `{path.name}` ({ep.length:.0f}s) — rendered, not booked")
            continue
        try:
            vid = fb.schedule(mp4, caption, slot, thumb)
        except Exception as e:
            lines.append(f"- ❌ {autopost.fmt(slot)} `{path.name}`: {str(e)[:200]}")
            continue
        state["booked"].append({"slot": slot.isoformat(), "file": path.name, "video_id": vid})
        autopost.save_state(state)
        made[path.stem] = {"slot": slot.isoformat(), "video_id": vid, "cover": True, "rules": RULES}
        save_made(made)
        lines.append(f"- ✅ {autopost.fmt(slot)} ← `{path.name}` ({ep.length:.0f}s, id {vid})")
        if yt and to_youtube(yt, ep, mp4, thumb, slot, made[path.stem], lines):
            save_made(made)
    old = [eid for eid, m in made.items() if datetime.fromisoformat(m["slot"]) > now and m.get("rules", "") < RULES]
    if old:      # a fix made after a video was booked never reaches it by itself
        lines += ["", f"⚠️ Booked before the newest rules ({RULES}), remake if they matter (state/remake.txt): "
                  + ", ".join(f"`{e}`" for e in old)]
    left = [p for p in EPISODES.glob("*.json") if p.stem not in made]
    lines += ["", f"Scripts not made yet: **{len(left)}**"]
    if len(left) < 6:
        lines.append("⚠️ Fewer than 2 days of scripts left.")
    summary(lines)


if __name__ == "__main__":
    main()
