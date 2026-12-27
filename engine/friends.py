"""People outside the family, so stories about friends and school are acted, not told (Liam, 27 Dec 2026).

Children are drawn with Mía's body rig (chars.mia, `look=`), so every pose, prop and hug works for them too:
  be_bo  Bơ, the girl next door: short bob, avocado clip, yellow T-shirt with an avocado
  su     Su, a classmate: two long plaits, lilac dress
  tin    Tin, a classmate: short spiky hair, blue T-shirt with a star, shorts
Adult: co = cô giáo (Mía's teacher), ponytail, light blue blouse, sunflower apron.
Set: lop = Mía's classroom (Lớp Mầm, the class for 3-year-olds).
"""
import math

import cairo

from . import chars as C          # circular on purpose: only used inside functions

KIDS = ("be_bo", "su", "tin")
NAMES = {"Bơ": "be_bo", "Su": "su", "Tin": "tin"}      # how the lines call them (the audit looks for these)
DARK = "#2E2523"
BROWN = "#5A3A28"
LOOKS = {
    "be_bo": dict(top="#FFD766", bottom="#7FB765", shoes="#FF8A5B", hair=BROWN, style="bob"),
    "su": dict(top="#C3A2EC", bottom="#C3A2EC", shoes="#8F6BD9", hair=DARK, style="plaits"),
    "tin": dict(top="#6FB4F2", bottom="#46598C", shoes="#E8544F", hair=DARK, style="short"),
}


def avocado(cr, x, y, s=1.0):
    cr.save()
    cr.translate(x, y); cr.scale(s, s)
    for k, col, lw in ((1.0, "#5E9A45", 4), (0.76, "#E9F2A8", 0)):
        cr.move_to(0, -26 * k)
        cr.curve_to(14 * k, -26 * k, 22 * k, 2, 22 * k, 10 * k)
        cr.curve_to(22 * k, 30 * k, -22 * k, 30 * k, -22 * k, 10 * k)
        cr.curve_to(-22 * k, 2, -14 * k, -26 * k, 0, -26 * k)
        cr.close_path(); C.shape(cr, C.hexc(col), lw)
    C.ell(cr, 0, 9, 9, 9, C.hexc("#9A5A2C"), 3)
    cr.restore()


def kid_body(cr, look, cy, bob, lx):
    """Legs, shoes and clothes. cy = the middle of the tummy (same place as Mía's)."""
    top, bottom = C.hexc(look["top"]), C.hexc(look["bottom"])
    dress = look["style"] == "plaits"
    for sg in (-1, 1):
        x = sg * 30 - sg * lx
        C.rrect(cr, x - 17, -58, 34, 46, 8); C.shape(cr, C.SKIN, 6)
        C.ell(cr, x, -13 + bob * 0.3, 28, 16, C.hexc(look["shoes"]), 6)
    if not dress:                                             # shorts
        cr.move_to(-64, cy + 20); cr.line_to(64, cy + 20); cr.line_to(62, -36 + bob * 0.4); cr.line_to(6, -36 + bob * 0.4)
        cr.line_to(0, -48 + bob * 0.4); cr.line_to(-6, -36 + bob * 0.4); cr.line_to(-62, -36 + bob * 0.4); cr.close_path()
        C.shape(cr, bottom, 7)
    hem, flare = (-32 + bob * 0.4, 92) if dress else (cy + 40, 68)
    cr.move_to(-42, cy - 84); cr.line_to(42, cy - 84)
    cr.curve_to(76, cy - 74, 70, cy - 20, 68, cy - 6)
    cr.curve_to(70, cy + 10, flare, hem - 16, flare, hem)
    cr.curve_to(40, hem + 12, -40, hem + 12, -flare, hem)
    cr.curve_to(-flare, hem - 16, -70, cy + 10, -68, cy - 6)
    cr.curve_to(-70, cy - 20, -76, cy - 74, -42, cy - 84)
    cr.close_path(); C.shape(cr, top, 7)
    if dress:
        for dx, dy in ((-50, 26), (-16, 14), (18, 32), (48, 18), (-32, 42), (0, -30), (36, -14), (-38, -16)):
            C.ell(cr, dx, cy + dy, 5, 5, (1, 1, 1), 0)
        for sg in (-1, 1):                                    # white collar
            C.ell(cr, sg * 20, cy - 74, 22, 12, (1, 1, 1), 4)
    elif look["style"] == "bob":
        avocado(cr, 0, cy - 14, 1.0)
    else:
        C.star5(cr, 0, cy - 14, 25, "#FFE066")


