"""New Year countdown and fireworks, seen from the family's balcony (set "ban_cong").

In a scene with "set": "ban_cong":
  [t, "fx", "countdown", 10]        the tower across the street shows this number until the next one;
                                    0 = the new year: the screen flashes "2027" (5th value = the text to show;
                                    a clock like "0:15" only changes the screen, no cheering)
  [t, "fx", "fireworks", 16]        fireworks for 16 s, with their bangs (5th value = shells per second, default 2.2)
"""
import math

import cairo
import numpy as np

from . import chars as C
from . import sound

W, H = 1080, 1920
SET = "ban_cong"
FLOOR_TOP = 1500                         # back edge of the balcony floor
SCREEN = (370, 800, 340, 236)            # the tower's big screen: x, y, w, h (above the heads, under the subtitles)
RISE = 0.7                               # seconds a shell climbs before it opens
LIFE = 1.9                               # seconds an open shell stays
COLS = ("#FFD25A", "#FF6FA5", "#6FE0FF", "#9CF27A", "#FF8A5B", "#C79BFF", "#FFFFFF")


def balcony(cr, night=True):
    """City roofs under a wide sky, the tower with the screen in the middle, a railing and a tiled floor."""
    g = cairo.LinearGradient(0, 300, 0, 1400)
    for u, c in ((0, "#141B45"), (0.6, "#2B3570"), (1, "#5A4C8C")) if night else ((0, "#A9DDF7"), (1, "#E6F6FD")):
        g.add_color_stop_rgb(u, *C.hexc(c))
    cr.set_source(g)
    cr.paint()
    if night:
        for i in range(34):
            C.ell(cr, (i * 397 + 60) % W, 340 + (i * 211) % 620, 3 + i % 3, 3 + i % 3, (1, 1, 0.85), 0)
    # two rows of houses, far then near
    for row, (base, col, win) in enumerate((("far", "#343C74", "#8E86B8"), ("near", "#232A58", "#FFE08A"))):
        x, k = -30 - row * 40, 0
        while x < W + 40:
            w = 92 + (k * 53 + row * 31) % 70
            top = (1010 if row == 0 else 1130) + (k * 97 + row * 45) % 150
            cr.rectangle(x, top, w, 1500 - top)
            C.shape(cr, C.hexc(col if night else ("#C9D6E8" if row == 0 else "#B4C3DA")), 5)
            for wy in range(top + 24, 1420, 44):
                for wx in range(int(x) + 16, int(x + w) - 26, 32):
                    if (wx * 7 + wy * 3 + k) % 5 < 3:
                        cr.rectangle(wx, wy, 16, 22)
                        cr.set_source_rgb(*C.hexc(win if night else "#FFFFFF"))
                        cr.fill()
            x += w + 8
            k += 1
    # the tower with the screen
    sx, sy, sw, sh = SCREEN
    cr.move_to(540, sy - 190)
    cr.line_to(540, sy - 90)
    cr.set_source_rgb(*C.OUT); cr.set_line_width(8); cr.stroke()
    C.ell(cr, 540, sy - 192, 9, 9, C.hexc("#E8433F"), 3)
    C.rrect(cr, sx + 60, sy - 95, sw - 120, 90, 10)
    C.shape(cr, C.hexc("#3D4683" if night else "#D7E1EF"), 6)
    C.rrect(cr, sx - 26, sy - 28, sw + 52, 720, 12)
    C.shape(cr, C.hexc("#454F92" if night else "#E4EBF5"), 7)
    for wy in range(sy + sh + 30, 1400, 52):
        for wx in range(sx, sx + sw - 20, 48):
            cr.rectangle(wx, wy, 28, 26)
            cr.set_source_rgb(*C.hexc("#FFE08A" if (wx + wy) % 3 else "#6B75B8"))
            cr.fill()
    C.rrect(cr, sx, sy, sw, sh, 14)
    C.shape(cr, C.hexc("#10132B"), 8)
    # balcony: floor tiles, railing, a flower pot at each end
    cr.rectangle(0, FLOOR_TOP, W, H - FLOOR_TOP)
    cr.set_source_rgb(*C.hexc("#B98F78" if night else "#E2B79A"))
    cr.fill()
    for y in (1580, 1680, 1800):
        C.line(cr, [(0, y), (W, y)], 3, C.hexc("#A07A66"))
    for k in range(-6, 7):
        C.line(cr, [(540 + k * 130, FLOOR_TOP), (540 + k * 230, H)], 3, C.hexc("#A07A66"))
    for x in range(-10, W + 40, 62):
        C.line(cr, [(x, 1318), (x, FLOOR_TOP)], 9, C.hexc("#E9EDF7"))
    for y, w in ((1310, 26), (FLOOR_TOP - 8, 18)):
        C.rrect(cr, -20, y - w / 2, W + 40, w, 8)
        C.shape(cr, C.hexc("#FFFFFF"), 5)
    for px, col in ((75, "#FF7FB0"), (1005, "#FFD25A")):
        for dx, dy in ((-38, -120), (0, -150), (38, -118), (-18, -98), (22, -92)):
            C.ell(cr, px + dx, 1500 + dy, 26, 26, C.hexc("#4F8A4A"), 5)
            C.ell(cr, px + dx, 1496 + dy, 11, 11, C.hexc(col), 3)
        cr.move_to(px - 52, 1420); cr.line_to(px + 52, 1420); cr.line_to(px + 38, 1520); cr.line_to(px - 38, 1520)
        cr.close_path()
        C.shape(cr, C.hexc("#D9694A"), 7)


