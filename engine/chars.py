"""Mía và Nóc — code-drawn characters and sets (flat pastel cartoon, thick outlines)."""
import math
import cairo
from . import outfits as O
from . import friends as F

OUT = (0.23, 0.16, 0.16)
SKIN = (0.98, 0.84, 0.72)
CHEEK = (1.0, 0.62, 0.62)
W, H = 1080, 1920
BED_X = 150            # bedroom: left edge of the headboard
BED_RIGHT = BED_X + 640  # foot end of the blanket


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def shape(cr, fill, lw=7, stroke=OUT):
    cr.set_source_rgb(*fill)
    cr.fill_preserve()
    if lw:
        cr.set_source_rgb(*stroke)
        cr.set_line_width(lw)
        cr.stroke()
    else:
        cr.new_path()


def ell(cr, x, y, rx, ry, fill, lw=7, stroke=OUT):
    cr.save()
    cr.translate(x, y)
    cr.scale(rx, ry)
    cr.arc(0, 0, 1, 0, 2 * math.pi)
    cr.restore()
    shape(cr, fill, lw, stroke)


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def line(cr, pts, lw=7, col=OUT):
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.set_source_rgb(*col)
    cr.set_line_width(lw)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.stroke()


def toothbrush(cr, x, y, ang, col=(1.0, 0.55, 0.7), length=110, wet=False):
    cr.save()
    cr.translate(x, y)
    cr.rotate(ang)
    rrect(cr, -8, -length, 16, length, 7)
    shape(cr, col, 4)
    rrect(cr, -11, -length - 32, 22, 34, 5)
    shape(cr, (1, 1, 1), 4)
    if wet:  # toothpaste
        ell(cr, 0, -length - 42, 15, 9, (0.75, 0.95, 1.0), 3)
    cr.restore()


SPOON_LOG = []   # device (x, y) of every spoon bowl drawn since the last clear (for the eating audit)
SPOON_LEN = 92   # hand -> middle of the spoon bowl at item size 1


def item(cr, name, x, y, ang=0.0, s=1.0, wet=True):
    """Things a character can hold. (x, y) = the hand."""
    if not name:
        return
    if name == "toothbrush":
        toothbrush(cr, x, y, ang, hexc("#FF8FB8"), length=100 * s, wet=wet)
        return
    cr.save()
    cr.translate(x, y)
    cr.rotate(ang)
    cr.scale(s, s)
    if name in ("car", "duck"):       # small toys held in the hand: the floor-toy drawing, a bit smaller
        cr.restore(); floor_toy(cr, name, x, y + 16 * s, s, ang); return
    if name == "toothbrush_blue":
        cr.restore(); toothbrush(cr, x, y, ang, hexc("#7FC8FF"), length=100 * s, wet=False); return
    if name == "bowl":
        cr.move_to(-55, -30); cr.curve_to(-50, 30, 50, 30, 55, -30); cr.close_path()
        shape(cr, hexc("#FFFFFF"), 5)
        ell(cr, 0, -30, 55, 12, hexc("#FFE6A8"), 5)
        line(cr, [(25, -40), (60, -95)], 6, hexc("#C99466"))
    elif name == "phone":
        rrect(cr, -30, -55, 60, 100, 10); shape(cr, hexc("#2B2B3A"), 5)
        rrect(cr, -23, -47, 46, 80, 5); shape(cr, hexc("#9ED8FF"), 0)
    elif name == "book":
        rrect(cr, -55, -45, 110, 80, 6); shape(cr, hexc("#FF9E6B"), 5)
        line(cr, [(0, -45), (0, 35)], 4)
    elif name == "parcel":
        cr.rotate(-ang)            # a box is carried level
        parcel(cr, 0, 26)
    elif name == "ball":
        ell(cr, 0, -30, 38, 38, hexc("#FF6B6B"), 5)
        line(cr, [(-38, -30), (38, -30)], 4, (1, 1, 1))
    elif name == "candy":
        ell(cr, 0, -20, 22, 16, hexc("#FF7FB0"), 4)
        for sg in (-1, 1):
            cr.move_to(sg * 20, -20); cr.line_to(sg * 42, -34); cr.line_to(sg * 42, -6); cr.close_path()
            shape(cr, hexc("#FFD25A"), 4)
    elif name == "remote":
        rrect(cr, -16, -70, 32, 100, 10); shape(cr, hexc("#444455"), 5)
        for k in range(3):
            ell(cr, 0, -50 + k * 25, 6, 6, hexc("#FF6B6B") if k == 0 else (0.85, 0.85, 0.9), 0)
    elif name == "flower":
        line(cr, [(0, 0), (0, -90)], 6, hexc("#4FAF6A"))
        for k in range(5):
            a = k * 2 * math.pi / 5
            ell(cr, math.cos(a) * 18, -100 + math.sin(a) * 18, 14, 14, hexc("#FF9EB5"), 4)
        ell(cr, 0, -100, 10, 10, hexc("#FFD25A"), 4)
    elif name in BANANA_LEN:   # a peeled banana (peel still around the bottom), a piece of it, or only the peel
        L = BANANA_LEN[name]
        if L:
            rrect(cr, -15, -L, 30, L, 15); shape(cr, hexc("#FFF3C4"), 5)
            line(cr, [(-4, -L + 20), (-4, -22)], 3, hexc("#EAD79A"))
        if name != "banana_half":
            rrect(cr, -15, -28, 30, 52, 12); shape(cr, hexc("#FFD84D"), 5)
            for sg in (-1, 1):                                # the peel hangs open on both sides
                cr.move_to(sg * 4, -30); cr.curve_to(sg * 30, -42, sg * 48, -22, sg * 46, 14)
                cr.curve_to(sg * 32, 4, sg * 22, -4, sg * 13, -6); cr.close_path()
                shape(cr, hexc("#FFD84D"), 5)
    elif name == "candle":     # a memorial candle in a paper cup
        rrect(cr, -9, -78, 18, 60, 4); shape(cr, hexc("#FFF6E6"), 4)
        cr.move_to(-24, -34); cr.line_to(24, -34); cr.line_to(15, 10); cr.line_to(-15, 10); cr.close_path()
        shape(cr, hexc("#F06B5B"), 4)
        cr.set_source_rgba(1, 0.85, 0.4, 0.3); cr.arc(0, -98, 34, 0, 2 * math.pi); cr.fill()
        cr.move_to(0, -124); cr.curve_to(20, -98, 10, -80, 0, -80); cr.curve_to(-10, -80, -20, -98, 0, -124)
        shape(cr, hexc("#FFB52E"), 3)
    elif name == "bauble":
        bauble(cr, 0, 4, 27)
    elif name == "drum":
        drum(cr, 0, 30)
    elif name == "spoon":
        line(cr, [(0, 0), (0, -80)], 8, hexc("#AAB4BE"))
        ell(cr, 0, -92, 14, 18, hexc("#D5DCE3"), 4)
        SPOON_LOG.append(cr.user_to_device(0, -92))
    cr.restore()


BAUBLES = {"red": "#E8433F", "gold": "#FFC83D", "blue": "#5B8DEF", "pink": "#FF7FB0"}
TREE_BASE = 1655            # world y of the bottom of the Christmas tree's pot
TREE_TOP = 455              # star -> pot bottom: taller than Mía, low enough for a parent to reach the star


def bauble(cr, x, y, r=24, col="red"):
    """A plastic Christmas ornament. (x, y) = its hook."""
    rrect(cr, x - 7, y - 3, 14, 13, 3); shape(cr, hexc("#D9A441"), 3)
    ell(cr, x, y + 8 + r, r, r, hexc(BAUBLES.get(col, BAUBLES["red"])), 4)
    ell(cr, x - r * 0.35, y + 8 + r * 0.65, r * 0.24, r * 0.18, (1, 1, 1), 0)


def drum(cr, x, y, beat=0.0):
    """A small toy drum with two sticks. (x, y) = the middle of its bottom. beat -1..1 lifts one stick, then the other."""
    rrect(cr, x - 52, y - 64, 104, 64, 12); shape(cr, hexc("#E8433F"), 5)
    line(cr, [(x - 48, y - 50), (x - 24, y - 12), (x, y - 50), (x + 24, y - 12), (x + 48, y - 50)], 4, hexc("#FFD25A"))
    ell(cr, x, y - 66, 53, 15, hexc("#FFF4E0"), 5)
    for sg in (-1, 1):
        up = 34 * max(0.0, sg * beat)
        line(cr, [(x + sg * 12, y - 70 - up), (x + sg * 50, y - 96)], 7, hexc("#B9845A"))
        ell(cr, x + sg * 12, y - 71 - up, 7, 7, hexc("#C99466"), 3)


def parcel(cr, x, y):
    """A cardboard delivery box with tape and a paw label. (x, y) = the middle of its bottom edge."""
    rrect(cr, x - 68, y - 100, 136, 100, 6); shape(cr, hexc("#D9A066"), 5)
    cr.rectangle(x - 13, y - 98, 26, 96); cr.set_source_rgb(*hexc("#F2D9A8")); cr.fill()
    rrect(cr, x + 18, y - 82, 44, 40, 4); shape(cr, (1, 1, 1), 3)
    ell(cr, x + 40, y - 57, 9, 7, hexc("#A86B3C"), 0)
    for dx, dy in ((-11, -67), (0, -72), (11, -67)):
        ell(cr, x + 40 + dx, y + dy, 4, 5, hexc("#A86B3C"), 0)


def star5(cr, x, y, r, col="#FFD25A"):
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        q = r if k % 2 == 0 else r * 0.45
        (cr.line_to if k else cr.move_to)(x + math.cos(a) * q, y + math.sin(a) * q)
    cr.close_path()
    shape(cr, hexc(col), 5)


