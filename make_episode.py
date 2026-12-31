#!/usr/bin/env python3
"""Make Mía và Nóc videos from episode scripts.

  python make_episode.py check episodes/<id>.json          check a script (also times the voice lines)
  python make_episode.py preview episodes/<id>.json 3 12   save still frames at 3 s and 12 s to out/
  python make_episode.py render episodes/<id>.json         make out/<id>.mp4
  python make_episode.py audit episodes/<id>.json          story-vs-screen check + out/<id>_audit.png
                                                           (one frame per spoken line / title, to look at)
"""
import argparse
import sys
from pathlib import Path

from engine.episode import Episode, Renderer

ROOT = Path(__file__).resolve().parent


def load(path, voice=True):
    ep = Episode(path)
    errors, warnings = ep.check(with_voice=voice)
    for w in warnings:
        print(f"  warning: {w}")
    for e in errors:
        print(f"  ERROR: {e}")
    return ep, not errors


def contact_sheet(ep, r):
    """A grid of small frames: the moment of every spoken line and title, with the line under it."""
    import cairo
    shots = []
    for si, sc in enumerate(ep.d["scenes"]):
        base = ep.starts[si]
        for e in sorted(sc.get("events", []), key=lambda e: e[0]):
            if e[2] == "say":
                shots.append((base + e[0] + 0.7, f"{si + 1} · {e[1]}: {e[3]}"))
            elif e[1] == "fx" and e[2] == "title":
                shots.append((base + e[0] + 0.6, f"{si + 1} · title: {e[3]}"))
        shots.append((base + float(sc["length"]) - 0.3, f"{si + 1} · end of scene"))
    cols, w, h, cap = 4, 270, 480, 64
    rows = (len(shots) + cols - 1) // cols
    sheet = cairo.ImageSurface(cairo.FORMAT_RGB24, cols * w, rows * (h + cap))
    cr = cairo.Context(sheet)
    cr.set_source_rgb(1, 1, 1)
    cr.paint()
    for i, (t, label) in enumerate(shots):
        x, y = (i % cols) * w, (i // cols) * (h + cap)
        cr.save()
        cr.translate(x, y)
        cr.scale(w / 1080, h / 1920)
        cr.set_source_surface(r.frame(min(t, ep.body - 0.05)))
        cr.paint()
        cr.restore()
        cr.set_source_rgb(0.1, 0.1, 0.1)
        cr.select_font_face("Be Vietnam Pro", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(13)
        words, line, ly = label.split(), "", y + h + 16
        for wd in words:   # wrap to the cell width
            if cr.text_extents(line + " " + wd).width > w - 10 and line:
                cr.move_to(x + 5, ly); cr.show_text(line); line, ly = wd, ly + 16
            else:
                line = (line + " " + wd).strip()
        cr.move_to(x + 5, ly); cr.show_text(line)
    (ROOT / "out").mkdir(exist_ok=True)
    out = ROOT / "out" / f"{ep.d['id']}_audit.png"
    sheet.write_to_png(str(out))
    return out


def freshness(ep):
    """Notes (not blocking): the same motif ("tags") used by a nearby episode of any series.
    Nearby = episode number within 3 of this one (fn21 vs hn18-hn24, bm18-bm24...)."""
    import json, re
    tags = set(ep.d.get("tags", []))
    if not tags:
        return ["no \"tags\" (2-3 motifs like secret, candy, phone, bo-sleepy) - add them so repeats are caught"]
    num = re.match(r"[a-z]+(\d+)", ep.d["id"])
    if not num:
        return []
    n = int(num.group(1))
    notes = []
    for f in sorted((ROOT / "episodes").glob("*.json")):
        m = re.match(r"[a-z]+(\d+)", f.stem)
        if not m or f.stem == ep.d["id"] or abs(int(m.group(1)) - n) > 3:
            continue
        try:
            other = set(json.loads(f.read_text(encoding="utf-8")).get("tags", []))
        except Exception:
            continue
        if tags & other:
            notes.append(f"{f.stem} also uses {', '.join(sorted(tags & other))}: is this story fresh enough?")
    return notes


def reminders(ep):
    """Notes (not blocking) for the rules a script can only half check."""
    import json, re
    from datetime import date, timedelta
    notes = []
    m = re.match(r"([a-z]+)(\d+)", ep.d["id"])
    files = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in (ROOT / "episodes").glob("*.json")}
    # the same skeleton: same places in the same order as a recent episode of the series
    mine = [sc.get("set") for sc in ep.d["scenes"]]
    if m and len(mine) >= 3:
        for k, d in sorted(files.items()):
            o = re.match(r"([a-z]+)(\d+)", k)
            if o and k != ep.d["id"] and o.group(1) == m.group(1) and 0 < int(m.group(2)) - int(o.group(2)) <= 5 \
                    and [sc.get("set") for sc in d.get("scenes", [])] == mine:
                notes.append(f"{k} has the same places in the same order ({' > '.join(mine)}): change the skeleton")
    # a holiday is coming and nobody has written its story
    planned = {d.get("post_on") for d in files.values()}
    today = date.today()
    for k in range(5, 22):
        day = (today + timedelta(days=k)).isoformat()
        if day in HOLIDAYS and day not in planned:
            notes.append(f"{HOLIDAYS[day]} is on {day}: no episode has \"post_on\": \"{day}\" yet")
    return notes


# Same calendar as episodes/LEARNING.md; add the next years there and here together.
HOLIDAYS = {"2027-01-01": "Tết Dương lịch", "2027-01-30": "ông Công ông Táo", "2027-02-05": "giao thừa",
            "2027-02-06": "mùng 1 Tết", "2027-02-14": "Valentine", "2027-02-20": "rằm tháng Giêng", "2027-03-08": "8/3",
            "2027-04-16": "giỗ Tổ", "2027-04-30": "30/4", "2027-06-01": "Quốc tế Thiếu nhi", "2027-06-09": "Đoan Ngọ",
            "2027-06-28": "ngày Gia đình VN", "2027-07-27": "27/7", "2027-08-16": "Vu Lan", "2027-09-02": "Quốc khánh",
            "2027-09-05": "khai giảng", "2027-09-15": "Trung thu", "2027-10-20": "20/10", "2027-11-20": "20/11",
            "2027-12-22": "22/12", "2027-12-24": "Noel"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "preview", "render", "audit"])
    ap.add_argument("episode")
    ap.add_argument("times", nargs="*", type=float)
    ap.add_argument("-o", "--out")
    ap.add_argument("--no-voice", action="store_true", help="skip voice timing (quick look; times may shift a little)")
    a = ap.parse_args()
    ep, ok = load(a.episode, voice=not a.no_voice)
    print(f"{Path(a.episode).name}: {ep.length:.1f}s, {len(ep.lines)} lines, {'OK' if ok else 'HAS ERRORS'}")
    if not ok:
        sys.exit(1)
    r = Renderer(ep)
    if a.cmd == "audit":
        problems = ep.audit() + r.eating_audit() + r.first_frame_audit() + r.hug_look_audit() + ep.silence_audit() + ep.english_audit()
        for p in problems:
            print(f"  AUDIT: {p}")
        for n in freshness(ep) + reminders(ep) + ep.still_notes():
            print(f"  NOTE: {n}")
        out = contact_sheet(ep, r)
        print(f"  {out}  <- look at every frame: is what each line talks about really on screen?")
        sys.exit(1 if problems else 0)
    if a.cmd == "preview":
        (ROOT / "out").mkdir(exist_ok=True)
        for t in a.times:
            p = ROOT / "out" / f"{ep.d['id']}_{t:05.1f}.png"
            r.frame(t).write_to_png(str(p))
            print(f"  {p}")
    elif a.cmd == "render":
        out = Path(a.out) if a.out else ROOT / "out" / f"{ep.d['id']}.mp4"
        r.render(out)
        print(f"  {out}")


if __name__ == "__main__":
    main()