def kid_hair_back(cr, look, hy, turn):
    hair = C.hexc(look["hair"])
    if look["style"] == "bob":
        cr.move_to(-104, hy - 10)
        cr.curve_to(-122, hy + 40, -112, hy + 74, -92, hy + 82)
        cr.line_to(92, hy + 82)
        cr.curve_to(112, hy + 74, 122, hy + 40, 104, hy - 10)
        cr.close_path(); C.shape(cr, hair, 6)
    if look["style"] == "plaits":
        for sg in (-1, 1):
            for k in range(4):
                C.ell(cr, sg * (100 + 5 * math.sin(k * 1.3)), hy + 32 + k * 27, 18 - k, 17, hair, 5)
            C.ell(cr, sg * 101, hy + 137, 9, 13, hair, 4)
            C.ell(cr, sg * 101, hy + 122, 13, 7, C.hexc("#FFD25A"), 4)
    if look["style"] != "bob":
        for sg in (-1, 1):
            if sg * turn < 0.5:
                C.ell(cr, sg * 95, hy + 16, 16, 19, C.SKIN, 6)


def kid_hair_front(cr, look, hy):
    hair = C.hexc(look["hair"])
    if look["style"] == "short":                              # spiky boy's hair
        cr.arc(0, hy, 99, math.pi * 1.04, math.pi * 1.96)
        for x, y in ((74, -44), (58, -62), (36, -40), (16, -64), (-8, -42), (-30, -64), (-52, -42), (-74, -56)):
            cr.line_to(x, hy + y)
        cr.close_path(); C.shape(cr, hair, 6)
        for x, r in ((-34, -0.35), (0, 0.0), (34, 0.35)):
            cr.move_to(x - 20, hy - 88 + abs(x) * 0.18); cr.line_to(x + r * 40, hy - 122 + abs(x) * 0.25)
            cr.line_to(x + 20, hy - 88 + abs(x) * 0.18); C.shape(cr, hair, 6)
        cr.rectangle(-52, hy - 90, 104, 16); cr.set_source_rgb(*hair); cr.fill()
        return
    cr.arc(0, hy, 100, math.pi * 1.0, math.pi * 2.0)
    if look["style"] == "bob":                                # straight fringe
        cr.curve_to(92, hy - 30, 84, hy - 42, 76, hy - 40)
        cr.curve_to(30, hy - 30, -30, hy - 30, -76, hy - 40)
        cr.curve_to(-84, hy - 42, -92, hy - 30, -100, hy)
    else:                                                     # middle parting
        cr.curve_to(86, hy - 34, 40, hy - 52, 0, hy - 82)
        cr.curve_to(-40, hy - 52, -86, hy - 34, -100, hy)
    cr.close_path(); C.shape(cr, hair, 6)
    if look["style"] == "bob":
        avocado(cr, 66, hy - 62, 0.85)


# ------------------------------------------------------------------ the teacher
CO_TOP = "#9CCBEF"
CO_HAIR = "#4A2F25"