def xmas_tree(cr, x, t=0.0, lights=0.0, star=0.0, tilt=0.0):
    """A family-size Christmas tree in a pot, without its ornaments (the renderer hangs those)."""
    cr.save()
    cr.translate(x, TREE_BASE)
    cr.rotate(tilt)
    rrect(cr, -16, -100, 32, 60, 4); shape(cr, hexc("#8C5A3C"), 5)
    cr.move_to(-58, -62); cr.line_to(58, -62); cr.line_to(44, 0); cr.line_to(-44, 0); cr.close_path()
    shape(cr, hexc("#D9534F"), 6)
    for top, bot, half in ((-265, -85, 170), (-350, -190, 132), (-430, -290, 92)):
        cr.move_to(0, top)
        cr.curve_to(half * 0.3, top + 60, half * 0.6, bot - 50, half, bot)
        n = 4
        for k in range(n):       # scalloped lower edge
            x0, x1 = half - 2 * half * k / n, half - 2 * half * (k + 1) / n
            cr.curve_to(x0 - half * 0.1, bot + 24, x1 + half * 0.1, bot + 24, x1, bot)
        cr.curve_to(-half * 0.6, bot - 50, -half * 0.3, top + 60, 0, top)
        cr.close_path()
        shape(cr, hexc("#3E9B5F"), 6)
    if lights > 0:
        cols = ("#FFE66D", "#FF8FB8", "#8FD3FF", "#FFB35C")
        for k, (lx, ly) in enumerate(((-120, -108), (-60, -96), (0, -104), (62, -122), (120, -100), (-88, -172), (-30, -160),
                                      (34, -178), (-84, -212), (-20, -232), (60, -214), (-44, -300), (6, -312), (46, -300),
                                      (-16, -370), (18, -350))):
            on = 0.55 + 0.45 * math.sin(t * 5 + k * 1.9)
            r_, g_, b_ = hexc(cols[k % 4])
            cr.set_source_rgba(r_, g_, b_, 0.35 * on * lights); cr.arc(lx, ly, 20, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(r_, g_, b_, (0.55 + 0.45 * on) * lights); cr.arc(lx, ly, 8, 0, 2 * math.pi); cr.fill()
    if star > 0.02:
        star5(cr, 0, -440, 40 * star)
    cr.restore()


# how far each banana sticks up above the hand (item size 1)
BANANA_LEN = {"banana": 104, "banana_half": 56, "banana_peel": 0}

FLOOR_TOYS = ("ball", "book", "blocks", "car", "teddy", "duck", "candy", "remote", "flower", "phone", "bauble", "gift", "parcel",
              "drum", "dog_bowl")


def floor_toy(cr, name, x, y, s=1.0, ang=0.0):
    """A toy lying on the floor. (x, y) = where it touches the floor."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(ang)
    cr.scale(s, s)
    if name == "ball":
        ell(cr, 0, -36, 36, 36, hexc("#FF6B6B"), 5)
        cr.move_to(-36, -36); cr.curve_to(-12, -22, 12, -22, 36, -36)
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(5); cr.stroke()
        ell(cr, -12, -52, 8, 6, (1, 0.8, 0.8), 0)
    elif name == "book":       # lying open on the floor
        cr.move_to(-62, -6); cr.line_to(-56, -34); cr.line_to(0, -26); cr.line_to(0, 2); cr.close_path()
        shape(cr, hexc("#FFF4E0"), 5)
        cr.move_to(62, -6); cr.line_to(56, -34); cr.line_to(0, -26); cr.line_to(0, 2); cr.close_path()
        shape(cr, hexc("#FFF4E0"), 5)
        line(cr, [(-62, -2), (0, 6), (62, -2)], 8, hexc("#FF9E6B"))
        for k in (1, 2):
            line(cr, [(-48, -30 + k * 8), (-12, -25 + k * 8)], 3, hexc("#D9C3A5"))
    elif name == "blocks":     # three letter blocks
        for bx, by, col, ch in ((-34, 0, "#7FC8FF", "A"), (30, 0, "#FFD25A", "B"), (-2, -56, "#7ED68F", "C")):
            rrect(cr, bx - 28, by - 54, 56, 54, 8); shape(cr, hexc(col), 5)
            cr.select_font_face("Be Vietnam Pro", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(34); cr.set_source_rgb(1, 1, 1)
            e = cr.text_extents(ch); cr.move_to(bx - e.width / 2 - e.x_bearing, by - 27 + e.height / 2); cr.show_text(ch); cr.new_path()
    elif name == "car":
        rrect(cr, -58, -50, 116, 36, 14); shape(cr, hexc("#5B8DEF"), 5)
        cr.move_to(-30, -50); cr.line_to(-18, -78); cr.line_to(24, -78); cr.line_to(36, -50); cr.close_path()
        shape(cr, hexc("#5B8DEF"), 5)
        rrect(cr, -12, -72, 30, 18, 4); shape(cr, hexc("#CDEBFF"), 0)
        for wx in (-32, 32):
            ell(cr, wx, -14, 15, 15, hexc("#3B3B4A"), 5)
            ell(cr, wx, -14, 6, 6, hexc("#CFCFD8"), 0)
    elif name == "teddy":
        ell(cr, 0, -40, 34, 36, hexc("#C98B5A"), 5)                       # body
        for sx in (-1, 1):
            ell(cr, sx * 26, -10, 16, 12, hexc("#C98B5A"), 5)              # feet
            ell(cr, sx * 30, -98, 13, 13, hexc("#C98B5A"), 5)              # ears
        ell(cr, 0, -92, 30, 28, hexc("#C98B5A"), 5)                       # head
        ell(cr, 0, -84, 13, 10, hexc("#F2D2B0"), 0)
        ell(cr, 0, -88, 5, 4, OUT, 0)
        for sx in (-1, 1):
            ell(cr, sx * 11, -98, 4, 4, OUT, 0)
        ell(cr, 0, -40, 18, 18, hexc("#F2D2B0"), 0)
    elif name == "duck":
        ell(cr, 0, -26, 42, 26, hexc("#FFD84D"), 5)
        ell(cr, 18, -62, 22, 22, hexc("#FFD84D"), 5)
        cr.move_to(36, -62); cr.line_to(58, -56); cr.line_to(36, -50); cr.close_path()
        shape(cr, hexc("#FF9A3C"), 4)
        ell(cr, 24, -68, 4, 4, OUT, 0)
        cr.move_to(-40, -34); cr.line_to(-56, -48); cr.line_to(-44, -22); cr.close_path()
        shape(cr, hexc("#FFD84D"), 4)
    elif name == "bauble":
        bauble(cr, 0, -56)
    elif name == "drum":
        drum(cr, 0, 0)
    elif name == "parcel":
        parcel(cr, 0, 0)
    elif name == "dog_bowl":   # Nóc's own food bowl, with his name on it
        for dx in (-34, -12, 12, 34):
            ell(cr, dx, -52, 14, 11, hexc("#A8683A"), 4)
        for dx in (-23, 0, 23):
            ell(cr, dx, -62, 13, 10, hexc("#B97B48"), 4)
        cr.move_to(-54, -50); cr.line_to(54, -50); cr.line_to(72, 0); cr.line_to(-72, 0); cr.close_path()
        shape(cr, hexc("#5FB7E8"), 6)
        cr.select_font_face("Be Vietnam Pro", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(30); cr.set_source_rgb(1, 1, 1)
        e = cr.text_extents("NÓC"); cr.move_to(-e.width / 2 - e.x_bearing, -12); cr.show_text("NÓC"); cr.new_path()
    elif name == "gift":
        rrect(cr, -62, -88, 124, 88, 8); shape(cr, hexc("#5FB7B0"), 5)
        rrect(cr, -70, -108, 140, 32, 8); shape(cr, hexc("#6CC9C1"), 5)
        rrect(cr, -12, -106, 24, 104, 2); shape(cr, hexc("#FF6B6B"), 0)
        for sg in (-1, 1):
            cr.move_to(0, -108); cr.curve_to(sg * 14, -158, sg * 62, -150, sg * 46, -118); cr.close_path()
            shape(cr, hexc("#FF6B6B"), 5)
        ell(cr, 0, -112, 11, 10, hexc("#E8433F"), 4)
    else:                      # anything Mía can hold, laid on its side
        cr.restore()
        item(cr, name, x, y, ang, s)
        return
    cr.restore()


def toybox(cr, x, y, front=True):
    """A toy box on the floor. Back first, then (after the toys) the front, so toys drop inside."""
    if not front:
        cr.move_to(x - 100, y - 120); cr.line_to(x - 80, y - 150); cr.line_to(x + 120, y - 150)
        cr.line_to(x + 100, y - 120); cr.close_path()
        shape(cr, hexc("#9C5C2E"), 6)
        return
    rrect(cr, x - 100, y - 125, 200, 125, 12)
    shape(cr, hexc("#E39A55"), 7)
    line(cr, [(x - 100, y - 80), (x + 100, y - 80)], 5, hexc("#C97F3E"))
    cr.select_font_face("Be Vietnam Pro", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(30)
    cr.set_source_rgb(1, 1, 1)
    e = cr.text_extents("ĐỒ CHƠI")
    cr.move_to(x - e.width / 2 - e.x_bearing, y - 30)
    cr.show_text("ĐỒ CHƠI")
    cr.new_path()          # show_text leaves a point behind, which drew a stray line to the next shape


def eye(cr, x, y, r, mode="open", look=(0, 0)):
    if mode == "closed":
        line(cr, [(x - r, y), (x, y + r * 0.45), (x + r, y)], 6)
        return
    if mode == "happy":
        line(cr, [(x - r, y + r * 0.3), (x, y - r * 0.5), (x + r, y + r * 0.3)], 6)
        return
    rr = r * (1.25 if mode == "big" else 1)
    ell(cr, x, y, rr * 0.82, rr, (0.22, 0.14, 0.1), 0)
    ell(cr, x + look[0] * rr * 0.2, y + look[1] * rr * 0.2, rr * 0.55, rr * 0.62, (0.45, 0.28, 0.16), 0)
    ell(cr, x - rr * 0.25, y - rr * 0.35, rr * 0.28, rr * 0.28, (1, 1, 1), 0)
    ell(cr, x + rr * 0.25, y + rr * 0.3, rr * 0.13, rr * 0.13, (1, 1, 1), 0)


def mouth(cr, x, y, w, op, mood="smile", teeth=False):
    """op 0..1 = how open (lip sync)."""
    if op > 0.08:
        h = 6 + op * w * 0.75
        ell(cr, x, y + h * 0.3, w * 0.45, h * 0.6, (0.55, 0.15, 0.2), 5)
        ell(cr, x, y + h * 0.55, w * 0.25, h * 0.25, (1.0, 0.5, 0.55), 0)
        return
    if mood == "grin":
        cr.move_to(x - w * 0.6, y - 4)
        cr.curve_to(x - w * 0.3, y + w * 0.6, x + w * 0.3, y + w * 0.6, x + w * 0.6, y - 4)
        cr.close_path()
        shape(cr, (1, 1, 1) if teeth else (0.55, 0.15, 0.2), 5)
        return
    if mood in ("sad", "angry"):
        line(cr, [(x - w * 0.4, y + 8), (x, y - 4), (x + w * 0.4, y + 8)], 5)
        return
    if mood == "flat":
        line(cr, [(x - w * 0.3, y), (x + w * 0.3, y)], 5)
        return
    line(cr, [(x - w * 0.4, y - 4), (x - w * 0.15, y + 8), (x + w * 0.15, y + 8), (x + w * 0.4, y - 4)], 5)


def arm(cr, sx, sy, ang, length, col, hand=SKIN, lw=30):
    ex, ey = sx + math.sin(ang) * length, sy + math.cos(ang) * length
    line(cr, [(sx, sy), (ex, ey)], lw + 12)
    line(cr, [(sx, sy), (ex, ey)], lw, col)
    ell(cr, ex, ey, lw * 0.62, lw * 0.62, hand, 5)
    return ex, ey


def mitten(cr, x, y, ang, r=19, thumb=1):
    """A cartoon hand at the end of an arm pointing along `ang`: a mitten with a thumb.
    thumb=+1 puts the thumb on the arm's local +x side (toward the body for the left arm)."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(-ang)                      # local +y now runs along the arm, away from the shoulder
    ell(cr, thumb * r * 0.78, r * 0.05, r * 0.42, r * 0.6, SKIN, 5)   # thumb, behind the palm
    ell(cr, 0, r * 0.35, r * 0.86, r * 1.05, SKIN, 5)                 # palm + fingers
    line(cr, [(-r * 0.2, r * 1.0), (-r * 0.2, r * 0.62)], 3)          # finger creases
    line(cr, [(r * 0.2, r * 1.0), (r * 0.2, r * 0.62)], 3)
    cr.restore()


def parent_arm(cr, sx, sy, ang, length, col, thumb, lw=30):
    """Sleeve only; the hand is drawn later with mitten() so it can sit on top of a held item."""
    ex, ey = sx + math.sin(ang) * length, sy + math.cos(ang) * length
    line(cr, [(sx, sy), (ex, ey)], lw + 12)
    line(cr, [(sx, sy), (ex, ey)], lw, col)
    # cuff
    cx, cy = sx + math.sin(ang) * (length - 8), sy + math.cos(ang) * (length - 8)
    line(cr, [(cx, cy), (ex, ey)], lw + 12)
    line(cr, [(cx, cy), (ex, ey)], lw, tuple(c * 0.85 for c in col))
    return ex, ey


def elbow_cover(cr, sx, sy, hy, r, mouth_dy, col, lw=36):
    """Sneeze/cough the right way: right arm bent, the inside of the elbow pressed over nose and mouth.
    Local coords of the character (head centre at (0, hy), head radius r, mouth at hy + mouth_dy)."""
    elbow = (r * 0.98, hy + mouth_dy + 34)
    crook = (r * 0.25, hy + mouth_dy - 6)          # inside of the elbow over the mouth
    hand = (-r * 0.62, hy + mouth_dy - 26)         # hand ends by the far cheek
    upper = [(sx, sy), elbow]
    fore = [elbow, crook, hand]
    line(cr, upper, lw + 12)
    line(cr, upper, lw, col)
    line(cr, fore, lw + 14)
    line(cr, fore, lw + 2, col)
    # sleeve fold at the crook
    line(cr, [(crook[0] + 10, crook[1] - lw * 0.35), (crook[0] - 6, crook[1] + lw * 0.3)], 4,
         tuple(c * 0.8 for c in col))
    ell(cr, hand[0] - 6, hand[1] - 4, lw * 0.5, lw * 0.45, SKIN, 6)


def phone_ear(cr, sx, sy, hy, ear, col, lw=30, child=False):
    """A voice call: the phone pressed to the ear, arm bent, elbow out. Drawn over the head.
    Local coords of the character: shoulder (sx, sy), head centre at (0, hy), ear at (+-ear, hy + 12)."""
    k = 0.8 if child else 1.0
    px, py = ear + 2, hy + 24                      # middle of the phone
    hand = (px + 9 * k, py + 20 * k)
    elbow = (max(sx, ear) + 52 * k, min(sy + 26 * k, hand[1] + 100 * k))
    pts = [(sx, sy), elbow, hand]
    line(cr, pts, lw + 12)
    line(cr, pts, lw, col)
    cr.save()
    cr.translate(px, py)
    cr.rotate(0.22)                                # the bottom end leans in toward the mouth
    cr.scale(k, k)
    rrect(cr, -17, -58, 34, 112, 10); shape(cr, hexc("#2B2B3A"), 5)      # seen from the side: the screen faces the ear
    rrect(cr, -13, -50, 6, 92, 3); shape(cr, hexc("#9ED8FF"), 0)
    cr.restore()
    for j in range(3):                             # fingers wrapped around the back of the phone
        ell(cr, hand[0] - (8 - j * 2) * k, hand[1] - (20 - j * 15) * k, 13 * k, 9 * k, SKIN, 4)
    ell(cr, hand[0] + 9 * k, hand[1] - 2 * k, 17 * k, 23 * k, SKIN, 5)


def hug_arm(cr, p, q, col, side, s, bend, hand="front", child=False):
    """One arm of a real hug, in world coords: from the shoulder p around the other person to q.
    side = +1 when the hugged person is on the right; bend = how far (px) the arm curves on the way.
    hand "front" = the palm rests on them, "round" = fingertips that come around from behind, "" = no hand."""
    lw = (28 if child else 30) * s
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = max(1.0, math.hypot(dx, dy))
    mx, my = (p[0] + q[0]) / 2 - dy / d * bend * side, (p[1] + q[1]) / 2 + dx / d * bend * side
    cr.save()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, c in ((lw + 12 * s, OUT), (lw, col)):
        cr.move_to(*p)
        cr.curve_to(lerp(p[0], mx, 0.67), lerp(p[1], my, 0.67), lerp(q[0], mx, 0.67), lerp(q[1], my, 0.67), *q)
        cr.set_source_rgb(*c)
        cr.set_line_width(w)
        cr.stroke()
    cr.restore()
    if hand == "front":
        hug_hand(cr, q, math.atan2(q[0] - mx, q[1] - my), s, side, child)


SLEEVES = {"bo": "#5B8DEF", "me": "#6CC58A", "ba": "#A4507F", "ong": "#EFE4C8", "ba_noi": "#5FA9A5", "ong_noi": "#C9DCEF", "co": F.CO_TOP, "shipper": F.SHIP_TOP,
           **{k: v["top"] for k, v in F.LOOKS.items()}}


def sleeve(name, wear=None):
    """The colour of someone's sleeves (holiday clothes too)."""
    if wear and wear.get("top"):
        return hexc(wear["top"])
    return MIA_GREEN if name == "mia" else hexc(SLEEVES[name])


def hug_hand(cr, q, ang, s, side, child=False):
    if child:
        ell(cr, q[0], q[1], 17 * s, 17 * s, SKIN, 5)
    else:
        mitten(cr, q[0], q[1], ang, r=19 * s, thumb=-side)


REST = 0.2   # parents' arms hang a little outward, so both hands show beside the body


def spoon_eat(cr, sx, sy, my, k, col, lw=30, child=False, length=150):
    """Eating with a spoon, drawn in front of the face: the spoon goes from the bowl/plate (k=0)
    into the mouth (k=1). Local coords of the character; shoulder (sx, sy), mouth at (0, my)."""
    k = k * k * (3 - 2 * k)
    if child:   # Mía: bowl held in front of her tummy (see hold_l "bowl"), hand ends by her chin
        dip, dip_hand = (-20, sy + 52), (40, sy + 62)
        top, top_hand = (4, my + 2), (74, my + 24)
    else:       # grown-ups: plate in front of the chest, hand comes up beside the chin
        dip, dip_hand = (-10, sy + 120), (70, sy + 150)
        top, top_hand = (6, my + 2), (96, my + 46)
    tx, ty = lerp2(dip, top, k)
    hx, hy = lerp2(dip_hand, top_hand, k)
    if child:
        dx, dy = hx - sx, hy - sy
        arm(cr, sx, sy, math.atan2(dx, dy), max(20.0, math.hypot(dx, dy)), col, lw=lw)
        fore_ang = math.atan2(dx, dy)
    else:   # bent arm: elbow out to the side and down
        a = b = length * 0.55
        dx, dy = hx - sx, hy - sy
        d = max(abs(a - b) + 1, min(a + b - 1, math.hypot(dx, dy)))
        base = math.atan2(dy, dx)
        off = math.acos((a * a + d * d - b * b) / (2 * a * d))
        ex, ey = sx + math.cos(base - off) * a, sy + math.sin(base - off) * a
        if ex < sx:   # keep the elbow on the outside
            ex, ey = sx + math.cos(base + off) * a, sy + math.sin(base + off) * a
        pts = [(sx, sy), (ex, ey), (hx, hy)]
        line(cr, pts, lw + 12)
        line(cr, pts, lw, col)
        fore_ang = math.atan2(hx - ex, hy - ey)
    sdx, sdy = tx - hx, ty - hy
    item(cr, "spoon", hx, hy, math.atan2(sdx, -sdy), s=math.hypot(sdx, sdy) / SPOON_LEN)
    if child:
        ell(cr, hx, hy, lw * 0.62, lw * 0.62, SKIN, 5)
    else:
        mitten(cr, hx, hy, fore_ang, thumb=-1)


def lerp2(p, q, u):
    return p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u


def rest_arms(arm_l, arm_r):
    """Old 'stand' numbers point the arms inward (fine for Mía's round tummy, wrong for adults):
    swap any small inward hang for a small outward one."""
    if 0 <= arm_l < 0.6:
        arm_l = -REST
    if -0.6 < arm_r <= 0:
        arm_r = REST
    return arm_l, arm_r


# ------------------------------------------------------------------ Bố Ỉn
def bo(cr, x, y, s=1.0, face=1, t=0.0, mouth_op=0.0, eyes="sleepy", mood="smile",
       arm_l=0.25, arm_r=-0.25, lie=0.0, brush=None, sweat=False, step=0.0, tilt=0.0, hold=None, item_s=1.0,
       cover=False, call=False, eat=None, wear=None, hug=False, crouch=0.0, turn=0.0):
    w = wear or {}
    cr.save()
    cr.translate(x, y)
    cr.rotate(lie * -math.pi / 2 + tilt)
    cr.scale(s * face, s)
    bob = math.sin(t * 3) * 3
    # legs
    lx = math.sin(step) * 22
    for dx, sgn in () if w.get("pants") else ((-35, 1), (35, -1)):
        rrect(cr, dx - 22 + lx * sgn, -125, 44, 125, 18)
        shape(cr, SKIN)
        ell(cr, dx + lx * sgn + 8, -6, 34, 16, (0.35, 0.35, 0.4))
    if w.get("pants"):
        O.legs(cr, w, 35, lx)
    else:   # shorts
        rrect(cr, -82, -195 + crouch * 0.8, 164, 95, 26)
        shape(cr, hexc("#8D939C"))
    cr.translate(0, crouch)      # bending down to a child: the body comes down over the legs
    arm_l, arm_r = rest_arms(arm_l, arm_r)
    blue = hexc(w.get("top", "#5B8DEF"))
    sh_y = -355 + bob
    # left arm always behind the body; right arm behind too while it just hangs (hug: arms drawn by hug_arm)
    hl = None if hug else parent_arm(cr, -82, sh_y, arm_l, 150, blue, thumb=1)
    eating = eat is not None
    r_behind = abs(arm_r) < 0.6 and not hold
    if r_behind and not cover and not call and not eating and not hug:
        hr = parent_arm(cr, 82, sh_y, arm_r, 150, blue, thumb=-1)
    # body polo
    if w.get("top"):
        O.adult_top(cr, w, -375 + bob, 95, 200, 50, lx)
    else:
        rrect(cr, -95, -375 + bob, 190, 200, 50)
        shape(cr, blue)
        line(cr, [(-22, -372 + bob), (0, -335 + bob), (22, -372 + bob)], 6)
        O.extras(cr, w, -375 + bob, 95)
    if w.get("style") != "aodai":   # pig keychain
        ell(cr, 70, -190, 16, 14, hexc("#FF9EB5"), 4)
        ell(cr, 70, -187, 7, 5, hexc("#FF7A9C"), 3)
    if hl:
        mitten(cr, hl[0], hl[1], arm_l, thumb=1)
    if not cover and not call and not eating and not hug:
        if not r_behind:
            hr = parent_arm(cr, 82, sh_y, arm_r, 150, blue, thumb=-1)
        if hold:
            item(cr, hold, hr[0], hr[1] + 10, brush or 0.0, s=item_s)
        mitten(cr, hr[0], hr[1], arm_r, thumb=-1)
    # head
    hy = -475 + bob
    ell(cr, 0, hy, 112, 105, SKIN)
    # messy hair
    cr.move_to(-112, hy - 5)
    pts = [(-118, hy - 70), (-80, hy - 120), (-50, hy - 108), (-20, hy - 140), (15, hy - 112),
           (45, hy - 138), (75, hy - 104), (112, hy - 112), (118, hy - 30), (95, hy - 55),
           (40, hy - 70), (-10, hy - 62), (-60, hy - 72), (-100, hy - 40)]
    if w.get("hat") in ("khan", "santa", "crown", "coi", "taibeo"):   # a hat that covers the head flattens the spikes
        pts = [(-108, hy - 48), (-80, hy - 100), (80, hy - 100), (108, hy - 48), (112, hy - 8)] + pts[10:]
    for p in pts:
        cr.line_to(*p)
    cr.close_path()
    shape(cr, (0.12, 0.1, 0.1), 6)
    O.hat(cr, w, hy - 105, 112)
    turn_face(cr, turn, hy, 112, 105, (0.12, 0.1, 0.1), child=False)
    ex = 40
    mode = {"sleepy": "closed", "open": "open", "shock": "big", "happy": "happy"}[eyes]
    if eyes == "sleepy":
        line(cr, [(-ex - 18, hy + 2), (-ex + 18, hy + 2)], 6)
        line(cr, [(ex - 18, hy + 2), (ex + 18, hy + 2)], 6)
    else:
        eye(cr, -ex, hy, 13, mode)
        eye(cr, ex, hy, 13, mode)
    # dark circles
    for d in (-ex, ex):
        cr.arc(d, hy + 14, 16, 0.2 * math.pi, 0.8 * math.pi)
        cr.set_source_rgb(0.6, 0.52, 0.6)
        cr.set_line_width(4)
        cr.stroke()
    # glasses
    for d in (-ex, ex):
        cr.arc(d, hy, 30, 0, 2 * math.pi)
        cr.set_source_rgb(0.15, 0.15, 0.18)
        cr.set_line_width(4)
        cr.stroke()
    line(cr, [(-ex + 30, hy - 3), (ex - 30, hy - 3)], 4, (0.15, 0.15, 0.18))
    ell(cr, -62, hy + 42, 14, 9, CHEEK, 0)
    ell(cr, 62, hy + 42, 14, 9, CHEEK, 0)
    cr.translate(-turn * 18, 0)       # side view: the whole smile stays in the picture
    mouth(cr, 0, hy + 55, 44, mouth_op, mood)
    cr.restore()       # end of turn_face
    if sweat:
        cr.move_to(105, hy - 70)
        cr.curve_to(85, hy - 30, 125, hy - 30, 105, hy - 70)
        shape(cr, (0.6, 0.85, 1.0), 4)
    if cover:
        elbow_cover(cr, 82, sh_y, hy, 112, 55, blue)
    elif call:
        phone_ear(cr, 82, sh_y, hy, 112, blue)
    elif eating:
        spoon_eat(cr, 82, sh_y, hy + 55, eat, blue, length=150)
    cr.restore()


# ------------------------------------------------------------------ Mẹ Heo
def me(cr, x, y, s=1.0, face=1, t=0.0, mouth_op=0.0, eyes="open", mood="smile",
       arm_l=0.2, arm_r=-0.2, brow=0.0, brush=None, hips=False, step=0.0, hold=None, sweat=False, item_s=1.0,
       lie=0.0, cover=False, call=False, eat=None, wear=None, hug=False, crouch=0.0, turn=0.0):
    w = wear or {}
    cr.save()
    cr.translate(x, y)
    cr.rotate(lie * -math.pi / 2)
    cr.scale(s * face, s)
    bob = math.sin(t * 2.6 + 1) * 3
    lx = math.sin(step) * 20
    if w.get("pants"):
        O.legs(cr, w, 30, lx)
    for dx, sgn in () if w.get("pants") else ((-30, 1), (30, -1)):
        rrect(cr, dx - 20 + lx * sgn, -170, 40, 170, 16)
        shape(cr, hexc("#3E4C7A"))
        ell(cr, dx + lx * sgn + 6, -8, 32, 14, hexc("#FF9EB5"))
    cr.translate(0, crouch)
    sh_y = -365 + bob
    green = hexc(w.get("top", "#6CC58A"))
    arm_l, arm_r = rest_arms(arm_l, arm_r)
    hl = hr = None
    eating = eat is not None
    hips = hips and not eating and not hug
    r_behind = abs(arm_r) < 0.6 and not hold and not hips
    if hips:
        line(cr, [(-80, sh_y), (-130, sh_y + 80), (-78, sh_y + 140)], 42)
        line(cr, [(-80, sh_y), (-130, sh_y + 80), (-78, sh_y + 140)], 30, green)
    elif not hug:
        hl = parent_arm(cr, -80, sh_y, arm_l, 145, green, thumb=1)
        if r_behind and not cover and not call and not eating:
            hr = parent_arm(cr, 80, sh_y, arm_r, 145, green, thumb=-1)
    if w.get("top"):
        O.adult_top(cr, w, -385 + bob, 88, 225, 50, lx)
    else:
        rrect(cr, -88, -385 + bob, 176, 225, 50)
        shape(cr, green)
        O.extras(cr, w, -385 + bob, 88)
    if hips:
        line(cr, [(80, sh_y), (130, sh_y + 80), (78, sh_y + 140)], 42)
        line(cr, [(80, sh_y), (130, sh_y + 80), (78, sh_y + 140)], 30, green)
    elif not hug:
        mitten(cr, hl[0], hl[1], arm_l, thumb=1)
        if not cover and not call and not eating:
            if not r_behind:
                hr = parent_arm(cr, 80, sh_y, arm_r, 145, green, thumb=-1)
            if hold:
                item(cr, hold, hr[0], hr[1] + 10, brush or 0.0, s=item_s)
            mitten(cr, hr[0], hr[1], arm_r, thumb=-1)
    hy = -485 + bob
    # bun
    ell(cr, 0, hy - 125, 52, 46, (0.12, 0.1, 0.1), 6)
    ell(cr, 0, hy, 108, 102, SKIN)
    cr.arc(0, hy - 8, 110, math.pi * 1.02, math.pi * 1.98)
    cr.curve_to(80, hy - 60, 20, hy - 75, -20, hy - 55)
    cr.curve_to(-60, hy - 45, -100, hy - 30, -108, hy - 2)
    cr.close_path()
    shape(cr, (0.12, 0.1, 0.1), 6)
    O.hat(cr, w, hy - 102, 108)
    # pig clip
    ell(cr, 52, hy - 118, 26, 22, hexc("#FF9EB5"), 4)
    ell(cr, 52, hy - 113, 11, 8, hexc("#FF7A9C"), 3)
    ell(cr, 48, hy - 113, 2.5, 3, OUT, 0)
    ell(cr, 56, hy - 113, 2.5, 3, OUT, 0)
    turn_face(cr, turn, hy, 108, 102, (0.12, 0.1, 0.1), child=False)
    ex = 38
    eye(cr, -ex, hy + 4, 14, eyes)
    eye(cr, ex, hy + 4, 14, eyes)
    for d in (-ex, ex) if abs(turn) < 0.5 else ():  # lashes (from the side they read as a frown)
        line(cr, [(d + 12, hy - 12), (d + 20, hy - 20)], 4)
    # brows: right one rises
    line(cr, [(-ex - 18, hy - 30), (-ex + 16, hy - 32)], 6)
    line(cr, [(ex - 16, hy - 32 - brow * 26), (ex + 2, hy - 38 - brow * 34), (ex + 20, hy - 30 - brow * 24)], 6)
    ell(cr, -60, hy + 40, 15, 9, CHEEK, 0)
    ell(cr, 60, hy + 40, 15, 9, CHEEK, 0)
    cr.translate(-turn * 18, 0)       # side view: the whole smile stays in the picture
    mouth(cr, 0, hy + 55, 40, mouth_op, mood)
    cr.restore()       # end of turn_face
    if sweat:
        cr.move_to(100, hy - 60)
        cr.curve_to(80, hy - 20, 120, hy - 20, 100, hy - 60)
        shape(cr, (0.6, 0.85, 1.0), 4)
    if cover:
        elbow_cover(cr, 80, sh_y, hy, 108, 55, green)
    elif call:
        phone_ear(cr, 80, sh_y, hy, 108, green)
    elif eating:
        spoon_eat(cr, 80, sh_y, hy + 55, eat, green, length=145)
    cr.restore()


# ------------------------------------------------------------------ Bà Ngoại / Ông Ngoại (Mẹ's parents, Southern grandparents)
GREY = hexc("#D6D2CC")
GREY_D = hexc("#A8A29B")
BA_TOP = hexc("#A4507F")      # plum áo bà ba with little flowers
BA_FLOWER = hexc("#F7D3E4")
BA_PANTS = hexc("#2F2B35")
JADE = hexc("#56C08C")
ONG_TOP = hexc("#EFE4C8")     # cream áo bà ba
ONG_PANTS = hexc("#7B5D46")
KHAN = hexc("#2B2A30")         # khăn rằn: black + white checks


def turn_face(cr, turn, hy, rx, ry, hair, child=False):
    """Turn the head to the side: turn -1..1, + = the local +x side, 0 = facing us, 1 = a real side view.
    The nose sticks out in front, the back half of the head is hair with the near ear, and the face slides over
    until one eye and half the mouth are left (Liam, 27 Dec 2026: a half turn still looked at the viewer).
    Call it after the hair and before the eyes, then cr.restore() after the mouth."""
    cr.save()
    k = abs(turn)
    if k < 0.02:
        return
    d = 1 if turn > 0 else -1
    nx, ny = d * (rx - 8 + 10 * k), hy + ry * 0.24                      # the nose, on the outline of the face
    ell(cr, nx, ny, 10, 8, SKIN, 6)
    cr.save()
    cr.translate(0, hy); cr.scale(rx - 3, ry - 3); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi)
    cr.restore()
    cr.clip()                                                          # until the caller's restore: the far eye goes behind
    ell(cr, nx - d * 8, ny, 13, 7, SKIN, 0)
    edge = -d * rx * (1 - 0.7 * k)                                     # where the hair at the back of the head ends
    cr.move_to(-d * rx * 1.2, hy - ry)
    cr.line_to(edge + d * 16 * k, hy - ry * 0.55)
    cr.curve_to(edge, hy - ry * 0.3, edge - d * 10 * k, hy + ry * 0.2, edge - d * 34 * k, hy + ry * 0.62)
    cr.line_to(-d * rx * 1.2, hy + ry * 0.9)
    cr.close_path()
    shape(cr, hair, 5)
    ell(cr, edge - d * 6, hy + 16, 14, 18, SKIN, 5)
    cr.rectangle(-d * rx * 1.2, hy - ry, d * (rx * 2.2 - 7 * k), ry * 2)
    cr.clip()                                                          # a little inside the front edge: hides the far eye
    cr.translate(d * k * rx * 0.71, k * (-5 if child else 7))          # a child looks up, a grown-up looks down


