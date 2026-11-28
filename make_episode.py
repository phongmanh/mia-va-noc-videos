#!/usr/bin/env python3
"""Make Mía và Nóc videos from episode scripts.

  python make_episode.py check episodes/<id>.json          check a script (also times the voice lines)
  python make_episode.py preview episodes/<id>.json 3 12   save still frames at 3 s and 12 s to out/
  python make_episode.py render episodes/<id>.json         make out/<id>.mp4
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "preview", "render"])
    ap.add_argument("episode")
    ap.add_argument("times", nargs="*", type=float)
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    ep, ok = load(a.episode)
    print(f"{Path(a.episode).name}: {ep.length:.1f}s, {len(ep.lines)} lines, {'OK' if ok else 'HAS ERRORS'}")
    if not ok:
        sys.exit(1)
    r = Renderer(ep)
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