def co(cr, x, y, s=1.0, face=1, t=0.0, mouth_op=0.0, eyes="open", mood="smile",
       arm_l=0.2, arm_r=-0.2, brush=None, hips=False, step=0.0, hold=None, sweat=False, item_s=1.0, lie=0.0,
       cover=False, call=False, eat=None, wear=None, hug=False, crouch=0.0, turn=0.0):
    """Cô giáo: young, long ponytail over one shoulder, light blue blouse, yellow apron with a sunflower."""
    top_col = C.hexc(CO_TOP)
    hair = C.hexc(CO_HAIR)

    def body(part, bob, lx):
        if part == "legs":
            for dx, sgn in ((-28, 1), (28, -1)):
                C.rrect(cr, dx - 20 + lx * sgn, -165, 40, 165, 14); C.shape(cr, C.hexc("#4B4A63"))
                C.ell(cr, dx + lx * sgn + 6, -8, 30, 13, C.hexc("#F4F0E6"))
            return
        top = -375 + bob
        C.rrect(cr, -86, top, 172, 228, 46); C.shape(cr, top_col, 7)
        for sg in (-1, 1):
            C.line(cr, [(sg * 44, top + 6), (sg * 40, top + 74)], 13, C.OUT)
            C.line(cr, [(sg * 44, top + 6), (sg * 40, top + 74)], 6, C.hexc("#FFE08A"))
        C.rrect(cr, -60, top + 68, 120, 178, 22); C.shape(cr, C.hexc("#FFE08A"), 6)
        for k in range(10):
            a = k * math.pi / 5
            C.ell(cr, math.cos(a) * 24, top + 122 + math.sin(a) * 24, 10, 10, C.hexc("#F9A825"), 3)
        C.ell(cr, 0, top + 122, 18, 18, C.hexc("#8C5A3C"), 4)
        C.rrect(cr, -36, top + 176, 72, 46, 12); C.shape(cr, C.hexc("#FFD15C"), 4)

    def head(bob):
        hy = -470 + bob
        cr.move_to(70, hy - 40); cr.curve_to(150, hy - 10, 128, hy + 120, 100, hy + 196)
        cr.curve_to(76, hy + 160, 78, hy + 60, 60, hy + 20); cr.close_path(); C.shape(cr, hair, 6)      # ponytail
        C.ell(cr, 100, hy + 6, 14, 12, C.hexc("#FF7FB0"), 5)
        for sg in (-1, 1):
            if sg * turn < 0.5:
                C.ell(cr, sg * 98, hy + 16, 14, 18, C.SKIN, 5)
        C.ell(cr, 0, hy, 100, 97, C.SKIN)
        cr.arc(0, hy - 4, 103, math.pi * 1.0, math.pi * 2.0)
        cr.curve_to(94, hy - 48, 40, hy - 50, -30, hy - 74)
        cr.curve_to(-52, hy - 44, -92, hy - 34, -103, hy - 4)
        cr.close_path(); C.shape(cr, hair, 6)
        C.turn_face(cr, turn, hy, 100, 97, hair, child=False)
        ex = 37
        for sg in (-1, 1):
            C.eye(cr, sg * ex, hy + 8, 14, eyes)
            if abs(turn) < 0.5:      # from the side the lashes read as a frown
                C.line(cr, [(sg * ex + sg * 12, hy - 6), (sg * ex + sg * 20, hy - 14)], 4)
            cr.move_to(sg * (ex + 18), hy - 24)               # soft round brows
            cr.curve_to(sg * (ex + 8), hy - 35, sg * (ex - 8), hy - 35, sg * (ex - 18), hy - 26)
            cr.set_source_rgb(*hair); cr.set_line_width(5); cr.stroke()
            C.ell(cr, sg * 60, hy + 42, 16, 10, C.CHEEK, 0)
        cr.translate(-turn * 18, 0)       # side view: the whole smile stays in the picture
        C.mouth(cr, 0, hy + 55, 38, mouth_op, mood)
        cr.restore()       # end of turn_face
        if sweat:
            cr.move_to(-104, hy - 56); cr.curve_to(-124, hy - 16, -84, hy - 16, -104, hy - 56)
            C.shape(cr, (0.6, 0.85, 1.0), 4)

    C._grand(cr, x, y, s, face, lie, step, t, body, head, 78, -352, 140, top_col, arm_l, arm_r, hips, hold, brush,
             item_s, cover=cover, call=call, mouth_dy=55, eat=eat, hug=hug, crouch=crouch)