def old_eye(cr, x, y, r, mode="open"):
    """Grandparent eye: smaller, with smile wrinkles; 'smug' = half-closed lid."""
    if mode == "smug":
        eye(cr, x, y, r, "open")
        cr.save()
        cr.rectangle(x - r * 1.4, y - r * 1.5, r * 2.8, r * 1.45)
        cr.clip()
        ell(cr, x, y, r * 0.95, r * 1.15, SKIN, 0)
        cr.restore()
        line(cr, [(x - r * 1.0, y - r * 0.05), (x + r * 1.0, y - r * 0.05)], 5)
        return
    if mode == "shock":
        ell(cr, x, y, r * 1.35, r * 1.5, (1, 1, 1), 4)
        eye(cr, x, y, r * 0.8, "open")
        return
    eye(cr, x, y, r, {"sleepy": "closed"}.get(mode, mode))


def crows_feet(cr, ex, hy):
    for sgn in (-1, 1):
        x0 = sgn * (ex + 24)
        line(cr, [(x0, hy - 4), (x0 + sgn * 12, hy - 10)], 3, GREY_D)
        line(cr, [(x0, hy + 4), (x0 + sgn * 12, hy + 9)], 3, GREY_D)


def _grand(cr, x, y, s, face, lie, step, t, body, head, sx, sh0, length, col, arm_l, arm_r, hips, hold, brush,
           item_s, bracelet=None, cover=False, call=False, mouth_dy=58, eat=None, hug=False, crouch=0.0, turn=0.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(lie * -math.pi / 2)
    cr.scale(s * face, s)
    bob = math.sin(t * 2.2 + 2) * 2.5
    lx = math.sin(step) * 18
    sh_y = sh0 + bob
    arm_l, arm_r = rest_arms(arm_l, arm_r)
    body("legs", bob, lx)
    cr.translate(0, crouch)
    hl = hr = None
    eating = eat is not None
    hips = hips and not eating and not hug
    r_behind = abs(arm_r) < 0.6 and not hold and not hips
    if hips:
        for sgn in (-1,):
            pts = [(sgn * sx, sh_y), (sgn * (sx + 48), sh_y + 78), (sgn * (sx - 2), sh_y + 136)]
            line(cr, pts, 42)
            line(cr, pts, 30, col)
    elif not hug:
        hl = parent_arm(cr, -sx, sh_y, arm_l, length, col, thumb=1)
        if r_behind and not cover and not call and not eating:
            hr = parent_arm(cr, sx, sh_y, arm_r, length, col, thumb=-1)
    body("top", bob, lx)
    if hips:
        pts = [(sx, sh_y), (sx + 48, sh_y + 78), (sx - 2, sh_y + 136)]
        line(cr, pts, 42)
        line(cr, pts, 30, col)
        if bracelet:
            ell(cr, sx + 2, sh_y + 128, 17, 7, bracelet, 4)
    elif not hug:
        if bracelet:
            ell(cr, hl[0], hl[1] - 6, 17, 7, bracelet, 4)
        mitten(cr, hl[0], hl[1], arm_l, thumb=1)
        if not cover and not call and not eating:
            if not r_behind:
                hr = parent_arm(cr, sx, sh_y, arm_r, length, col, thumb=-1)
            if hold:
                item(cr, hold, hr[0], hr[1] + 10, brush or 0.0, s=item_s)
            mitten(cr, hr[0], hr[1], arm_r, thumb=-1)
    head(bob)
    if cover:
        elbow_cover(cr, sx, sh_y, sh0 - 116 + bob, 105, mouth_dy, col)
    elif call:
        phone_ear(cr, sx, sh_y, sh0 - 116 + bob, 104, col)
    elif eating:
        spoon_eat(cr, sx, sh_y, sh0 - 116 + bob + mouth_dy, eat, col, length=length)
    cr.restore()


def ba(cr, x, y, s=1.0, face=1, t=0.0, mouth_op=0.0, eyes="open", mood="smile",
       arm_l=0.2, arm_r=-0.2, brush=None, hips=False, step=0.0, hold=None, sweat=False, item_s=1.0, lie=0.0,
       cover=False, call=False, eat=None, wear=None, hug=False, crouch=0.0, turn=0.0):
    """Bà Ngoại: grey bun with a hairpin, plum áo bà ba with little flowers, jade bracelet."""
    w = wear or {}
    top_col = hexc(w["top"]) if w.get("top") else BA_TOP

    def body(part, bob, lx):
        if part == "legs":
            if w.get("pants"):
                O.legs(cr, w, 28, lx)
                return
            for dx, sgn in ((-28, 1), (28, -1)):
                rrect(cr, dx - 21 + lx * sgn, -165, 42, 165, 14)
                shape(cr, BA_PANTS)
                ell(cr, dx + lx * sgn + 6, -8, 30, 13, hexc("#B07A4F"))
            return
        top = -372 + bob
        if w.get("top"):
            O.adult_top(cr, w, top, 86, 232, 44, lx)
            return
        rrect(cr, -86, top, 172, 232, 44)
        cr.save()
        cr.clip_preserve()
        cr.set_source_rgb(*BA_TOP)
        cr.fill_preserve()
        cr.new_path()
        for i, fy in enumerate(range(int(top) + 40, int(top) + 230, 46)):
            for fx in range(-70 + (i % 2) * 28, 90, 56):
                for k in range(5):
                    a = k * 2 * math.pi / 5
                    cr.arc(fx + math.cos(a) * 6, fy + math.sin(a) * 6, 4.5, 0, 2 * math.pi)
                    cr.new_sub_path()
        cr.set_source_rgb(*BA_FLOWER)
        cr.fill()
        cr.restore()
        cr.set_source_rgb(*OUT)
        cr.set_line_width(7)
        cr.stroke()
        # áo bà ba: buttons down the middle + two low pockets
        line(cr, [(0, top + 18), (0, top + 228)], 4, hexc("#7E3A61"))
        for by in (top + 50, top + 100, top + 150):
            ell(cr, 0, by, 6, 6, (1, 1, 1), 3)
        for sgn in (-1, 1):
            rrect(cr, sgn * 52 - 24, top + 165, 48, 38, 8)
            shape(cr, BA_TOP, 4)
        O.extras(cr, w, top, 86)

    def head(bob):
        hy = -468 + bob
        ell(cr, 0, hy - 112, 50, 42, GREY, 6)                 # bun
        line(cr, [(-62, hy - 128), (64, hy - 100)], 7, hexc("#8C5A3C"))   # hairpin
        ell(cr, 66, hy - 100, 8, 8, JADE, 3)
        for sgn in (-1, 1):
            if sgn * turn < 0.5:      # the ear on the far side of a turned head is hidden
                ell(cr, sgn * 98, hy + 14, 15, 19, SKIN, 6)        # ears
            if abs(turn) < 0.5:
                ell(cr, sgn * 99, hy + 36, 5, 5, hexc("#F5C542"), 2)  # small gold earrings
        ell(cr, 0, hy, 100, 96, SKIN)
        # grey hair combed back with a middle part
        cr.arc(0, hy - 6, 102, math.pi * 1.03, math.pi * 1.97)
        cr.curve_to(85, hy - 40, 40, hy - 62, 0, hy - 66)
        cr.curve_to(-40, hy - 62, -85, hy - 40, -101, hy - 10)
        cr.close_path()
        shape(cr, GREY, 6)
        line(cr, [(0, hy - 98), (0, hy - 68)], 4, GREY_D)
        for sgn in (-1, 1):
            line(cr, [(sgn * 18, hy - 92), (sgn * 52, hy - 62)], 3, GREY_D)
        O.hat(cr, w, hy - 96, 100)
        turn_face(cr, turn, hy, 100, 96, GREY, child=False)
        ex = 36
        old_eye(cr, -ex, hy + 6, 12, eyes)
        old_eye(cr, ex, hy + 6, 12, eyes)
        crows_feet(cr, ex, hy + 6)
        for sgn in (-1, 1):  # thin grey brows
            line(cr, [(sgn * (ex + 16), hy - 18), (sgn * ex, hy - 25), (sgn * (ex - 16), hy - 20)], 5, GREY_D)
        ell(cr, -58, hy + 40, 15, 9, CHEEK, 0)
        ell(cr, 58, hy + 40, 15, 9, CHEEK, 0)
        for sgn in (-1, 1):   # smile lines
            cr.arc(sgn * 34, hy + 50, 14, (0.6 if sgn < 0 else -0.1) * math.pi, (1.1 if sgn < 0 else 0.4) * math.pi)
            cr.set_source_rgb(*GREY_D)
            cr.set_line_width(3)
            cr.stroke()
        cr.translate(-turn * 18, 0)       # side view: the whole smile stays in the picture
        mouth(cr, 0, hy + 56, 38, mouth_op, mood)
        cr.restore()       # end of turn_face
        if sweat:
            cr.move_to(96, hy - 56)
            cr.curve_to(76, hy - 16, 116, hy - 16, 96, hy - 56)
            shape(cr, (0.6, 0.85, 1.0), 4)

    _grand(cr, x, y, s, face, lie, step, t, body, head, 78, -352, 140, top_col, arm_l, arm_r, hips, hold, brush,
           item_s, bracelet=JADE, cover=cover, call=call, mouth_dy=56, eat=eat, hug=hug, crouch=crouch)


def ong(cr, x, y, s=1.0, face=1, t=0.0, mouth_op=0.0, eyes="open", mood="smile",
        arm_l=0.2, arm_r=-0.2, brush=None, hips=False, step=0.0, hold=None, sweat=False, item_s=1.0, lie=0.0,
       cover=False, call=False, eat=None, wear=None, hug=False, crouch=0.0, turn=0.0):
    """Ông Ngoại: bald top, white side hair, bushy white brows + moustache, cream áo bà ba, khăn rằn."""
    w = wear or {}
    top_col = hexc(w["top"]) if w.get("top") else ONG_TOP

    def body(part, bob, lx):
        if part == "legs":
            if w.get("pants"):
                O.legs(cr, w, 32, lx)
                return
            for dx, sgn in ((-32, 1), (32, -1)):
                rrect(cr, dx - 22 + lx * sgn, -160, 44, 160, 14)
                shape(cr, ONG_PANTS)
                ell(cr, dx + lx * sgn + 6, -8, 32, 14, hexc("#4A3A30"))
            return
        top = -365 + bob
        if w.get("top"):
            O.adult_top(cr, w, top, 92, 222, 52, lx)
            return
        rrect(cr, -92, top, 184, 222, 52)
        shape(cr, ONG_TOP)
        line(cr, [(0, top + 20), (0, top + 218)], 4, hexc("#C9B98F"))
        for by in (top + 60, top + 110, top + 160):
            ell(cr, 0, by, 6, 6, hexc("#8C6A4A"), 3)
        for sgn in (-1, 1):
            rrect(cr, sgn * 56 - 25, top + 158, 50, 40, 8)
            shape(cr, ONG_TOP, 4)
        # khăn rằn around the neck, one end hanging on his chest
        cr.save()
        rrect(cr, -70, top - 8, 140, 34, 16)
        cr.move_to(30, top + 14)
        cr.line_to(68, top + 14)
        cr.line_to(62, top + 120)
        cr.line_to(34, top + 120)
        cr.close_path()
        cr.clip_preserve()
        cr.set_source_rgb(*KHAN)
        cr.fill_preserve()
        cr.new_path()
        for i, xx in enumerate(range(-80, 80, 16)):
            for j, yy in enumerate(range(int(top) - 10, int(top) + 130, 16)):
                if (i + j) % 2 == 0:
                    cr.rectangle(xx, yy, 9, 9)
        cr.set_source_rgb(0.95, 0.95, 0.93)
        cr.fill()
        cr.restore()
        rrect(cr, -70, top - 8, 140, 34, 16)
        cr.set_source_rgb(*OUT); cr.set_line_width(5); cr.stroke()
        cr.move_to(30, top + 26); cr.line_to(34, top + 120); cr.line_to(62, top + 120); cr.line_to(68, top + 26)
        cr.stroke()
        for fx in range(38, 62, 7):   # fringe
            line(cr, [(fx, top + 122), (fx, top + 134)], 3, KHAN)
        if w.get("pin"):       # the scarf hangs on this side, so his rose sits on the other
            O.rose(cr, -50, top + 72, w["pin"])

    def head(bob):
        hy = -462 + bob
        for sgn in (-1, 1):
            if sgn * turn < 0.5:      # the ear on the far side of a turned head is hidden
                ell(cr, sgn * 100, hy + 12, 16, 20, SKIN, 6)        # ears
        ell(cr, 0, hy, 104, 98, SKIN)
        # white hair on the sides only (bald top)
        for sgn in (-1, 1):
            if sgn * turn > 0.5:      # side view: only the near side
                continue
            cr.move_to(sgn * 104, hy + 6)
            cr.curve_to(sgn * 112, hy - 40, sgn * 96, hy - 66, sgn * 66, hy - 72)
            cr.curve_to(sgn * 76, hy - 46, sgn * 84, hy - 20, sgn * 84, hy + 10)
            cr.close_path()
            shape(cr, GREY, 6)
        cr.arc(-24, hy - 70, 16, 1.15 * math.pi, 1.85 * math.pi)   # shine + forehead lines
        cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(6); cr.stroke()
        for k in range(2):
            cr.arc(0, hy + 60 - k * 12, 120, 1.38 * math.pi, 1.62 * math.pi)
            cr.set_source_rgb(*GREY_D); cr.set_line_width(3); cr.stroke()
        O.hat(cr, w, hy - 98, 104)
        turn_face(cr, turn, hy, 104, 98, GREY, child=False)
        ex = 38
        old_eye(cr, -ex, hy + 6, 12, eyes)
        old_eye(cr, ex, hy + 6, 12, eyes)
        crows_feet(cr, ex, hy + 6)
        brow_up = 10 if eyes == "shock" else 0
        for sgn in (-1, 1):   # bushy white brows: three fluffy puffs, outer end lower
            for k, (dx, dy, r) in enumerate(((-16, 2, 10), (0, -3, 12), (16, 3, 10))):
                ell(cr, sgn * (ex + dx * sgn * -1), hy - 30 - brow_up + dy + (k - 1) * sgn * 0,
                    r * 1.1, r * 0.85, (0.97, 0.97, 0.95), 4)
        ell(cr, -60, hy + 38, 14, 8, CHEEK, 0)
        ell(cr, 60, hy + 38, 14, 8, CHEEK, 0)
        cr.translate(-turn * 18, 0)       # side view: the whole smile stays in the picture
        mouth(cr, 0, hy + 60, 38, mouth_op, mood)
        # white moustache over the top lip
        for sgn in (-1, 1):
            cr.move_to(0, hy + 36)
            cr.curve_to(sgn * 20, hy + 30, sgn * 46, hy + 34, sgn * 54, hy + 52)
            cr.curve_to(sgn * 36, hy + 50, sgn * 16, hy + 50, 0, hy + 46)
            cr.close_path()
            shape(cr, (0.97, 0.97, 0.95), 5)
        cr.restore()       # end of turn_face
        if sweat:
            cr.move_to(100, hy - 52)
            cr.curve_to(80, hy - 12, 120, hy - 12, 100, hy - 52)
            shape(cr, (0.6, 0.85, 1.0), 4)

    _grand(cr, x, y, s, face, lie, step, t, body, head, 84, -345, 145, top_col, arm_l, arm_r, hips, hold, brush,
           item_s, cover=cover, call=call, mouth_dy=60, eat=eat, hug=hug, crouch=crouch)


# ------------------------------------------------------------------ Bà Nội / Ông Nội (Bố's parents, they live in the countryside)
CURL = hexc("#BDB7B2")
CURL_D = hexc("#8F8984")
BA_NOI_TOP = hexc("#5FA9A5")       # teal áo bà ba with white dots
ONG_NOI_TOP = hexc("#F2F6FA")      # striped pyjama shirt
ONG_NOI_STRIPE = hexc("#8FB3D9")


def glasses(cr, ex, y, r, col, square=False):
    for sgn in (-1, 1):
        if square:
            rrect(cr, sgn * ex - r, y - r * 0.8, 2 * r, 1.6 * r, 8)
        else:
            cr.new_sub_path()
            cr.arc(sgn * ex, y, r, 0, 2 * math.pi)
        cr.set_source_rgb(*col)
        cr.set_line_width(5)
        cr.stroke()
    line(cr, [(-ex + r, y - 3), (ex - r, y - 3)], 5, col)


def ba_noi(cr, x, y, s=1.0, face=1, t=0.0, mouth_op=0.0, eyes="open", mood="smile",
           arm_l=0.2, arm_r=-0.2, brush=None, hips=False, step=0.0, hold=None, sweat=False, item_s=1.0, lie=0.0,
           cover=False, call=False, eat=None, wear=None, hug=False, crouch=0.0, turn=0.0):
    """Bà Nội: short permed grey curls, round gold glasses, teal áo bà ba with white dots."""
    w = wear or {}
    top_col = hexc(w["top"]) if w.get("top") else BA_NOI_TOP

    def body(part, bob, lx):
        if part == "legs":
            if w.get("pants"):
                O.legs(cr, w, 28, lx)
                return
            for dx, sgn in ((-28, 1), (28, -1)):
                rrect(cr, dx - 21 + lx * sgn, -165, 42, 165, 14)
                shape(cr, hexc("#3A3530"))
                ell(cr, dx + lx * sgn + 6, -8, 30, 13, hexc("#6E8B5B"))
            return
        top = -372 + bob
        if w.get("top"):
            O.adult_top(cr, w, top, 88, 230, 44, lx)
            return
        rrect(cr, -88, top, 176, 230, 44)
        cr.save()
        cr.clip_preserve()
        cr.set_source_rgb(*BA_NOI_TOP)
        cr.fill()
        for i, fy in enumerate(range(int(top) + 30, int(top) + 230, 34)):
            for fx in range(-80 + (i % 2) * 20, 100, 40):
                ell(cr, fx, fy, 5, 5, (1, 1, 1), 0)
        cr.restore()
        rrect(cr, -88, top, 176, 230, 44)
        cr.set_source_rgb(*OUT); cr.set_line_width(7); cr.stroke()
        line(cr, [(0, top + 18), (0, top + 226)], 4, hexc("#3F7F7B"))
        for by in (top + 50, top + 100, top + 150):
            ell(cr, 0, by, 6, 6, hexc("#F5C542"), 3)
        for sgn in (-1, 1):
            rrect(cr, sgn * 52 - 24, top + 165, 48, 38, 8)
            shape(cr, BA_NOI_TOP, 4)
        O.extras(cr, w, top, 88)

    def head(bob):
        hy = -468 + bob
        for k in range(9):          # permed curls around the head
            a = math.pi * (1.0 + k / 8)
            ell(cr, math.cos(a) * 96, hy - 6 + math.sin(a) * 92, 32, 30, CURL, 6)
        for sgn in (-1, 1):
            ell(cr, sgn * 98, hy + 20, 24, 24, CURL, 6)
            ell(cr, sgn * 97, hy + 42, 6, 6, (1, 1, 1), 3)       # pearl earrings
        ell(cr, 0, hy, 98, 95, SKIN)
        for k, (dx, dy, r) in enumerate(((-70, -58, 24), (-38, -76, 27), (0, -82, 28), (38, -76, 27), (70, -58, 24))):
            ell(cr, dx, hy + dy, r, r * 0.88, CURL, 5)           # fringe
            cr.new_sub_path(); cr.arc(dx, hy + dy, r * 0.45, 0.4, 4.2)
            cr.set_source_rgb(*CURL_D); cr.set_line_width(3); cr.stroke()
        O.hat(cr, w, hy - 104, 104)
        turn_face(cr, turn, hy, 100, 96, CURL, child=False)
        ex = 37
        for sgn in (-1, 1):
            old_eye(cr, sgn * ex, hy + 8, 12, eyes)
            line(cr, [(sgn * (ex + 16), hy - 30), (sgn * ex, hy - 35), (sgn * (ex - 16), hy - 31)], 5, CURL_D)
        glasses(cr, ex, hy + 8, 29, hexc("#C9982E"))
        for sgn in (-1, 1):
            ell(cr, sgn * 60, hy + 48, 15, 9, CHEEK, 0)
            line(cr, [(sgn * 40, hy + 46), (sgn * 44, hy + 58)], 3, GREY_D)
        cr.translate(-turn * 18, 0)       # side view: the whole smile stays in the picture
        mouth(cr, 0, hy + 57, 38, mouth_op, mood)
        cr.restore()       # end of turn_face
        if sweat:
            cr.move_to(106, hy - 56)
            cr.curve_to(86, hy - 16, 126, hy - 16, 106, hy - 56)
            shape(cr, (0.6, 0.85, 1.0), 4)

    _grand(cr, x, y, s, face, lie, step, t, body, head, 80, -352, 140, top_col, arm_l, arm_r, hips, hold, brush,
           item_s, cover=cover, call=call, mouth_dy=57, eat=eat, hug=hug, crouch=crouch)


def ong_noi(cr, x, y, s=1.0, face=1, t=0.0, mouth_op=0.0, eyes="open", mood="smile",
            arm_l=0.2, arm_r=-0.2, brush=None, hips=False, step=0.0, hold=None, sweat=False, item_s=1.0, lie=0.0,
            cover=False, call=False, eat=None, wear=None, hug=False, crouch=0.0, turn=0.0):
    """Ông Nội: Bố's spiky hair gone white, square glasses, a little white beard, striped pyjama shirt."""
    w = wear or {}
    top_col = hexc(w["top"]) if w.get("top") else hexc("#C9DCEF")

    def body(part, bob, lx):
        if part == "legs":
            if w.get("pants"):
                O.legs(cr, w, 32, lx)
                return
            for dx, sgn in ((-32, 1), (32, -1)):
                rrect(cr, dx - 23 + lx * sgn, -160, 46, 160, 14)
                shape(cr, hexc("#5F7FA6"))
                ell(cr, dx + lx * sgn + 6, -8, 32, 14, hexc("#8C5A3C"))
            return
        top = -365 + bob
        if w.get("top"):
            O.adult_top(cr, w, top, 92, 222, 52, lx)
            return
        rrect(cr, -92, top, 184, 222, 52)
        cr.save()
        cr.clip_preserve()
        cr.set_source_rgb(*ONG_NOI_TOP)
        cr.fill()
        for fx in range(-84, 100, 28):
            cr.rectangle(fx - 5, top, 10, 230)
        cr.set_source_rgb(*ONG_NOI_STRIPE)
        cr.fill()
        cr.restore()
        rrect(cr, -92, top, 184, 222, 52)
        cr.set_source_rgb(*OUT); cr.set_line_width(7); cr.stroke()
        line(cr, [(0, top + 40), (0, top + 218)], 4, hexc("#5F7FA6"))
        for by in (top + 70, top + 115, top + 160):
            ell(cr, 0, by, 6, 6, (1, 1, 1), 3)
        for sgn in (-1, 1):         # open pyjama collar
            cr.move_to(0, top + 44); cr.line_to(sgn * 46, top + 34); cr.line_to(sgn * 40, top - 2); cr.line_to(sgn * 14, top - 2)
            cr.close_path()
            shape(cr, hexc("#C9DCEF"), 5)
        O.extras(cr, w, top, 92)

    def head(bob):
        hy = -461 + bob
        for sgn in (-1, 1):
            if sgn * turn < 0.5:      # the ear on the far side of a turned head is hidden
                ell(cr, sgn * 100, hy + 12, 16, 20, SKIN, 6)
        ell(cr, 0, hy, 103, 98, SKIN)
        # Bố's spiky hair, white and a little thinner
        cr.move_to(-104, hy + 2)
        spikes = [(-112, hy - 58), (-84, hy - 98), (-54, hy - 92), (-24, hy - 122), (10, hy - 98), (40, hy - 120), (68, hy - 92),
                  (104, hy - 88)]
        if w.get("hat") in ("khan", "santa", "crown", "coi", "taibeo"):
            spikes = [(-100, hy - 46), (-74, hy - 94), (74, hy - 94), (100, hy - 46)]
        for p in spikes + [(106, hy + 2), (88, hy - 44), (40, hy - 66), (-6, hy - 60), (-52, hy - 68), (-90, hy - 38)]:
            cr.line_to(*p)
        cr.close_path()
        shape(cr, hexc("#ECE9E4"), 6)
        O.hat(cr, w, hy - 98, 104)
        turn_face(cr, turn, hy, 103, 98, hexc("#ECE9E4"), child=False)
        ex = 38
        up = 8 if eyes == "shock" else 0
        for sgn in (-1, 1):
            old_eye(cr, sgn * ex, hy + 8, 12, eyes)
            line(cr, [(sgn * (ex + 20), hy - 27 - up), (sgn * (ex - 16), hy - 32 - up)], 9, hexc("#A8A29B"))
        glasses(cr, ex, hy + 8, 30, (0.25, 0.22, 0.24), square=True)
        ell(cr, -64, hy + 46, 14, 8, CHEEK, 0)
        ell(cr, 64, hy + 46, 14, 8, CHEEK, 0)
        # little white beard on the chin, under the mouth
        cr.move_to(-26, hy + 82)
        cr.curve_to(-22, hy + 74, 22, hy + 74, 26, hy + 82)
        cr.curve_to(24, hy + 112, 10, hy + 124, 0, hy + 134)
        cr.curve_to(-10, hy + 124, -24, hy + 112, -26, hy + 82)
        cr.close_path()
        shape(cr, (0.97, 0.97, 0.95), 5)
        cr.translate(-turn * 18, 0)       # side view: the whole smile stays in the picture
        mouth(cr, 0, hy + 56, 38, mouth_op, mood)
        cr.restore()       # end of turn_face
        if sweat:
            cr.move_to(100, hy - 52)
            cr.curve_to(80, hy - 12, 120, hy - 12, 100, hy - 52)
            shape(cr, (0.6, 0.85, 1.0), 4)

    _grand(cr, x, y, s, face, lie, step, t, body, head, 84, -345, 145, top_col, arm_l, arm_r, hips, hold, brush,
           item_s, cover=cover, call=call, mouth_dy=56, eat=eat, hug=hug, crouch=crouch)


# ------------------------------------------------------------------ Mía (girl) — matches the page profile picture
HAIR = hexc("#3B2A27")
MIA_GREEN = hexc("#8DD27E")
MIA_STRIPE = hexc("#62AD5F")
MIA_BOW = hexc("#F06BA8")


def mia_eye(cr, x, y, mode="open", outer=1):
    if mode in ("closed", "happy"):
        eye(cr, x, y, 15, mode)
        return
    r = 1.25 if mode == "big" else 1.0
    ell(cr, x, y, 15 * r, 19 * r, (0.17, 0.11, 0.1), 0)
    ell(cr, x + 5 * r, y - 6 * r, 7 * r, 7 * r, (1, 1, 1), 0)
    ell(cr, x - 6 * r, y + 7 * r, 3.5 * r, 3.5 * r, (1, 1, 1), 0)
    if not outer:
        return
    # lashes on the outer top corner
    ox = x + outer * 13 * r
    line(cr, [(ox, y - 14 * r), (ox + outer * 9, y - 22 * r)], 4)
    line(cr, [(ox + outer * 4, y - 6 * r), (ox + outer * 14, y - 11 * r)], 4)


def mia_bow(cr, x, y, ang, col=None):
    cr.save()
    cr.translate(x, y)
    cr.rotate(ang)
    for sgn in (-1, 1):
        cr.move_to(0, 0)
        cr.line_to(sgn * 26, -14)
        cr.line_to(sgn * 26, 14)
        cr.close_path()
        shape(cr, hexc(col) if col else MIA_BOW, 5)
    ell(cr, 0, 0, 9, 9, tuple(c * 0.88 for c in hexc(col)) if col else hexc("#E8448C"), 4)
    cr.restore()


def mia(cr, x, y, s=1.0, face=1, t=0.0, mouth_op=0.0, eyes="open", mood="smile",
        arm_l=0.3, arm_r=-0.3, brush=None, head_rot=0.0, step=0.0, teeth=False, point=False, hold=None,
        lie=0.0, sweat=False, hold_l=None, brushing=False, hips=False, cover=False, call=False, eat=None, wear=None, hug=False, crouch=0.0, turn=0.0, look=None,
        bite=None):
    """Mía, or another child with `look` (friends.LOOKS): same rig and poses, their own hair and clothes."""
    w = wear or {}
    green = hexc(look["top"]) if look else hexc(w["top"]) if w.get("top") else MIA_GREEN      # sleeves and onesie
    dressed = w.get("style") in ("aodai", "dress")
    cr.save()
    cr.translate(x, y)
    cr.rotate(lie * -math.pi / 2)
    cr.scale(s * face, s)
    bob = abs(math.sin(step)) * -14 + math.sin(t * 4) * 2
    lx = math.sin(step) * 16
    for dx, sgn in () if dressed or look else ((-30, 1), (30, -1)):
        ell(cr, dx + lx * sgn, -16 + bob * 0.3, 32, 20, green)
    sh_y = -140 + bob
    if point:
        arm(cr, 55, sh_y, -math.pi * 0.5, 85, green, lw=28)
    # round onesie with horizontal stripes
    cy = -88 + bob

    def body_path():
        cr.save()
        cr.translate(0, cy)
        cr.scale(74, 84)
        cr.arc(0, 0, 1, 0, 2 * math.pi)
        cr.restore()
    if look:
        F.kid_body(cr, look, cy, bob, lx)
    elif dressed:
        O.mia_body(cr, w, cy, bob, lx)
    else:
        body_path()
        cr.save()
        cr.clip_preserve()
        cr.set_source_rgb(*green)
        cr.fill()
        stripe = w["stripe"] and hexc(w["stripe"]) if "stripe" in w else MIA_STRIPE
        if stripe:
            for k in range(4):
                cr.rectangle(-90, cy - 58 + k * 40, 180, 13)
            cr.set_source_rgb(*stripe)
            cr.fill()
        cr.restore()
        body_path()
        cr.set_source_rgb(*OUT)
        cr.set_line_width(7)
        cr.stroke()
        O.extras(cr, w, cy - 78, 74, 0.8, child=True)
    if hold_l == "bowl":   # small bowl held in front of her tummy
        arm(cr, -60, sh_y, -0.9, 62, green, lw=28)
        cr.save()
        cr.translate(-20, sh_y + 72)
        cr.scale(0.75, 0.75)
        cr.move_to(-55, -30); cr.curve_to(-50, 30, 50, 30, 55, -30); cr.close_path()
        shape(cr, (1, 1, 1), 6)
        ell(cr, 0, -30, 55, 12, hexc("#FFE6A8"), 6)
        cr.restore()
    elif hug:    # both arms are around someone: drawn by hug_arm
        pass
    elif hips:   # hands on hips, elbows out (copying a grown-up)
        for sgn in (-1, 1):
            if sgn == 1 and (point or brushing):
                continue
            pts = [(sgn * 58, sh_y), (sgn * 104, sh_y + 34), (sgn * 70, sh_y + 66)]
            line(cr, pts, 40)
            line(cr, pts, 28, green)
            ell(cr, sgn * 70, sh_y + 66, 17, 17, SKIN, 5)
    else:
        arm(cr, -60, sh_y, arm_l, 70, green, lw=28)
    if not point and not brushing and not hips and not cover and not call and eat is None and not hug and bite is None:
        hr = arm(cr, 60, sh_y, arm_r, 70, green, lw=28)
        if hold:
            item(cr, hold, hr[0], hr[1] + 8, brush or 0.0, s=0.8)
    # head
    hy = -240 + bob
    cr.save()
    cr.translate(0, hy + 60)
    cr.rotate(head_rot)
    cr.translate(0, -(hy + 60))
    # pigtail buns and ears (behind the head)
    if look:
        F.kid_hair_back(cr, look, hy, turn)
    for sgn in () if look else (-1, 1):
        ell(cr, sgn * 90, hy - 12, 25, 28, HAIR, 6)
        if sgn * turn < 0.5:
            ell(cr, sgn * 94, hy + 18, 16, 19, SKIN, 6)
    ell(cr, 0, hy, 98, 92, SKIN)
    if look:
        F.kid_hair_front(cr, look, hy)
    else:
        # hair cap with a wavy fringe
        cr.arc(0, hy, 99, math.pi * 1.07, math.pi * 1.93)
        cr.curve_to(78, hy - 54, 50, hy - 62, 22, hy - 58)
        cr.curve_to(10, hy - 48, -6, hy - 46, -16, hy - 58)
        cr.curve_to(-46, hy - 64, -78, hy - 52, -92, hy - 34)
        cr.close_path()
        shape(cr, HAIR, 6)
        O.hat(cr, w, hy - 95, 90)
        mia_bow(cr, -70, hy - 66, -0.35, w.get("bows"))
        mia_bow(cr, 70, hy - 66, 0.35, w.get("bows"))
    turn_face(cr, turn, hy, 98, 92, hexc(look["hair"]) if look else HAIR, child=True)
    ex = 38
    boy = bool(look) and look["style"] == "short"        # no eyelashes
    mia_eye(cr, -ex, hy + 8, eyes, 0 if boy else -1)
    mia_eye(cr, ex, hy + 8, eyes, 0 if boy else 1)
    for sgn in (-1, 1):  # thin arched brows; angry: thick and pulled down toward the nose
        if mood == "angry":
            line(cr, [(sgn * (ex + 22), hy - 34), (sgn * (ex - 20), hy - 14)], 9)
            continue
        cr.move_to(sgn * (ex + 18), hy - 24)
        cr.curve_to(sgn * (ex + 8), hy - 34, sgn * (ex - 8), hy - 34, sgn * (ex - 18), hy - 26)
        cr.set_source_rgb(*OUT)
        cr.set_line_width(5)
        cr.stroke()
    cheek = (hexc("#EE6A62"), 25, 16) if mood == "angry" else (hexc("#F4A6A0"), 20, 12)
    ell(cr, -60, hy + 38, cheek[1], cheek[2], cheek[0], 0)
    ell(cr, 60, hy + 38, cheek[1], cheek[2], cheek[0], 0)
    my = hy + 50
    cr.translate(-turn * 18, 0)       # side view: the whole smile stays in the picture
    if mouth_op <= 0.08 and mood in ("smile", "grin"):
        w = 26 if mood == "smile" else 36
        cr.move_to(-w, my - 4)
        cr.curve_to(-w * 0.5, my + w * 0.9, w * 0.5, my + w * 0.9, w, my - 4)
        cr.curve_to(w * 0.4, my + 4, -w * 0.4, my + 4, -w, my - 4)
        shape(cr, hexc("#B8434A"), 5)
        if not look:
            rrect(cr, -7, my - 1, 14, 11, 2)   # her one front tooth
            shape(cr, (1, 1, 1), 3)
    else:
        mouth(cr, 0, my, 34, mouth_op, mood, teeth)
    cr.restore()       # end of turn_face
    if sweat:
        cr.move_to(92, hy - 50)
        cr.curve_to(74, hy - 15, 110, hy - 15, 92, hy - 50)
        shape(cr, (0.6, 0.85, 1.0), 4)
    cr.restore()
    if brushing:   # hand up by her chin, brush head in her mouth, scrubbing side to side (in front of the face)
        w = math.sin(t * 20) * 12
        hx, hy2 = 74 + w * 0.5, my + 24
        dx, dy = hx - 60, hy2 - sh_y
        arm(cr, 60, sh_y, math.atan2(dx, dy), max(20.0, math.hypot(dx, dy)), green, lw=28)
        tx, ty = w, my + 2
        ddx, ddy = tx - hx, ty - hy2
        toothbrush(cr, hx, hy2, math.atan2(ddx, -ddy), hexc("#FF8FB8"),
                   length=max(30.0, math.hypot(ddx, ddy) - 17), wet=True)
    if cover:
        elbow_cover(cr, 60, sh_y, hy, 98, my - hy, green, lw=30)
    elif call:
        phone_ear(cr, 60, sh_y, hy, 94, green, lw=28, child=True)
    elif eat is not None and not brushing and not point:
        spoon_eat(cr, 60, sh_y, my, eat, green, lw=28, child=True)
    elif bite is not None:     # finger food: (what, 0-1), the tip really goes to her mouth, in front of the face
        name, k = bite
        ang = -0.75
        reach_ = BANANA_LEN[name] * 0.8 - 12
        tx, ty = 6 + (1 - k) * 46, my + 6 + (1 - k) * 46      # where the tip is
        hx, hy2 = tx - math.sin(ang) * reach_, ty + math.cos(ang) * reach_
        dx, dy = hx - 60, hy2 - sh_y
        arm(cr, 60, sh_y, math.atan2(dx, dy), max(20.0, math.hypot(dx, dy)), green, lw=28)
        item(cr, name, hx, hy2, ang, s=0.8)
        ell(cr, hx, hy2 + 4, 17, 17, SKIN, 5)
        SPOON_LOG.append(cr.user_to_device(tx, ty))
    cr.restore()


# ------------------------------------------------------------------ Nóc (brown toy poodle) — matches the profile picture
NOC_C = hexc("#C27E45")
NOC_D = hexc("#9A5A2C")
NOC_M = hexc("#E0AE7E")


def noc(cr, x, y, s=1.0, face=1, t=0.0, mouth_op=0.0, eyes="open", chin=0.0, step=0.0,
        brush=None, crown=False, point=False, sit=False, hold=None, lie=0.0, sweat=False, mood="smile", wear=None, turn=0.0,
        dip=0.0):
    """Teddy-bear poodle seen from the front; face=1 turns the face a little to the right. dip = head down to his food."""
    w = wear or {}
    cr.save()
    cr.translate(x, y)
    cr.rotate(lie * -math.pi / 2)
    cr.scale(s * face, s)
    bob = abs(math.sin(step)) * -10 + math.sin(t * 3) * 1.5
    lx = math.sin(step) * 12
    # tail
    ell(cr, -56, -58 + bob + math.sin(t * 9) * 5, 22, 22, NOC_C, 6)
    # feet
    for dx, sgn in ((-28, 1), (28, -1)):
        ell(cr, dx + lx * sgn, -14, 27, 16, NOC_C, 6)
    # body
    by = -82 + bob + (6 if sit else 0)
    ell(cr, 0, by + 6, 58, 64, NOC_C)
    O.noc_body(cr, w, by + 6)
    paw = None
    if point:
        rrect(cr, 30, by - 48, 100, 30, 15)
        shape(cr, NOC_C, 6)
        paw = (130, by - 33)
        ell(cr, paw[0], paw[1], 20, 20, NOC_C, 6)
    # head
    hx, hy = 58 * dip, -210 + bob - chin * 10 + 78 * dip
    cr.save()
    cr.translate(hx, hy)
    cr.rotate(-chin * 0.2)
    look = 8 + 50 * turn  # face turned a little toward where he faces, right to the side in a hug
    for sgn in (-1, 1):  # hanging pom-pom ears
        for ex_, ey_, r in ((70, -6, 22), (78, 30, 21), (72, 64, 19)):
            ell(cr, sgn * ex_, ey_, r, r, NOC_D, 6)
    for kx, ky, r in ((-26, -66, 22), (26, -66, 22), (0, -78, 24), (-13, -100, 19), (15, -101, 19)):
        ell(cr, kx, ky, r, r, NOC_D, 6)   # top knot
    ell(cr, 0, 0, 74, 70, NOC_C)
    ell(cr, look, 30, 30, 26, NOC_M, 0)   # muzzle
    ell(cr, look, 16, 10, 8, (0.17, 0.11, 0.1), 0)
    ell(cr, look - 3, 13, 3, 2.5, (1, 1, 1), 0)
    for sgn in (-1, 1):
        if sgn * turn > 0.5:       # side view: the far eye is behind the snout
            continue
        ex, ey = look + sgn * 32, -6
        if eyes == "happy":
            line(cr, [(ex - 12, ey + 4), (ex, ey - 6), (ex + 12, ey + 4)], 6)
        elif eyes == "smug":
            line(cr, [(ex - 13, ey), (ex + 13, ey)], 7)
            line(cr, [(ex - 13, ey - 9), (ex + 13, ey - 6)], 4)
        elif eyes == "shock":
            ell(cr, ex, ey, 12, 14, (0.17, 0.11, 0.1), 0)
            ell(cr, ex + 4, ey - 5, 5, 5, (1, 1, 1), 0)
        else:  # calm half-closed eyes, like the profile picture
            cr.move_to(ex - 14, ey)
            cr.curve_to(ex - 6, ey - 9, ex + 6, ey - 9, ex + 14, ey)
            cr.curve_to(ex + 6, ey + 5, ex - 6, ey + 5, ex - 14, ey)
            cr.close_path()
            shape(cr, (0.17, 0.11, 0.1), 0)
        ell(cr, look + sgn * 46, 22, 13, 8, CHEEK, 0)
    if mouth_op > 0.08:
        ell(cr, look, 40, 12, 5 + mouth_op * 12, (0.55, 0.15, 0.2), 4)
    elif mood == "sad":
        cr.move_to(look - 12, 44)
        cr.curve_to(look - 5, 36, look + 5, 36, look + 12, 44)
        cr.set_source_rgb(*OUT)
        cr.set_line_width(4)
        cr.stroke()
    else:
        cr.move_to(look - 12, 36)
        cr.curve_to(look - 5, 44, look + 5, 44, look + 12, 36)
        cr.set_source_rgb(*OUT)
        cr.set_line_width(4)
        cr.stroke()
    if hold == "toothbrush":
        # bristles in his mouth, handle out to the front-low side, held by his paw
        scrub = (brush - 1.2) * 40 if brush is not None else 0.0     # brush wobbles around 1.2 while brushing
        L = 62
        ang = -1.15
        mx, my = look + scrub, 38                                  # mouth
        bx = mx - (L + 16) * math.sin(ang)
        by_ = my + (L + 16) * math.cos(ang)
        line(cr, [(34, 112), (bx, by_ + 4)], 34)                   # foreleg up to the handle
        line(cr, [(34, 112), (bx, by_ + 4)], 24, NOC_C)
        toothbrush(cr, bx, by_, ang, hexc("#FFD25A"), length=L)
        ell(cr, bx, by_ + 4, 17, 17, NOC_C, 5)                     # paw
    elif hold and not paw:
        item(cr, hold, look + 30, 50, 0.0, s=0.7)
    if not crown:
        O.hat(cr, w, -78, 70)
    if crown:
        cr.move_to(-32, -112)
        for px, py in ((-36, -150), (-16, -130), (2, -158), (20, -130), (40, -150), (36, -112)):
            cr.line_to(px, py)
        cr.close_path()
        shape(cr, hexc("#FFD25A"), 5)
    if sweat:
        cr.move_to(70, -50)
        cr.curve_to(54, -15, 86, -15, 70, -50)
        shape(cr, (0.6, 0.85, 1.0), 4)
    cr.restore()
    if hold and paw and hold != "toothbrush":
        item(cr, hold, paw[0], paw[1], 0.0, s=0.7)
    # curved red collar + gold bell
    cy = hy + 66
    cr.move_to(-46, cy - 8)
    cr.curve_to(-20, cy + 8, 20, cy + 8, 46, cy - 8)
    cr.line_to(48, cy + 8)
    cr.curve_to(20, cy + 24, -20, cy + 24, -48, cy + 8)
    cr.close_path()
    shape(cr, hexc("#E8433F"), 5)
    O.noc_neck(cr, w, cy)
    if w.get("bowtie"):
        O.bowtie(cr, 0, cy + 10, w["bowtie"], 0.8)
    ell(cr, 0, cy + 30, 13, 13, hexc("#F5C542"), 4)
    line(cr, [(-6, cy + 32), (6, cy + 32)], 3)
    cr.restore()


# ------------------------------------------------------------------ sets
def window(cr, x, y, w, h, night=True):
    rrect(cr, x, y, w, h, 20)
    shape(cr, hexc("#2C3E73") if night else hexc("#A9DDF7"), 10, hexc("#8C5A3C"))
    if night:
        ell(cr, x + w - 80, y + 90, 40, 40, hexc("#FFF2B0"), 0)
        for sx, sy in ((0.18, 0.18), (0.36, 0.5), (0.6, 0.7), (0.24, 0.82)):
            ell(cr, x + w * sx, y + h * sy, 5, 5, (1, 1, 0.85), 0)
    else:
        ell(cr, x + w - 80, y + 80, 44, 44, hexc("#FFD25A"), 0)
        for cx, cy in ((0.3, 0.45), (0.55, 0.7)):
            ell(cr, x + w * cx, y + h * cy, 60, 26, (1, 1, 1), 0)
    line(cr, [(x + w / 2, y), (x + w / 2, y + h)], 10, hexc("#8C5A3C"))


# Living-room window behind the sofa (scene "window": "sofa"), for stories where someone looks out of it.
SOFA_WINDOW = (600, 610, 340, 380)        # x, y, w, h; ends just above the sofa back (top y=1000)
SOFA_SEAT_Y = 1150                        # feet of someone standing on the sofa seat
SOFA_X = (600, 940)                       # where someone can stand on the seat


def outside_view(cr, night, u, wave=0.0, t=0.0, wear=None):
    """Bố riding home on his motorbike, seen through the sofa window. u: 0 = off to the right, 1 = parked."""
    x, y, w, h = SOFA_WINDOW
    cr.save()
    rrect(cr, x + 5, y + 5, w - 10, h - 10, 16)
    cr.clip()
    # road and a far hedge so the bike stands on something
    cr.rectangle(x, y + h - 120, w, 120)
    cr.set_source_rgb(*hexc("#6F6A74") if night else hexc("#B7B2AA"))
    cr.fill()
    cr.rectangle(x, y + h - 150, w, 32)
    cr.set_source_rgb(*hexc("#2E5B3E") if night else hexc("#7CC36B"))
    cr.fill()
    bx = lerp(x + w + 160, x + w * 0.5, ease(u))
    by = y + h - 80
    s = 0.42
    bo(cr, bx + 10, by + 10, s, -1, t=t, eyes="happy", mood="grin",
       arm_l=0.25, arm_r=2.5 + math.sin(t * 14) * 0.3 if wave else -1.2, wear=wear)
    # the scooter in front of his legs
    for wx in (bx - 70, bx + 60):
        ell(cr, wx, by + 20, 26, 26, hexc("#333333"), 5)
        ell(cr, wx, by + 20, 10, 10, hexc("#BBBBBB"), 3)
    cr.move_to(bx - 95, by + 5)
    cr.line_to(bx + 85, by + 5)
    cr.line_to(bx + 60, by - 45)
    cr.line_to(bx - 20, by - 45)
    cr.line_to(bx - 50, by - 95)
    cr.line_to(bx - 75, by - 95)
    cr.close_path()
    shape(cr, hexc("#E8433F"), 5)
    if night:
        ell(cr, bx - 92, by - 40, 12, 9, hexc("#FFF2B0"), 3)
    cr.restore()


def lerp(a, b, u):
    return a + (b - a) * u


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def living_room(cr, door=False, night=True, window_at="left"):
    cr.set_source_rgb(*hexc("#FBE7D6"))
    cr.paint()
    # wallpaper dots
    cr.set_source_rgb(*hexc("#F6D9C2"))
    for i in range(0, W + 80, 90):
        for j in range(0, 1350, 90):
            cr.arc(i + (j // 90 % 2) * 45, j, 6, 0, 2 * math.pi)
            cr.fill()
    if window_at == "sofa":
        window(cr, *SOFA_WINDOW, night)
    else:
        window(cr, 120, 330, 330, 380, night)
    # floor
    cr.rectangle(0, 1350, W, H - 1350)
    cr.set_source_rgb(*hexc("#DDB38A"))
    cr.fill()
    for j in range(1350, H, 70):
        line(cr, [(0, j), (W, j)], 3, hexc("#C99B6F"))
    # rug
    ell(cr, 560, 1660, 420, 120, hexc("#F3A6A6"), 0)
    ell(cr, 560, 1660, 360, 92, hexc("#F7C3C3"), 0)
    # sofa
    rrect(cr, 520, 1000, 480, 200, 50)
    shape(cr, hexc("#5FB7B0"))
    rrect(cr, 500, 1130, 520, 200, 40)
    shape(cr, hexc("#6CC9C1"))
    for px in (560, 960):
        rrect(cr, px - 12, 1320, 24, 40, 6)
        shape(cr, hexc("#8C5A3C"), 5)
    # lamp + plant
    line(cr, [(1030, 900), (1030, 1340)], 10, OUT)
    cr.move_to(970, 900)
    cr.line_to(1090, 900)
    cr.line_to(1060, 800)
    cr.line_to(1000, 800)
    cr.close_path()
    shape(cr, hexc("#FFD98A"))
    if door:
        rrect(cr, 760, 640, 260, 720, 16)
        shape(cr, hexc("#B9845A"), 10)
        rrect(cr, 795, 690, 190, 280, 10)
        shape(cr, hexc("#C99466"), 5)
        rrect(cr, 795, 1010, 190, 300, 10)
        shape(cr, hexc("#C99466"), 5)
        ell(cr, 800, 1020, 14, 14, hexc("#F5C542"), 4)
        cr.select_font_face("Be Vietnam Pro", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(27)
        cr.set_source_rgb(*OUT)
        cr.move_to(822, 760)
        cr.show_text("Phòng ngủ")


def bathroom(cr):
    cr.set_source_rgb(*hexc("#D8F0F7"))
    cr.paint()
    cr.set_source_rgb(*hexc("#C2E5EF"))
    cr.set_line_width(4)
    for i in range(0, W, 90):
        cr.move_to(i, 0)
        cr.line_to(i, 1480)
    for j in range(0, 1480, 90):
        cr.move_to(0, j)
        cr.line_to(W, j)
    cr.stroke()
    # door on the left
    rrect(cr, 40, 560, 280, 940, 12)
    shape(cr, hexc("#3A3A55"), 10, hexc("#B9845A"))
    # towel rack
    line(cr, [(700, 640), (1000, 640)], 12, hexc("#AAB4BE"))
    rrect(cr, 740, 640, 110, 220, 18)
    shape(cr, hexc("#FFB3C7"), 6)
    rrect(cr, 870, 640, 100, 190, 18)
    shape(cr, hexc("#FFE08A"), 6)
    # cup with brushes
    rrect(cr, 900, 1360, 90, 120, 16)
    shape(cr, hexc("#A0D8EF"), 6)


def counter(cr):
    rrect(cr, -20, 1480, W + 40, 500, 30)
    shape(cr, hexc("#F4F1EC"), 10)
    cr.rectangle(0, 1530, W, 30)
    cr.set_source_rgb(*hexc("#E2DDD5"))
    cr.fill()
    ell(cr, 540, 1520, 200, 28, hexc("#E9F6FB"), 7)
    line(cr, [(540, 1490), (540, 1440), (600, 1440)], 16, hexc("#AAB4BE"))


DINING_TOP = 1470          # dining set: world y of the table top (people sit behind it)


def chair_back(cr, x, top, w=150):
    """Wooden chair back behind a seated person (drawn before them)."""
    for sx in (x - w / 2 + 14, x + w / 2 - 14):
        rrect(cr, sx - 12, top, 24, DINING_TOP - top + 20, 8)
        shape(cr, hexc("#A86F44"), 6)
    rrect(cr, x - w / 2, top, w, 46, 14)
    shape(cr, hexc("#C08552"), 6)
    rrect(cr, x - w / 2 + 16, top + 70, w - 32, 22, 8)
    shape(cr, hexc("#C08552"), 5)


def dining_table(cr, night=False, food="dinner"):
    """Front of the family dinner table, with dinner on it (drawn over the seated people). food="fruit": a snack plate."""
    y = DINING_TOP
    if food == "fruit":
        ell(cr, 540, y - 6, 120, 26, (1, 1, 1), 6)
        for k, a in enumerate((-0.35, 0.0, 0.35)):             # a bunch of bananas
            cr.save(); cr.translate(540 + (k - 1) * 40, y - 14); cr.rotate(a)
            cr.move_to(-52, -22); cr.curve_to(-30, 12, 30, 12, 52, -22); cr.curve_to(28, -10, -28, -10, -52, -22)
            cr.close_path(); shape(cr, hexc("#FFD84D"), 5); cr.restore()
        ell(cr, 540, y - 34, 11, 9, hexc("#8A6A2F"), 4)
        _table_front(cr, y)
        return
    # food on the table top (back half shows above the edge)
    ell(cr, 540, y - 8, 95, 30, hexc("#FFFFFF"), 6)                       # fish plate
    cr.move_to(470, y - 14); cr.curve_to(510, y - 46, 590, y - 46, 615, y - 14)
    cr.curve_to(590, y + 6, 510, y + 6, 470, y - 14); cr.close_path()
    shape(cr, hexc("#E8A65C"), 5)
    cr.move_to(615, y - 14); cr.line_to(640, y - 34); cr.line_to(640, y + 4); cr.close_path()
    shape(cr, hexc("#E8A65C"), 5)
    ell(cr, 495, y - 18, 5, 5, OUT, 0)
    ell(cr, 690, y - 4, 34, 14, hexc("#FFFFFF"), 5)                        # nước mắm bowl
    ell(cr, 690, y - 8, 24, 8, hexc("#C8862F"), 0)
    rrect(cr, 300, y - 70, 110, 66, 24)                                    # rice pot
    shape(cr, hexc("#E9E4DA"), 6)
    ell(cr, 355, y - 72, 52, 14, hexc("#D9D2C6"), 5)
    ell(cr, 355, y - 84, 14, 8, hexc("#5A5A6A"), 4)
    ell(cr, 800, y - 6, 44, 16, hexc("#8FCFB8"), 5)                        # vegetable dish
    for k in range(5):
        ell(cr, 780 + k * 10, y - 12 + (k % 2) * 4, 9, 6, hexc("#62AD5F"), 0)
    _table_front(cr, y)


def _table_front(cr, y):
    """Table edge + tablecloth."""
    rrect(cr, 80, y, 920, 34, 14)
    shape(cr, hexc("#C99466"), 7)
    rrect(cr, 100, y + 30, 880, 230, 18)
    shape(cr, hexc("#F6E7C8"), 7)
    for k in range(9):
        cr.rectangle(118 + k * 96, y + 34, 48, 222)
    cr.set_source_rgba(*hexc("#F1D9A8"), 0.8)
    cr.fill()
    for px in (150, 930):
        rrect(cr, px - 14, y + 250, 28, 120, 8)
        shape(cr, hexc("#B9845A"), 6)


def kitchen(cr, night=False, table=True):
    cr.set_source_rgb(*hexc("#FFF4D6"))
    cr.paint()
    cr.set_source_rgb(*hexc("#FBE6B5"))
    for j in range(560, 980, 70):
        for i in range(0, W, 70):
            cr.rectangle(i + 4, j + 4, 62, 62)
    cr.fill()
    # cabinets
    for i in range(3):
        rrect(cr, 520 + i * 180, 300, 165, 230, 14)
        shape(cr, hexc("#8FCFB8"), 7)
        ell(cr, 520 + i * 180 + 140, 420, 8, 8, hexc("#F5C542"), 3)
    window(cr, 110, 330, 320, 330, night)
    # fridge
    rrect(cr, 830, 640, 220, 720, 24)
    shape(cr, hexc("#E9F1F7"), 8)
    line(cr, [(830, 900), (1050, 900)], 6)
    line(cr, [(1020, 700), (1020, 860)], 8, hexc("#AAB4BE"))
    line(cr, [(1020, 940), (1020, 1080)], 8, hexc("#AAB4BE"))
    # counter
    rrect(cr, -20, 980, 860, 370, 10)
    shape(cr, hexc("#F2D3A2"), 8)
    rrect(cr, -20, 960, 860, 40, 10)
    shape(cr, hexc("#E8C38A"), 8)
    ell(cr, 330, 940, 70, 28, hexc("#3A3A45"), 6)  # pot
    rrect(cr, 260, 860, 140, 80, 20)
    shape(cr, hexc("#5A5A6A"), 6)
    cr.rectangle(0, 1350, W, H - 1350)
    cr.set_source_rgb(*hexc("#E8D6BE"))
    cr.fill()
    for j in range(1350, H, 110):
        for i in range(0, W, 110):
            if (i // 110 + j // 110) % 2 == 0:
                cr.rectangle(i, j, 110, 110)
    cr.set_source_rgb(*hexc("#DCC6A8"))
    cr.fill()
    if not table:
        return
    # small dining table
    rrect(cr, 300, 1380, 480, 40, 14)
    shape(cr, hexc("#C99466"), 7)
    for px in (340, 720):
        rrect(cr, px, 1420, 24, 170, 8)
        shape(cr, hexc("#B9845A"), 6)


def bedroom(cr, night=True):
    cr.set_source_rgb(*(hexc("#C9C3E8") if night else hexc("#E4E0F7")))
    cr.paint()
    cr.set_source_rgb(*(hexc("#BDB6E0") if night else hexc("#D9D3F2")))
    for i in range(0, W + 60, 120):
        for j in range(0, 1350, 120):
            cr.move_to(i + (j // 120 % 2) * 60, j - 12)
            for k in range(5):
                a = -math.pi / 2 + k * 4 * math.pi / 5
                cr.line_to(i + (j // 120 % 2) * 60 + math.cos(a) * 12, j + math.sin(a) * 12)
            cr.close_path()
            cr.fill()
    window(cr, 640, 300, 320, 360, night)
    cr.rectangle(0, 1350, W, H - 1350)
    cr.set_source_rgb(*hexc("#B9A3D6"))
    cr.fill()
    # bed (BED_X = left edge of the headboard)
    bx = BED_X
    rrect(cr, bx, 900, 120, 520, 20)
    shape(cr, hexc("#C99466"), 7)
    rrect(cr, bx + 20, 1130, 600, 240, 30)
    shape(cr, hexc("#FFFFFF"), 7)
    rrect(cr, bx + 200, 1120, 440, 260, 30)
    shape(cr, hexc("#8EC5FF"), 7)
    rrect(cr, bx + 50, 1060, 160, 90, 40)
    shape(cr, hexc("#FFF6D6"), 6)
    # night lamp
    rrect(cr, 860, 1180, 140, 170, 12)
    shape(cr, hexc("#C99466"), 6)
    ell(cr, 930, 1120, 56, 48, hexc("#FFE08A") if night else hexc("#FFF2C4"), 6)
    if night:
        cr.arc(930, 1120, 160, 0, 2 * math.pi)
        cr.set_source_rgba(1, 0.92, 0.6, 0.18)
        cr.fill()


def blanket(cr, x0, x1, top, a=1.0):
    """Blanket over someone in bed (drawn over the sleeper, so only the head shows)."""
    cr.push_group()
    rrect(cr, x0, top, x1 - x0, 1380 - top, 34)
    shape(cr, hexc("#8EC5FF"), 7)
    for i, k in enumerate(range(int(x0) + 70, int(x1) - 40, 110)):   # little stars on it
        ell(cr, k, top + 70 + (i % 2) * 70, 11, 11, hexc("#FFF6D6"), 0)
    line(cr, [(x0 + 18, top + 34), (x1 - 18, top + 34)], 5, hexc("#6FAEF0"))   # folded edge
    cr.pop_group_to_source()
    cr.paint_with_alpha(a)


def garden(cr, night=False):
    """Front garden: sky, house wall with the door on the right, fence, tree, flowers, grass."""
    cr.set_source_rgb(*(hexc("#2C3E73") if night else hexc("#BFE6FA")))
    cr.paint()
    if night:
        ell(cr, 200, 300, 55, 55, hexc("#FFF2B0"), 0)
        for sx, sy in ((420, 200), (640, 380), (300, 520), (560, 160), (120, 640)):
            ell(cr, sx, sy, 6, 6, (1, 1, 0.85), 0)
    else:
        ell(cr, 190, 290, 70, 70, hexc("#FFD25A"), 0)
        for cx, cy, r in ((450, 260, 1.0), (640, 470, 0.8)):
            ell(cr, cx, cy, 90 * r, 36 * r, (1, 1, 1), 0)
            ell(cr, cx + 50 * r, cy - 20 * r, 60 * r, 34 * r, (1, 1, 1), 0)
    # house wall + door (right side)
    rrect(cr, 760, 380, 400, 1000, 10)
    shape(cr, hexc("#FBE7D6"), 8)
    cr.move_to(720, 400)
    cr.line_to(960, 230)
    cr.line_to(1200, 400)
    cr.close_path()
    shape(cr, hexc("#E0795A"), 8)
    rrect(cr, 830, 860, 200, 500, 14)
    shape(cr, hexc("#B9845A"), 8)
    ell(cr, 860, 1110, 12, 12, hexc("#F5C542"), 4)
    window(cr, 850, 520, 180, 200, night)
    # tree (left)
    rrect(cr, 150, 760, 70, 600, 20)
    shape(cr, hexc("#9A6B47"), 7)
    for cx, cy, r in ((185, 640, 170), (90, 760, 110), (290, 760, 120)):
        ell(cr, cx, cy, r, r * 0.9, hexc("#7CC36A") if not night else hexc("#4F8A4A"), 7)
    for ax, ay in ((130, 600), (240, 690), (90, 790), (300, 800)):
        ell(cr, ax, ay, 14, 14, hexc("#F2685E"), 4)
    # fence
    for i in range(0, 760, 70):
        cr.move_to(i + 10, 1350)
        cr.line_to(i + 10, 1130)
        cr.line_to(i + 32, 1100)
        cr.line_to(i + 54, 1130)
        cr.line_to(i + 54, 1350)
        cr.close_path()
        shape(cr, hexc("#FFF8EC"), 6)
    for fy in (1170, 1290):
        rrect(cr, 0, fy, 770, 24, 6)
        shape(cr, hexc("#FFF8EC"), 6)
    # grass + path to the door
    cr.rectangle(0, 1350, W, H - 1350)
    cr.set_source_rgb(*(hexc("#8FD27A") if not night else hexc("#4E7F4A")))
    cr.fill()
    cr.move_to(840, 1350)
    cr.line_to(1020, 1350)
    cr.line_to(1120, H)
    cr.line_to(760, H)
    cr.close_path()
    shape(cr, hexc("#E8D6BE"), 0)
    for gx, gy in ((80, 1420), (300, 1480), (520, 1400), (180, 1620), (640, 1560), (420, 1700), (90, 1820)):
        line(cr, [(gx, gy), (gx + 8, gy - 22), (gx + 16, gy)], 4, hexc("#5FA84E"))
    # flower bed along the fence
    for i, fx in enumerate(range(40, 740, 85)):
        col = ("#F06BA8", "#FFD25A", "#FF8A5B", "#B78CF2")[i % 4]
        line(cr, [(fx, 1370), (fx, 1320)], 5, hexc("#5FA84E"))
        for k in range(5):
            a = k * 2 * math.pi / 5
            ell(cr, fx + math.cos(a) * 13, 1312 + math.sin(a) * 13, 10, 10, hexc(col), 3)
        ell(cr, fx, 1312, 8, 8, hexc("#FFF2B0"), 3)


def que(cr, night=False):
    """Ông Bà Nội's home in the countryside: tiled house on the left, rice field, coconut tree, brick yard."""
    cr.set_source_rgb(*(hexc("#2C3E73") if night else hexc("#C7EAF9")))
    cr.paint()
    if night:
        ell(cr, 860, 560, 50, 50, hexc("#FFF2B0"), 0)
        for sx, sy in ((620, 420), (760, 700), (540, 600), (980, 780)):
            ell(cr, sx, sy, 6, 6, (1, 1, 0.85), 0)
    else:
        ell(cr, 700, 560, 60, 60, hexc("#FFD25A"), 0)
        ell(cr, 560, 760, 80, 28, (1, 1, 1), 0); ell(cr, 610, 742, 50, 28, (1, 1, 1), 0)
    dim = (lambda c: tuple(v * 0.6 for v in hexc(c))) if night else hexc
    # far trees, rice field
    for k in range(9):
        ell(cr, 420 + k * 85, 1130, 62, 44, dim("#6FB36A"), 0)
    cr.rectangle(0, 1130, W, 230); cr.set_source_rgb(*dim("#B9D96A")); cr.fill()
    for j in range(3):
        for k in range(18):
            gx, gy = 370 + k * 44 + (j % 2) * 20, 1180 + j * 56
            line(cr, [(gx - 8, gy - 18), (gx, gy), (gx + 8, gy - 18)], 4, dim("#86B548"))
    # coconut tree (right)
    cr.move_to(968, 1360); cr.curve_to(950, 1150, 975, 980, 1000, 840); cr.line_to(1030, 846)
    cr.curve_to(1005, 990, 990, 1160, 1012, 1360); cr.close_path(); shape(cr, dim("#A9764A"), 6)
    for a in (-2.9, -2.4, -1.7, -1.1, -0.5, 0.1):
        ex, ey = 1014 + math.cos(a) * 170, 836 + math.sin(a) * 120 + 46
        cr.move_to(1014, 840); cr.curve_to(1014 + math.cos(a) * 80, 800 + math.sin(a) * 90, ex, ey - 60, ex, ey)
        cr.curve_to(ex - 20 * math.cos(a), ey - 30, 1014 + math.cos(a) * 60, 850 + math.sin(a) * 50, 1014, 840)
        cr.close_path(); shape(cr, dim("#5FA84E"), 5)
    for dx in (-14, 12):
        ell(cr, 1014 + dx, 860, 17, 18, dim("#8FB84A"), 4)
    # house (left): wall, wooden door, window, red tile roof
    cr.rectangle(-60, 860, 440, 500); shape(cr, dim("#F7E3B5"), 8)
    rrect(cr, 60, 990, 170, 370, 8); shape(cr, dim("#9C6238"), 7)
    line(cr, [(145, 990), (145, 1360)], 6)
    rrect(cr, 262, 1010, 90, 120, 6); shape(cr, hexc("#FFE08A") if night else dim("#A9DDF7"), 7, hexc("#8C5A3C"))
    cr.move_to(-80, 870); cr.line_to(430, 870); cr.line_to(330, 690); cr.line_to(-80, 690); cr.close_path()
    shape(cr, dim("#D9694A"), 8)
    for j in range(3):
        for k in range(10):
            cx_ = -40 + k * 48 + (j % 2) * 24
            if cx_ < 330 + j * 28:
                cr.new_sub_path(); cr.arc(cx_, 730 + j * 48, 20, 0, math.pi)
        cr.set_source_rgb(*dim("#B24F35")); cr.set_line_width(5); cr.stroke()
    # brick yard + water jar
    cr.rectangle(0, 1350, W, H - 1350); cr.set_source_rgb(*dim("#E2A277")); cr.fill()
    cr.set_source_rgb(*dim("#CC8A60")); cr.set_line_width(4)
    for j, yy in enumerate(range(1350, H + 60, 60)):
        cr.move_to(0, yy); cr.line_to(W, yy)
        for xx in range((j % 2) * 70, W, 140):
            cr.move_to(xx, yy); cr.line_to(xx, yy + 60)
    cr.stroke()
    ell(cr, 330, 1330, 62, 66, dim("#8C5A3C"), 7)
    ell(cr, 330, 1272, 44, 13, dim("#7FC8E8"), 6)


# ------------------------------------------------------------------ inside the mouth (tooth close-up)
GERM_POS = [(330, 820), (760, 800), (560, 760), (250, 1010), (830, 1020), (430, 690), (680, 690),
            (210, 1180), (870, 1190), (540, 640)]


def mouth_bg(cr):
    cr.set_source_rgb(*hexc("#6E1F33"))
    cr.paint()
    # upper gum + small teeth
    cr.rectangle(0, 0, W, 330)
    cr.set_source_rgb(*hexc("#E87C93"))
    cr.fill()
    for i in range(5):
        rrect(cr, -40 + i * 240, 180, 200, 230, 60)
        shape(cr, hexc("#FFFBF2"), 7)
    # tongue
    ell(cr, 540, 1980, 700, 330, hexc("#E4677F"), 8)
    line(cr, [(540, 1700), (540, 1900)], 6, hexc("#C9506A"))
    # lower gum
    cr.rectangle(0, 1330, W, 260)
    cr.set_source_rgb(*hexc("#F28CA0"))
    cr.fill()
    for i in range(0, W, 90):
        ell(cr, i + 45, 1335, 50, 22, hexc("#F7A9B9"), 0)
    # neighbour teeth
    for x in (-60, 1140):
        rrect(cr, x - 130, 820, 260, 560, 70)
        shape(cr, hexc("#FFFBF2"), 8)


def germ(cr, x, y, s, t, i, a=1.0):
    cr.push_group()
    cr.save()
    cr.translate(x, y + math.sin(t * 6 + i) * 8)
    cr.rotate(math.sin(t * 4 + i * 1.7) * 0.15)
    cr.scale(s, s)
    for sg in (-1, 1):  # horns
        cr.move_to(sg * 14, -30)
        cr.line_to(sg * 30, -62)
        cr.line_to(sg * 34, -26)
        cr.close_path()
        shape(cr, hexc("#5A9E3A"), 5)
    cr.move_to(0, -42)
    for k in range(12):  # wobbly blob
        a_ = k / 12 * 2 * math.pi
        r = 42 + math.sin(a_ * 3 + t * 5 + i) * 5
        cr.line_to(math.sin(a_) * r, -math.cos(a_) * r)
    cr.close_path()
    shape(cr, hexc("#8BD35C"), 6)
    for k, (dx, dy) in enumerate(((-18, 14), (16, -16), (4, 22))):
        ell(cr, dx, dy, 5, 5, hexc("#6BB045"), 0)
    for sg in (-1, 1):
        ell(cr, sg * 14, -6, 10, 11, (1, 1, 1), 4)
        ell(cr, sg * 12, -4, 5, 6, OUT, 0)
        line(cr, [(sg * 26, -24), (sg * 6, -16)], 5)
    cr.move_to(-18, 14)
    cr.curve_to(-8, 28, 8, 28, 18, 14)
    cr.close_path()
    shape(cr, (0.45, 0.12, 0.18), 4)
    for dx in (-8, 6):
        cr.move_to(dx, 15); cr.line_to(dx + 4, 22); cr.line_to(dx + 8, 15); cr.close_path()
        shape(cr, (1, 1, 1), 0)
    cr.restore()
    cr.pop_group_to_source()
    cr.paint_with_alpha(a)


def big_tooth(cr, t, mood="happy", cavity=0.0, food=False, shine=False):
    cx = 540
    # roots into the gum
    for sg in (-1, 1):
        cr.move_to(cx + sg * 60, 1200)
        cr.curve_to(cx + sg * 80, 1400, cx + sg * 170, 1420, cx + sg * 200, 1250)
        shape(cr, hexc("#FFF6E6"), 8)
    # crown
    cr.move_to(cx - 260, 700)
    cr.curve_to(cx - 260, 560, cx - 150, 560, cx - 90, 610)
    cr.curve_to(cx - 40, 650, cx + 40, 650, cx + 90, 610)
    cr.curve_to(cx + 150, 560, cx + 260, 560, cx + 260, 700)
    cr.curve_to(cx + 270, 900, cx + 250, 1120, cx + 200, 1250)
    cr.curve_to(cx + 120, 1300, cx - 120, 1300, cx - 200, 1250)
    cr.curve_to(cx - 250, 1120, cx - 270, 900, cx - 260, 700)
    cr.close_path()
    col = hexc("#FFFDF6") if mood == "happy" else hexc("#FFF3D6") if mood == "worried" else hexc("#F7E6BE")
    shape(cr, col, 9)
    ell(cr, cx - 150, 720, 40, 70, (1, 1, 1), 0)  # gloss
    if food:
        for k, (dx, dy, r) in enumerate(((-120, 640, 22), (60, 620, 18), (150, 660, 24), (-30, 700, 14), (200, 760, 16))):
            ell(cr, cx + dx, dy, r, r * 0.8, hexc("#E2A85A") if k % 2 else hexc("#C98A4B"), 4)
    if cavity > 0.01:
        r = 26 + 64 * cavity
        cr.move_to(cx + 120 + r, 730)
        for k in range(1, 13):
            a_ = k / 12 * 2 * math.pi
            rr = r * (0.8 + 0.25 * math.sin(a_ * 4))
            cr.line_to(cx + 120 + math.cos(a_) * rr, 730 + math.sin(a_) * rr * 0.8)
        cr.close_path()
        shape(cr, hexc("#3B2418"), 5)
    # face
    fy = 930
    if mood == "happy":
        for sg in (-1, 1):
            line(cr, [(cx + sg * 95 - 28, fy + 8), (cx + sg * 95, fy - 18), (cx + sg * 95 + 28, fy + 8)], 9)
        cr.move_to(cx - 70, fy + 70)
        cr.curve_to(cx - 40, fy + 150, cx + 40, fy + 150, cx + 70, fy + 70)
        cr.close_path()
        shape(cr, (0.55, 0.15, 0.2), 7)
        ell(cr, cx - 160, fy + 60, 34, 20, CHEEK, 0)
        ell(cr, cx + 160, fy + 60, 34, 20, CHEEK, 0)
    elif mood == "worried":
        for sg in (-1, 1):
            eye(cr, cx + sg * 95, fy, 26, "big")
            line(cr, [(cx + sg * 130, fy - 60), (cx + sg * 70, fy - 46)], 8)
        line(cr, [(cx - 50, fy + 100), (cx - 20, fy + 88), (cx + 20, fy + 100), (cx + 50, fy + 88)], 8)
        cr.move_to(cx + 230, fy - 110)
        cr.curve_to(cx + 205, fy - 60, cx + 255, fy - 60, cx + 230, fy - 110)
        shape(cr, (0.6, 0.85, 1.0), 5)
    else:  # hurt
        for sg in (-1, 1):
            c_ = cx + sg * 95
            line(cr, [(c_ + sg * 30, fy - 20), (c_ - sg * 30, fy), (c_ + sg * 30, fy + 20)], 9)
        cr.move_to(cx - 60, fy + 110)
        for k in range(1, 7):
            cr.line_to(cx - 60 + k * 20, fy + 110 + (-14 if k % 2 else 0))
        cr.set_source_rgb(*OUT)
        cr.set_line_width(8)
        cr.stroke()
        for k in range(3):  # tears
            u = ((t * 1.2 + k / 3) % 1)
            for sg in (-1, 1):
                cr.move_to(cx + sg * 110, fy + 30 + u * 160)
                cr.curve_to(cx + sg * 96, fy + 56 + u * 160, cx + sg * 124, fy + 56 + u * 160, cx + sg * 110, fy + 30 + u * 160)
                shape(cr, (0.55, 0.8, 1.0), 4)
        for k in range(4):  # pain lines
            a_ = -0.9 + k * 0.6
            r0 = 330 + math.sin(t * 12 + k) * 12
            line(cr, [(cx + 120 + math.cos(a_ - 1.2) * r0 * 0.5, 730 + math.sin(a_ - 1.2) * r0 * 0.5),
                      (cx + 120 + math.cos(a_ - 1.2) * (r0 * 0.5 + 70), 730 + math.sin(a_ - 1.2) * (r0 * 0.5 + 70))],
                 9, hexc("#E8433F"))
    if shine:
        for k, (dx, dy, r) in enumerate(((-190, 640, 40), (210, 620, 30), (0, 560, 26))):
            s_ = 0.6 + 0.4 * max(0, math.sin(t * 6 + k))
            cr.move_to(cx + dx, dy - r * s_)
            for q in range(4):
                a_ = q * math.pi / 2
                cr.line_to(cx + dx + math.sin(a_ + math.pi / 4) * r * s_ * 0.2, dy - math.cos(a_ + math.pi / 4) * r * s_ * 0.2)
                cr.line_to(cx + dx + math.sin(a_ + math.pi / 2) * r * s_, dy - math.cos(a_ + math.pi / 2) * r * s_)
            cr.close_path()
            shape(cr, hexc("#FFE680"), 4, hexc("#E0A020"))