# ------------------------------------------------------------------ events
def shells(e):
    """Every shell of one [t, "fx", "fireworks", dur, (per second)] event: [(launch t, x, y, size, colour, kind)].
    The same list draws them and plays the bangs, so sight and sound stay together."""
    t0, dur = float(e[0]), float(e[3])
    rate = float(e[4]) if len(e) > 4 else 2.2
    rng = np.random.default_rng(2027)
    out = []
    for k in range(max(1, int(dur * rate))):
        side = (k % 3 - 1)                                   # left, middle, right in turn: never two on one spot
        out.append((t0 + (k + 0.6 * float(rng.random())) / rate - (RISE if k == 0 else 0),
                    540 + side * 310 + float(rng.uniform(-70, 70)),
                    (830 if side else 600) + float(rng.uniform(-110, 90)),
                    float(rng.uniform(190, 290)), COLS[int(rng.integers(len(COLS)))], k % 3))
    return out


def _count(other, t):
    """The countdown event on the screen now, or None."""
    now = [e for e in other if e[1] == "fx" and e[2] == "countdown" and e[0] <= t]
    return max(now, key=lambda e: e[0]) if now else None


def _screen(cr, other, t):
    sx, sy, sw, sh = SCREEN
    e = _count(other, t)
    cr.save()
    C.rrect(cr, sx + 6, sy + 6, sw - 12, sh - 12, 10)
    cr.clip()
    if e is None:
        lines, col, u = [("SẮP TỚI", 66), ("", 34), ("2027", 100)], "#6FE0FF", 1.0
    else:
        u = min(1.0, (t - e[0]) / 0.18)
        if int(e[3]) > 0:
            lines, col = [(str(e[3]), 215)], "#FFD25A" if int(e[3]) > 3 else "#FF6F6F"
        else:
            hue = C.hexc(COLS[int((t - e[0]) * 3) % 3])
            cr.set_source_rgb(*(v * 0.35 for v in hue))
            cr.paint()
            lines, col = [(str(e[4]) if len(e) > 4 else "2027", 128), ("CHÚC MỪNG", 44)], "#FFFFFF"
    cr.select_font_face("Be Vietnam Pro", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    total = sum(s for _, s in lines) * 0.86
    y = sy + sh / 2 - total / 2
    for txt, size in lines:
        size *= 1.35 - 0.35 * u                             # every new number pops in
        cr.set_font_size(size)
        ex = cr.text_extents(txt)
        y += size * 0.80
        cr.set_source_rgb(*C.hexc(col))
        cr.move_to(sx + sw / 2 - ex.width / 2 - ex.x_bearing, y)
        cr.show_text(txt)
        cr.new_path()
        y += size * 0.12
    cr.restore()


def draw_sky(cr, other, t):
    """The screen and the fireworks: behind the people, in front of the city."""
    _screen(cr, other, t)
    for e in other:
        if e[1] != "fx" or e[2] != "fireworks" or not e[0] - RISE <= t <= e[0] + float(e[3]) + LIFE + 1:
            continue
        for st, x, y, size, col, kind in shells(e):
            a = t - st
            if not 0 <= a < RISE + LIFE:
                continue
            rgb = C.hexc(col)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            if a < RISE:                                     # climbing, with a short tail
                u = C.ease(a / RISE)
                yy = 1330 + (y - 1330) * u
                cr.move_to(x, yy); cr.line_to(x, yy + 70 * (1 - u) + 16)
                cr.set_source_rgba(1, 0.92, 0.7, 0.9); cr.set_line_width(8); cr.stroke()
                continue
            b = (a - RISE) / LIFE
            r = size * (1 - (1 - b) ** 3)
            fade = max(0.0, 1 - b) ** 0.7
            if b < 0.25:                                     # the flash when it opens
                g = cairo.RadialGradient(x, y, 0, x, y, size * 1.5)
                g.add_color_stop_rgba(0, *rgb, 0.55 * (1 - b / 0.25)); g.add_color_stop_rgba(1, *rgb, 0)
                cr.set_source(g); cr.arc(x, y, size * 1.5, 0, 2 * math.pi); cr.fill()
            for ring, (n, k) in enumerate(((20, 1.0), (12, 0.55))):
                c = rgb if ring == 0 or kind == 0 else (1, 1, 0.85)
                for i in range(n):
                    an = (i + ring * 0.5) * 2 * math.pi / n
                    dx, dy = math.cos(an) * r * k, math.sin(an) * r * k + 70 * b * b     # sparks sink a little
                    cr.set_source_rgba(*c, fade)
                    if kind != 1:                            # streaks
                        cr.move_to(x + dx * 0.72, y + dy * 0.72); cr.line_to(x + dx, y + dy)
                        cr.set_line_width(10 if ring == 0 else 7); cr.stroke()
                    tw = 1 if b < 0.5 else 0.6 + 0.4 * math.sin(t * 30 + i * 2)
                    cr.arc(x + dx, y + dy, (12 if kind == 1 else 9) * tw, 0, 2 * math.pi); cr.fill()


def glow(cr, other, t):
    """Each burst lights the balcony and the people for a moment."""
    for e in other:
        if e[1] == "fx" and e[2] == "fireworks":
            for st, x, y, size, col, kind in shells(e):
                b = t - st - RISE
                if 0 <= b < 0.45:
                    a = 0.16 * (1 - b / 0.45)
                    g = cairo.LinearGradient(0, 1000, 0, 1500)
                    g.add_color_stop_rgba(0, *C.hexc(col), 0); g.add_color_stop_rgba(1, *C.hexc(col), a)
                    cr.rectangle(-200, 1000, W + 400, H); cr.set_source(g); cr.fill()


# ------------------------------------------------------------------ sound
def bang(size=200.0):
    """A shell far away: a soft low boom, then a little crackle."""
    d = 1.3
    n = int(d * sound.SR)
    k = np.arange(n) / sound.SR
    rng = np.random.default_rng(int(size))
    low = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-k * 9)) / sound.SR) * np.exp(-k * 5.5)
    air = np.convolve(rng.normal(0, 1, n), np.ones(40) / 40, "same") * np.exp(-k * 6) * 1.6
    crack = rng.normal(0, 1, n) * (rng.random(n) > 0.9985) * np.clip(k / 0.35, 0, 1) * np.exp(-k * 2.2)
    crack = np.convolve(crack, np.exp(-np.arange(200) / 40), "same") * 0.35
    return ((low * 0.7 + air + crack) * 0.55).astype(np.float32)


def add_audio(e, t0, add):
    if e[2] == "countdown":
        if int(e[3]) > 0:
            add(sound.ting(1250 if int(e[3]) > 3 else 1700, 0.35), t0, 0.55)
        elif ":" not in str(e[4] if len(e) > 4 else ""):    # a clock ("0:15") just changes the screen
            add(sound.tada(), t0, 0.8)
            add(sound.cheer(3.2), t0, 0.7)
    else:
        for st, x, y, size, col, kind in shells(e):
            add(bang(size), t0 - float(e[0]) + st + RISE, 0.55)