# ------------------------------------------------------------------ the classroom
def lop(cr, night=False):
    """Lớp Mầm: window, blackboard, door, a low shelf with toys, foam floor tiles. Everything a viewer needs to
    read "classroom" sits between the subtitle box (above y ~790) and the grown-ups' shoulders."""
    W, H, h = C.W, C.H, C.hexc
    cr.set_source_rgb(*h("#FFF3D6")); cr.paint()
    cr.rectangle(0, 1130, W, 220); cr.set_source_rgb(*h("#BFE5D3")); cr.fill()      # painted lower wall
    C.line(cr, [(0, 1130), (W, 1130)], 6, h("#8FCDB2"))
    # paper flags
    cr.move_to(-20, 470); cr.curve_to(300, 570, 780, 570, 1100, 470)
    cr.set_source_rgb(*C.OUT); cr.set_line_width(5); cr.stroke()
    for i in range(12):
        u = (i + 0.5) / 12
        fx, fy = -20 + 1120 * u, 470 + 300 * u * (1 - u)
        cr.move_to(fx - 32, fy - 4); cr.line_to(fx + 32, fy - 4); cr.line_to(fx, fy + 54); cr.close_path()
        C.shape(cr, h(("#FF8FB8", "#FFD25A", "#7FC8FF", "#8DD27E")[i % 4]), 5)
    C.window(cr, 84, 810, 220, 260, night)
    # blackboard
    C.rrect(cr, 350, 800, 400, 270, 12); C.shape(cr, h("#B9845A"), 7)
    C.rrect(cr, 368, 818, 364, 234, 6); C.shape(cr, h("#3F7D62"), 4)
    cr.select_font_face("Be Vietnam Pro", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(54); cr.set_source_rgb(1, 1, 0.94)
    e = cr.text_extents("Lớp Mầm"); cr.move_to(550 - e.width / 2 - e.x_bearing, 890); cr.show_text("Lớp Mầm"); cr.new_path()
    chalk = h("#FFF2B0")
    cr.arc(430, 980, 28, 0, 2 * math.pi); cr.set_source_rgb(*chalk); cr.set_line_width(6); cr.stroke()
    for k in range(8):
        a = k * math.pi / 4
        C.line(cr, [(430 + math.cos(a) * 37, 980 + math.sin(a) * 37), (430 + math.cos(a) * 50, 980 + math.sin(a) * 50)], 5, chalk)
    C.line(cr, [(520, 1024), (520, 970), (560, 936), (600, 970), (600, 1024), (520, 1024)], 6, h("#FFB3D1"))
    C.line(cr, [(550, 1024), (550, 992), (572, 992), (572, 1024)], 5, h("#FFB3D1"))
    C.line(cr, [(664, 1026), (664, 976)], 6, h("#BFE8B0"))
    for k in range(5):
        a = k * 2 * math.pi / 5 - 1.57
        C.ell(cr, 664 + math.cos(a) * 17, 958 + math.sin(a) * 17, 11, 11, h("#FFD9E8"), 0)
    # door
    C.rrect(cr, 808, 830, 220, 530, 14); C.shape(cr, h("#6FB4F2"), 8)
    C.rrect(cr, 846, 872, 144, 150, 10); C.shape(cr, h("#DDF1FF"), 6)
    C.ell(cr, 834, 1130, 13, 13, h("#F5C542"), 4)
    # low shelf with baskets and toys
    C.rrect(cr, 60, 1168, 700, 190, 12); C.shape(cr, h("#E3B27C"), 7)
    for k in range(5):
        x = 78 + k * 135
        C.rrect(cr, x, 1186, 122, 154, 6); C.shape(cr, h("#C98F58"), 4)
        if k % 2 == 0:
            C.rrect(cr, x + 12, 1254, 98, 84, 8); C.shape(cr, h(("#FF9EB5", "#7FC8FF", "#FFD25A")[k // 2]), 5)
            C.rrect(cr, x + 42, 1272, 38, 14, 7); C.shape(cr, (1, 1, 1), 3)
    C.floor_toy(cr, "teddy", 78 + 135 + 61, 1338, 0.95)
    for j, (dx, col, bh) in enumerate(((14, "#FF6B6B", 118), (38, "#5B8DEF", 104), (62, "#6CC58A", 124), (86, "#F2A33C", 110))):
        C.rrect(cr, 78 + 3 * 135 + dx, 1338 - bh, 22, bh, 3); C.shape(cr, h(col), 4)
    # floor: foam puzzle tiles
    cr.rectangle(0, 1356, W, H - 1356 + 200); cr.set_source_rgb(*h("#EFD9B4")); cr.fill()
    cols = ("#FFC9D9", "#C5E6FF", "#FFEBA8", "#CDEFC4")
    size = 150
    for j in range(4):
        for i in range(8):
            C.rrect(cr, -60 + i * size, 1400 + j * size, size, size, 10)
            cr.set_source_rgb(*h(cols[(i + j * 3) % 4])); cr.fill_preserve()
            cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(6); cr.stroke()
    C.line(cr, [(0, 1356), (W, 1356)], 6)
