"""Holiday clothes for the family. An episode asks for them with "outfit": "tet" (see episodes/README.md).

WARDROBE[outfit][who] says what changes; anything not named keeps the everyday look, so everybody stays
recognisable (Mía's buns, Mẹ's pig clip, Bố's glasses, Nóc's bell). Keys:
  top      colour of the top (and the sleeves)      style    "aodai" | "dress" | None = the everyday shape
  trim     colour of collar / hem / buttons         pants, shoes, skirt    colours
  pattern  "mai" blossoms | "tho" round brocade | "tim" hearts     dots     colour of the pattern
  hat      "khan" | "man" | "santa" | "party" | "rabbit" | "lan" | "crown" | "coi" | "taibeo"      hat_col   its colour
  bows     Mía's hair bows                          pin      "red" | "white" rose on the chest
  buttons  colour: a shirt with a button line
  medals   True: three medals on the chest
  star     big yellow star on the chest       heart  colour of a heart on the chest             scarf, bowtie   colour
"""
import math
import cairo
from . import chars as C          # circular on purpose: only used inside functions

GOLD = "#F5C542"
WHITE = "#FFF8EC"

WARDROBE = {
    # Tết: áo dài for everyone; khăn đóng for the men, mấn for the women. No plain white or black tops.
    "tet": {
        "bo": dict(style="aodai", top="#2F5DA8", trim=GOLD, pants=WHITE, shoes="#3A3A45", pattern="tho", dots="#5E8AD0",
                   hat="khan", hat_col="#2F5DA8"),
        "me": dict(style="aodai", top="#F2B632", trim="#D9433B", pants=WHITE, shoes="#D9433B", pattern="mai",
                   dots="#FFF3C4", hat="man", hat_col="#D9433B"),
        "mia": dict(style="aodai", top="#E23E3E", trim=GOLD, pants=WHITE, shoes="#F5C542", pattern="mai",
                    dots="#FFD766", hat="man", hat_col="#E23E3E", bows="#FFD25A"),
        "noc": dict(top="#E23E3E", trim=GOLD, pattern="tho", dots="#FFD766", hat="khan", hat_col="#E23E3E"),
        "ba": dict(style="aodai", top="#8E2F4F", trim=GOLD, pants=WHITE, shoes="#8E2F4F", pattern="tho", dots="#C9788F",
                   hat="man", hat_col="#8E2F4F"),
        "ong": dict(style="aodai", top="#7A3B2A", trim=GOLD, pants=WHITE, shoes="#3A3A45", pattern="tho", dots="#B07A4F",
                    hat="khan", hat_col="#4A2A24"),
        "ba_noi": dict(style="aodai", top="#1F7A78", trim=GOLD, pants=WHITE, shoes="#1F7A78", pattern="tho", dots="#6DB8B2",
                       hat="man", hat_col="#1F7A78"),
        "ong_noi": dict(style="aodai", top="#2F6B45", trim=GOLD, pants=WHITE, shoes="#3A3A45", pattern="tho",
                        dots="#6FA783", hat="khan", hat_col="#234F34"),
    },
    "noel": {
        "bo": dict(top="#2F8F5B", trim="#FFFFFF", pants="#5A4A42", shoes="#3A3A45", hat="santa", scarf="#D9433B"),
        "me": dict(top="#D9433B", trim="#FFFFFF", hat="santa"),
        "mia": dict(top="#E23E3E", stripe="#FFFFFF", trim="#FFFFFF", hat="santa", bows="#3E9B5F"),
        "noc": dict(hat="santa", scarf="#3E9B5F"),
        "ba": dict(top="#2F8F5B", trim="#FFFFFF", scarf="#D9433B"),
        "ong": dict(top="#C9463F", trim="#FFFFFF", hat="santa", scarf="#3E9B5F"),
        "ba_noi": dict(top="#D9433B", trim="#FFFFFF", scarf="#3E9B5F"),
        "ong_noi": dict(top="#2F8F5B", trim="#FFFFFF", hat="santa", scarf="#D9433B"),
    },
    # Solar New Year: party clothes at home.
    "nam-moi": {
        "bo": dict(top="#F4F1EC", trim="#C9C2B8", buttons="#3D4C7A", pants="#3D4C7A", shoes="#3A3A45",
                   bowtie="#D9433B", hat="party", hat_col="#5B8DEF"),
        "me": dict(top="#B0406E", trim=GOLD, pattern="mai", dots="#E58BB0"),
        "mia": dict(style="dress", top="#FF8FB8", skirt="#FFB3D1", trim=GOLD, shoes="#E8448C", dots="#FFF3C4",
                    hat="party", hat_col="#FFD25A", bows="#8F6BD9"),
        "noc": dict(hat="party", hat_col="#E8433F", bowtie="#5B8DEF"),
        "ba": dict(top="#5B6FB5", trim="#FFFFFF", pattern="mai", dots="#C9D3F5"),
        "ong": dict(top="#F4F1EC", trim="#C9C2B8", buttons="#7B5D46", bowtie="#5B8DEF", hat="party", hat_col="#6CC58A"),
        "ba_noi": dict(top="#D98A3C", trim="#FFFFFF", pattern="mai", dots="#FBE0BF"),
        "ong_noi": dict(top="#F4F1EC", trim="#C9C2B8", buttons="#5F7FA6", bowtie="#3E9B5F", hat="party",
                        hat_col="#FF8A5B"),
    },
    # Trung thu is the children's night: Mía is thỏ ngọc (the moon rabbit), Nóc is the lion. Adults dress normally.
    "trung-thu": {
        "mia": dict(style="aodai", top="#FFC94D", trim="#E23E3E", pants="#E23E3E", shoes="#E23E3E", pattern="mai",
                    dots="#FFF3C4", hat="rabbit", bows="#E23E3E"),
        "noc": dict(hat="lan"),
    },
    # 2 September, 30 April: the red shirt with the yellow star.
    "quoc-khanh": {
        "bo": dict(top="#DA251D", star=True), "me": dict(top="#DA251D", star=True),
        "mia": dict(top="#DA251D", stripe=None, star=True, bows="#FFD25A"),
        "noc": dict(bandana="#DA251D"),
        "ba": dict(top="#DA251D", star=True), "ong": dict(top="#DA251D", star=True),
        "ba_noi": dict(top="#DA251D", star=True), "ong_noi": dict(top="#DA251D", star=True),
    },
    # Vu Lan: a rose on the chest. Red = your mother / father is alive, white = they have passed away.
    "vu-lan": {
        "bo": dict(pin="red"), "me": dict(pin="red"), "mia": dict(pin="red"),
        "ba": dict(pin="white"), "ong": dict(pin="white"),
        "ba_noi": dict(pin="white"), "ong_noi": dict(pin="white"),
    },
    # First day of school: only Mía is in uniform.
    "khai-giang": {
        "mia": dict(style="dress", top="#FFFFFF", skirt="#D9433B", trim="#D9433B", shoes="#3A3A45", bowtie="#D9433B",
                    bows="#D9433B"),
    },
    # 14 February: Bố and Mẹ match; Mía and Nóc join in with hearts.
    "valentine": {
        "bo": dict(top="#F7C6D3", trim="#D98CA3", buttons="#C2334D", pants="#4A3A55", shoes="#3A3A45", bowtie="#C2334D"),
        "me": dict(top="#C2334D", trim="#F7C6D3", pattern="tim", dots="#F08CA0"),
        "mia": dict(style="dress", top="#FFFFFF", skirt="#FF7F9F", trim="#E23E5A", shoes="#E23E5A", heart="#E23E5A",
                    bows="#E23E5A"),
        "noc": dict(bandana="#FF7F9F", emblem="heart"),
        "ba": dict(top="#D97A95", trim="#FFE3EA", pattern="tim", dots="#FFD3DE"),
        "ong": dict(top="#F3E3DA", trim="#C9A79A", buttons="#C2334D", bowtie="#C2334D"),
        "ba_noi": dict(top="#B04A6B", trim="#FFE3EA", pattern="tim", dots="#E8A0B6"),
        "ong_noi": dict(top="#FBE9EE", trim="#D9A9B8", buttons="#B04A6B", bowtie="#B04A6B"),
    },
    # 8 March, 20 October: the women's days. Mẹ, Bà and Mía in áo dài; the men in a neat shirt to celebrate them.
    "phu-nu": {
        "bo": dict(top="#CFE3F7", trim="#9DB9D6", buttons="#3D4C7A", pants="#3D4C7A", shoes="#3A3A45"),
        "me": dict(style="aodai", top="#F28CB1", trim="#FFFFFF", pants=WHITE, shoes="#D9608C", pattern="mai",
                   dots="#FFE3EE"),
        "mia": dict(style="aodai", top="#C9A5EE", trim="#FFFFFF", pants=WHITE, shoes="#8F6BD9", pattern="mai",
                    dots="#F3E8FF", bows="#8F6BD9"),
        "ba": dict(style="aodai", top="#7D5BA6", trim=GOLD, pants=WHITE, shoes="#5E4285", pattern="mai", dots="#CDB5E8"),
        "ong": dict(top="#DCE8D4", trim="#A9BD9C", buttons="#5F7A50"),
        "ba_noi": dict(style="aodai", top="#4C9A93", trim=GOLD, pants=WHITE, shoes="#2F6F69", pattern="mai", dots="#BFE3DE"),
        "ong_noi": dict(top="#F3E8C9", trim="#C9B98F", buttons="#8C6A4A"),
    },
    # 20 November, Teachers' Day: Mía wears áo dài to class. (A teacher on screen can wear "phu-nu".)
    "nha-giao": {
        "mia": dict(style="aodai", top="#8CCBF0", trim="#FFFFFF", pants=WHITE, shoes="#4F8FD0", pattern="mai",
                    dots="#FFFFFF", bows="#4F8FD0"),
    },
    # 22 December, the People's Army: Ông Nội in his old uniform with medals, Mía and Nóc play soldiers.
    "bo-doi": {
        "ong_noi": dict(top="#6B7F4A", trim="#4F6036", buttons=GOLD, pants="#6B7F4A", shoes="#3A3A30", medals=True,
                        hat="coi", hat_col="#7C8F58"),
        "mia": dict(top="#7F9A55", stripe=None, buttons=GOLD, hat="taibeo", hat_col="#7F9A55", bows="#E23E3E"),
        "noc": dict(hat="taibeo", hat_col="#7F9A55"),
    },
    # 27 July, War Invalids and Martyrs Day: quiet, tidy clothes. Nothing playful, no hats.
    "tri-an": {
        "ong_noi": dict(top="#6B7F4A", trim="#4F6036", buttons=GOLD, pants="#6B7F4A", shoes="#3A3A30", medals=True),
        "bo": dict(top="#FFFFFF", trim="#C9C2B8", buttons="#3A3A45", pants="#3A3F55", shoes="#2B2B33"),
        "me": dict(top="#F3EFE6", trim="#C9BFAE", buttons="#8C7F6A"),
        "mia": dict(style="dress", top="#FFFFFF", skirt="#4A5878", trim="#4A5878", shoes="#3A3A45", bows="#FFFFFF"),
        "ba": dict(top="#5B5468", trim="#443E50", buttons="#CFC8DA"),
        "ong": dict(top="#EDE8DC", trim="#C9BFAE", buttons="#7B6A52"),
        "ba_noi": dict(top="#4F6670", trim="#3A4D55", buttons="#C9D6DB"),
    },
    # A birthday: party hats for the guests; "birthday": "<who>" in the episode picks who wears "sinh-nhat-sao".
    "sinh-nhat": {
        "bo": dict(hat="party", hat_col="#FF8A5B"), "mia": dict(hat="party", hat_col="#8F6BD9"),
        "noc": dict(hat="party", hat_col="#6CC58A", bowtie="#FFC93D"), "ong": dict(hat="party", hat_col="#5B8DEF"),
        "ong_noi": dict(hat="party", hat_col="#E8433F"),
    },
    "sinh-nhat-sao": {
        "bo": dict(top="#F2A33C", trim="#B8701C", buttons="#FFFFFF", pants="#4A4A5E", shoes="#3A3A45", bowtie="#5B8DEF",
                   hat="crown"),
        "me": dict(top="#7A5BD0", trim=GOLD, pattern="tho", dots="#A992EA", hat="crown"),
        "mia": dict(style="dress", top="#FFD25A", skirt="#FF9EC4", trim="#E8448C", shoes="#E8448C", dots="#FFF3C4",
                    hat="crown", bows="#E8448C"),
        "noc": dict(hat="crown", scarf="#FFC93D"),
        "ba": dict(top="#C74B7A", trim=GOLD, pattern="mai", dots="#F7C3D7", hat="crown"),
        "ong": dict(top="#3F7F7A", trim="#24524E", buttons=GOLD, bowtie="#F2A33C", hat="crown"),
        "ba_noi": dict(top="#3F6FB5", trim=GOLD, pattern="mai", dots="#A9C6F0", hat="crown"),
        "ong_noi": dict(top="#8F3F4F", trim="#5E2632", buttons=GOLD, bowtie="#5B8DEF", hat="crown"),
    },
}
BIRTHDAY = "sinh-nhat"

# Days the family dresses up (Vietnam dates). `audit` asks for this outfit when "post_on" is one of them.
# Family birthdays are not listed: this repo is public. They are in the project's private notes.
# Lunar days worked out for UTC+7, same calendar as LEARNING.md; add the next years there and here together.
FIXED_DAYS = {"01-01": "nam-moi", "02-14": "valentine", "03-08": "phu-nu", "04-30": "quoc-khanh",
              "07-27": "tri-an", "09-02": "quoc-khanh", "09-05": "khai-giang", "10-20": "phu-nu", "11-20": "nha-giao",
              "12-22": "bo-doi", "12-24": "noel", "12-25": "noel"}
LUNAR_DAYS = {"2027-02-05": "tet", "2027-02-06": "tet", "2027-02-07": "tet", "2027-02-08": "tet",
              "2027-08-16": "vu-lan", "2027-09-15": "trung-thu"}


def for_day(day):
    """The outfit the family wears on a "YYYY-MM-DD" day, or None for a day in normal clothes."""
    return LUNAR_DAYS.get(day) or FIXED_DAYS.get(str(day)[5:])


def default_for(who, outfit, birthday=None):
    """The outfit name `who` starts in: at a birthday, the birthday person wears the star version."""
    return "sinh-nhat-sao" if outfit == BIRTHDAY and who == birthday else outfit


def resolve(outfit, who, in_bed=False):
    """What `who` wears: a dict for the drawing functions. {} = everyday clothes. No hats in bed."""
    w = dict(WARDROBE.get(outfit, {}).get(who, {})) if outfit else {}
    if in_bed:
        w.pop("hat", None)
    return w


# ------------------------------------------------------------------ small pieces
def blossom(cr, x, y, r, col):
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        C.ell(cr, x + math.cos(a) * r, y + math.sin(a) * r, r * 0.72, r * 0.72, col, 0)
    C.ell(cr, x, y, r * 0.42, r * 0.42, C.hexc("#E8803C"), 0)


def pattern(cr, w, x0, y0, x1, y1, step=58, r=8):
    """Blossoms or round brocade medallions over a box; the caller has already clipped to the cloth."""
    if not w.get("pattern"):
        return
    col = C.hexc(w["dots"])
    for j in range(int((y1 - y0) / step) + 1):
        for i in range(int((x1 - x0) / step) + 2):
            x, y = x0 + (i + 0.5 * (j % 2)) * step, y0 + (j + 0.5) * step
            if w["pattern"] == "mai":
                blossom(cr, x, y, r, col)
            elif w["pattern"] == "tim":
                heart(cr, x, y, r * 1.3, col)
            else:
                cr.new_sub_path()
                cr.arc(x, y, r * 1.5, 0, 2 * math.pi)
                cr.set_source_rgb(*col); cr.set_line_width(r * 0.4); cr.stroke()
                C.line(cr, [(x - r * 0.7, y), (x + r * 0.7, y)], r * 0.4, col)
                C.line(cr, [(x, y - r * 0.7), (x, y + r * 0.7)], r * 0.4, col)


def heart(cr, x, y, r, col, lw=0):
    cr.move_to(x, y + r)
    cr.curve_to(x - r * 1.7, y - r * 0.1, x - r * 0.9, y - r * 1.3, x, y - r * 0.4)
    cr.curve_to(x + r * 0.9, y - r * 1.3, x + r * 1.7, y - r * 0.1, x, y + r)
    cr.close_path()
    C.shape(cr, col, lw)


def rose(cr, x, y, col, s=1.0):
    red = col == "red"
    for sg in (-1, 1):
        C.ell(cr, x + sg * 13 * s, y + 13 * s, 9 * s, 6 * s, C.hexc("#5FA84E"), 3)
    C.ell(cr, x, y, 17 * s, 16 * s, C.hexc("#E23E3E" if red else "#FFFFFF"), 4)
    inner = C.hexc("#A8242B" if red else "#C9C2B8")
    cr.new_sub_path(); cr.arc(x, y, 9 * s, 0.3, 5.0); cr.set_source_rgb(*inner); cr.set_line_width(3 * s); cr.stroke()
    cr.new_sub_path(); cr.arc(x, y, 4 * s, 2.0, 7.0); cr.set_source_rgb(*inner); cr.set_line_width(3 * s); cr.stroke()


def bowtie(cr, x, y, col, s=1.0):
    for sg in (-1, 1):
        cr.move_to(x, y); cr.line_to(x + sg * 30 * s, y - 16 * s); cr.line_to(x + sg * 30 * s, y + 16 * s); cr.close_path()
        C.shape(cr, C.hexc(col), 5)
    C.ell(cr, x, y, 8 * s, 9 * s, C.hexc(col), 4)


def scarf(cr, x, y, hw, col, tail=90):
    """A knitted scarf: a band under the chin and one hanging end."""
    c = C.hexc(col)
    C.rrect(cr, x + hw * 0.2, y, 36, tail, 6); C.shape(cr, c, 5)
    for k in (1, 2):
        C.line(cr, [(x + hw * 0.2 + 5, y + tail - k * 14), (x + hw * 0.2 + 31, y + tail - k * 14)], 4, (1, 1, 1))
    C.rrect(cr, x - hw, y - 14, 2 * hw, 32, 16); C.shape(cr, c, 5)


def extras(cr, w, y, hw, s=1.0, tail=90, child=False):
    """Things worn over any top. y = the neckline. child = Mía: her big head and her arms hide all but the middle."""
    if w.get("star"):
        C.star5(cr, 0, y + 100 * s, 44 * s, "#FFDE2E")
    if w.get("heart"):
        heart(cr, 0, y + 56, 15, C.hexc(w["heart"]), 4)
    if w.get("scarf"):
        scarf(cr, 0, y + 16 * s, hw * 0.72, w["scarf"], tail)
    if w.get("bowtie"):
        bowtie(cr, 0, y + (40 if child else 28 * s), w["bowtie"], s)
    if w.get("medals"):
        for k, c in enumerate(("#DA251D", "#F5C542", "#DA251D")):
            mx = hw * 0.32 + k * 19 * s
            cr.rectangle(mx - 7 * s, y + 62 * s, 14 * s, 18 * s); C.shape(cr, C.hexc(c), 3)
            C.star5(cr, mx, y + 91 * s, 10 * s, "#FFD25A")
    if child and w.get("buttons"):
        for k in range(3):
            C.ell(cr, 0, y + 48 + k * 32, 5, 5, C.hexc(w["buttons"]), 3)
    if w.get("pin"):
        rose(cr, 8 if child else hw * 0.55, y + 72 * s, w["pin"], s)


# ------------------------------------------------------------------ grown-ups (local coords: feet at y = 0)
def legs(cr, w, dx0, lx):
    """Wide áo dài trousers and shoes."""
    for sg in (-1, 1):
        x = sg * dx0 - sg * lx
        C.ell(cr, x + 6, -8, 32, 14, C.hexc(w["shoes"]))
        C.rrect(cr, x - 27, -170, 54, 158, 10)
        C.shape(cr, C.hexc(w["pants"]))


def adult_top(cr, w, top, hw, height, r, lx=0.0):
    """Body of the clothes, neckline at `top`, half-width hw. Returns nothing; sleeves are drawn by the character."""
    col, trim = C.hexc(w["top"]), C.hexc(w.get("trim", GOLD))
    ao_dai = w.get("style") == "aodai"

    def path():
        if not ao_dai:
            C.rrect(cr, -hw, top, 2 * hw, height, r)
            return
        sway, hem = lx * 0.3, -58
        cr.move_to(-hw + r, top)
        cr.line_to(hw - r, top)
        cr.curve_to(hw - 10, top, hw, top + 20, hw, top + r + 10)
        cr.curve_to(hw, top + 120, hw - 10, top + 140, hw - 8, top + 165)
        cr.curve_to(hw - 2, top + 215, hw + 4 + sway, hem - 50, hw + 6 + sway, hem)
        cr.curve_to(40 + sway, hem + 12, -40 + sway, hem + 12, -hw - 6 + sway, hem)
        cr.curve_to(-hw - 4 + sway, hem - 50, -hw + 2, top + 215, -hw + 8, top + 165)
        cr.curve_to(-hw + 10, top + 140, -hw, top + 120, -hw, top + r + 10)
        cr.curve_to(-hw, top + 20, -hw + 10, top, -hw + r, top)
        cr.close_path()
    path()
    cr.save()
    cr.clip_preserve()
    cr.set_source_rgb(*col); cr.fill()
    pattern(cr, w, -hw - 10, top + 20, hw + 10, -40 if ao_dai else top + height)
    if ao_dai:     # coloured hem
        C.line(cr, [(-hw - 20, -58), (-40, -50), (40, -50), (hw + 20, -58)], 16, trim)
    elif w.get("buttons"):
        C.line(cr, [(0, top), (0, top + height)], 4, trim)
        for k in range(3):
            C.ell(cr, 0, top + 80 + k * 42, 6, 6, C.hexc(w["buttons"]), 3)
    elif w.get("trim"):
        C.line(cr, [(-hw, top + height - 10), (hw, top + height - 10)], 18, trim)
    cr.restore()
    path()
    cr.set_source_rgb(*C.OUT); cr.set_line_width(7); cr.stroke()
    if ao_dai:
        # the slanted áo dài opening: neck -> under the arm, with little knot buttons; and the side slits
        pts = [(10, top + 14), (44, top + 44), (hw - 12, top + 82)]
        C.line(cr, pts, 6, trim)
        for px, py in pts:
            C.ell(cr, px, py, 6, 6, trim, 3)
        for sg in (-1, 1):
            C.line(cr, [(sg * (hw - 26), top + 190), (sg * (hw - 20), -66)], 4)
        C.rrect(cr, -34, top - 8, 68, 26, 10); C.shape(cr, col, 5)      # standing collar
    extras(cr, w, top, hw)


# ------------------------------------------------------------------ Mía
def mia_body(cr, w, cy, bob, lx):
    """Mía's áo dài or dress (her onesie shapes are recoloured in chars.mia). cy = middle of her tummy."""
    col, trim = C.hexc(w["top"]), C.hexc(w["trim"])
    ao_dai = w["style"] == "aodai"
    for sg in (-1, 1):
        x = sg * 30 - sg * lx
        C.ell(cr, x, -13 + bob * 0.3, 27, 15, C.hexc(w["shoes"]), 6)
        C.rrect(cr, x - 19, -62, 38, 48, 8)
        C.shape(cr, C.hexc(w["pants"]) if ao_dai else C.SKIN, 6)
    hem = -34 + bob * 0.4
    flare = 78 if ao_dai else 96

    def path():
        cr.move_to(-40, cy - 84)
        cr.line_to(40, cy - 84)
        cr.curve_to(74, cy - 76, 70, cy - 30, 66, cy - 14)
        cr.curve_to(68, cy + 14, flare - 4, hem - 24, flare, hem)
        cr.curve_to(40, hem + 14, -40, hem + 14, -flare, hem)
        cr.curve_to(-flare + 4, hem - 24, -68, cy + 14, -66, cy - 14)
        cr.curve_to(-70, cy - 30, -74, cy - 76, -40, cy - 84)
        cr.close_path()
    path()
    cr.save()
    cr.clip_preserve()
    cr.set_source_rgb(*col); cr.fill()
    if not ao_dai:
        cr.rectangle(-120, cy - 4, 240, 140)
        cr.set_source_rgb(*C.hexc(w["skirt"])); cr.fill()
        for k in (-2, -1, 0, 1, 2):                       # pleats
            C.line(cr, [(k * 22, cy + 6), (k * 34, hem + 10)], 4, tuple(v * 0.86 for v in C.hexc(w["skirt"])))
        if w.get("dots"):
            for k, (dx, dy) in enumerate(((-52, 26), (-18, 14), (18, 30), (50, 18), (-34, 44), (36, 46))):
                C.ell(cr, dx, cy + dy, 5, 5, C.hexc(w["dots"]), 0)
        C.line(cr, [(-80, cy - 4), (80, cy - 4)], 10, trim)
    pattern(cr, w, -88, cy - 76, 90, hem, step=44, r=6)
    if ao_dai:
        C.line(cr, [(-flare - 10, hem), (-36, hem + 9), (36, hem + 9), (flare + 10, hem)], 12, trim)
    cr.restore()
    path()
    cr.set_source_rgb(*C.OUT); cr.set_line_width(7); cr.stroke()
    if ao_dai:
        pts = [(8, cy - 66), (32, cy - 50), (60, cy - 28)]
        C.line(cr, pts, 5, trim)
        for p in pts:
            C.ell(cr, p[0], p[1], 5, 5, trim, 2)
    extras(cr, w, cy - 84, 74, 0.72, child=True)


# ------------------------------------------------------------------ Nóc
def noc_body(cr, w, by):
    """A little vest over his tummy (by = middle of the body ellipse)."""
    if not w.get("top"):
        return
    C.ell(cr, 0, by, 58, 64, C.hexc(w["top"]))
    cr.save()
    cr.translate(0, by); cr.scale(54, 60); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.save()
    cr.clip()
    pattern(cr, w, -56, by - 30, 60, by + 60, step=40, r=6)
    C.line(cr, [(0, by - 60), (0, by + 64)], 5, C.hexc(w["trim"]))
    C.line(cr, [(-70, by + 50), (70, by + 50)], 12, C.hexc(w["trim"]))
    cr.restore()


def noc_neck(cr, w, cy):
    """Over the collar (cy = the collar line). The gold bell is drawn after this and stays on top."""
    if w.get("bandana"):
        cr.move_to(-46, cy + 2); cr.curve_to(-20, cy + 18, 20, cy + 18, 46, cy + 2)
        cr.line_to(0, cy + 108); cr.close_path()
        C.shape(cr, C.hexc(w["bandana"]), 5)
        if w.get("emblem") == "heart":
            heart(cr, 0, cy + 62, 14, C.hexc("#FFFFFF"), 4)
        else:
            C.star5(cr, 0, cy + 64, 18, "#FFDE2E")
    if w.get("scarf"):
        scarf(cr, 0, cy + 8, 50, w["scarf"], 62)


# ------------------------------------------------------------------ hats (cx, y) = middle of the hairline on top
def hat(cr, w, y, hw):
    """y = where the top of the head is, hw = half-width of the head there."""
    kind = w.get("hat")
    if kind:
        {"khan": khan, "man": man, "santa": santa, "party": party, "rabbit": rabbit, "lan": lan, "crown": crown,
         "coi": coi, "taibeo": taibeo}[kind](
            cr, y, hw, C.hexc(w.get("hat_col", "#E23E3E")), C.hexc(w.get("trim", GOLD)))


def khan(cr, y, hw, col, trim):
    """Khăn đóng: the men's ring turban, folds crossing in the middle, hair showing at the top."""
    b, h = y + hw * 0.42, hw * 0.62
    cr.move_to(-hw * 0.99, b)
    cr.curve_to(-hw * 1.04, b - h * 0.8, -hw * 0.8, b - h * 1.15, -hw * 0.6, b - h * 1.2)
    cr.curve_to(-hw * 0.3, b - h * 1.36, hw * 0.3, b - h * 1.36, hw * 0.6, b - h * 1.2)
    cr.curve_to(hw * 0.8, b - h * 1.15, hw * 1.04, b - h * 0.8, hw * 0.99, b)
    cr.curve_to(hw * 0.5, b - h * 0.42, -hw * 0.5, b - h * 0.42, -hw * 0.99, b)
    cr.close_path()
    C.shape(cr, col, 6)
    dark = tuple(v * 0.7 for v in col)
    for k in (0.3, 0.62):
        for sg in (-1, 1):
            cr.move_to(sg * hw * 0.96, b - h * (0.1 + k * 0.7))
            cr.curve_to(sg * hw * 0.6, b - h * (0.45 + k * 0.62), sg * hw * 0.25, b - h * (0.5 + k * 0.6), 0, b - h * (0.36 + k * 0.42))
            cr.set_source_rgb(*dark); cr.set_line_width(4); cr.stroke()


def man(cr, y, hw, col, trim):
    """Mấn: the women's halo headband."""
    b = y + hw * 0.62

    def arc(rx, ry, back=False):
        cr.save(); cr.translate(0, b); cr.scale(rx, ry)
        (cr.arc_negative if back else cr.arc)(0, 0, 1, 0 if back else math.pi, math.pi if back else 0)
        cr.restore()
    cr.new_path()
    arc(hw * 1.04, hw * 1.0); arc(hw * 0.88, hw * 0.6, True)
    cr.close_path()
    C.shape(cr, col, 6)
    for f in (0.62, 0.8):
        cr.new_path(); arc(hw * (0.75 + 0.22 * f), hw * (0.36 + 0.62 * f) * 0.97)
        cr.set_source_rgb(*trim); cr.set_line_width(4); cr.stroke()


def santa(cr, y, hw, col, trim):
    b, w_ = y + hw * 0.3, hw * 0.78
    cr.move_to(-w_, b)
    cr.curve_to(-w_ * 0.8, b - hw * 0.8, -w_ * 0.1, b - hw * 1.3, w_ * 0.55, b - hw * 1.05)
    cr.curve_to(w_ * 1.0, b - hw * 0.95, w_ * 1.25, b - hw * 0.7, w_ * 1.3, b - hw * 0.45)
    cr.curve_to(w_ * 1.05, b - hw * 0.62, w_ * 0.9, b - hw * 0.6, w_ * 0.8, b - hw * 0.55)
    cr.curve_to(w_ * 0.95, b - hw * 0.3, w_, b - hw * 0.15, w_, b)
    cr.close_path()
    C.shape(cr, C.hexc("#E23E3E"), 6)
    C.ell(cr, w_ * 1.3, b - hw * 0.36, hw * 0.17, hw * 0.17, (1, 1, 1), 5)
    cr.save(); cr.translate(0, b)
    cr.move_to(-w_ * 1.08, hw * 0.12)
    cr.curve_to(-w_ * 0.5, -hw * 0.1, w_ * 0.5, -hw * 0.1, w_ * 1.08, hw * 0.12)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, c in ((hw * 0.32 + 10, C.OUT), (hw * 0.32, (1, 1, 1))):
        cr.set_source_rgb(*c); cr.set_line_width(lw); cr.stroke_preserve()
    cr.new_path(); cr.restore()


def party(cr, y, hw, col, trim):
    cr.save()
    cr.translate(hw * 0.18, y + hw * 0.1); cr.rotate(0.16)
    r, h = hw * 0.4, hw * 1.0

    def path():
        cr.move_to(-r, 0); cr.curve_to(-r * 0.4, r * 0.3, r * 0.4, r * 0.3, r, 0); cr.line_to(0, -h); cr.close_path()
    path()
    cr.save(); cr.clip_preserve()
    cr.set_source_rgb(*col); cr.fill()
    for k in range(4):
        C.line(cr, [(-r, -h * 0.02 - k * h * 0.27), (r, -h * 0.2 - k * h * 0.27)], hw * 0.09, (1, 1, 1))
    cr.restore()
    path(); cr.set_source_rgb(*C.OUT); cr.set_line_width(6); cr.stroke()
    C.ell(cr, 0, -h, hw * 0.13, hw * 0.13, C.hexc("#FF6B6B"), 5)
    cr.restore()


def crown(cr, y, hw, col, trim):
    """The birthday crown: gold paper with coloured dots."""
    b, r = y + hw * 0.3, hw * 0.56
    cr.move_to(-r, b)
    for px, py in ((-1.12, 0.95), (-0.55, 0.45), (0, 1.15), (0.55, 0.45), (1.12, 0.95), (1, 0)):
        cr.line_to(px * r, b - py * r)
    cr.curve_to(r * 0.5, b + r * 0.16, -r * 0.5, b + r * 0.16, -r, b)
    cr.close_path()
    C.shape(cr, C.hexc("#FFD25A"), 6)
    for px, py, c in ((-1.12, 0.98, "#FF6B6B"), (0, 1.18, "#5B8DEF"), (1.12, 0.98, "#FF6B6B"), (-0.5, 0.2, "#6CC58A"),
                      (0, 0.24, "#FF7FB0"), (0.5, 0.2, "#6CC58A")):
        C.ell(cr, px * r, b - py * r, hw * 0.08, hw * 0.08, C.hexc(c), 3)


def coi(cr, y, hw, col, trim):
    """Mũ cối: the hard sun helmet, with the red badge and yellow star."""
    b = y + hw * 0.3
    cr.move_to(-hw * 0.86, b)
    cr.curve_to(-hw * 0.84, b - hw * 0.95, hw * 0.84, b - hw * 0.95, hw * 0.86, b)
    cr.close_path(); C.shape(cr, col, 6)
    C.line(cr, [(-hw * 0.8, b - hw * 0.12), (hw * 0.8, b - hw * 0.12)], hw * 0.09, tuple(v * 0.75 for v in col))
    cr.move_to(-hw * 1.2, b + hw * 0.16)
    cr.curve_to(-hw * 0.8, b - hw * 0.16, hw * 0.8, b - hw * 0.16, hw * 1.2, b + hw * 0.16)
    cr.curve_to(hw * 0.6, b + hw * 0.1, -hw * 0.6, b + hw * 0.1, -hw * 1.2, b + hw * 0.16)
    cr.close_path(); C.shape(cr, col, 6)
    C.ell(cr, 0, b - hw * 0.34, hw * 0.16, hw * 0.16, C.hexc("#DA251D"), 4)
    C.star5(cr, 0, b - hw * 0.34, hw * 0.1, "#FFDE2E")


def taibeo(cr, y, hw, col, trim):
    """Mũ tai bèo: the soft cloth hat with a floppy brim."""
    b = y + hw * 0.24
    cr.move_to(-hw * 0.7, b)
    cr.curve_to(-hw * 0.72, b - hw * 0.72, hw * 0.72, b - hw * 0.72, hw * 0.7, b)
    cr.close_path(); C.shape(cr, col, 6)
    cr.move_to(-hw * 0.72, b - hw * 0.1)
    cr.curve_to(-hw * 0.3, b - hw * 0.2, hw * 0.3, b - hw * 0.2, hw * 0.72, b - hw * 0.1)
    for k in range(5):            # wavy brim, right to left
        x0, x1 = hw * (1.12 - 0.448 * k), hw * (1.12 - 0.448 * (k + 1))
        if k == 0:
            cr.line_to(x0, b + hw * 0.16)
        cr.curve_to(x0 - hw * 0.12, b + hw * (0.3 if k % 2 else 0.1), x1 + hw * 0.12, b + hw * (0.3 if k % 2 else 0.1),
                    x1, b + hw * 0.16)
    cr.close_path(); C.shape(cr, tuple(v * 0.92 for v in col), 6)
    C.star5(cr, 0, b - hw * 0.33, hw * 0.19, "#E23E3E")


def rabbit(cr, y, hw, col, trim):
    """Thỏ ngọc: white rabbit ears on a band."""
    for sg in (-1, 1):
        cr.save(); cr.translate(sg * hw * 0.36, y + hw * 0.1); cr.rotate(sg * 0.2)
        C.ell(cr, 0, -hw * 0.5, hw * 0.2, hw * 0.6, (1, 1, 1), 6)
        C.ell(cr, 0, -hw * 0.46, hw * 0.09, hw * 0.4, C.hexc("#FFB3C7"), 0)
        cr.restore()
    cr.save(); cr.translate(0, y + hw * 0.62); cr.scale(hw * 0.8, hw * 0.66)
    cr.new_path(); cr.arc(0, 0, 1, 1.12 * math.pi, 1.88 * math.pi); cr.restore()
    for lw, c in ((22, C.OUT), (12, (1, 1, 1))):
        cr.set_source_rgb(*c); cr.set_line_width(lw); cr.stroke_preserve()
    cr.new_path()


def lan(cr, y, hw, col, trim):
    """A small lion-dance head, worn like a cap."""
    b = y + hw * 0.42
    red, gold = C.hexc("#E23E3E"), C.hexc("#FFC93D")
    for sg in (-1, 1):
        C.ell(cr, sg * hw * 0.86, b - hw * 0.62, hw * 0.2, hw * 0.26, gold, 5)          # ears
    cr.move_to(-hw * 0.95, b)
    cr.curve_to(-hw * 0.98, b - hw * 1.25, hw * 0.98, b - hw * 1.25, hw * 0.95, b)
    cr.close_path(); C.shape(cr, red, 6)
    cr.move_to(-hw * 0.16, b - hw * 0.86); cr.line_to(0, b - hw * 1.3); cr.line_to(hw * 0.16, b - hw * 0.86); cr.close_path()
    C.shape(cr, gold, 5)                                                                # horn
    for sg in (-1, 1):
        C.ell(cr, sg * hw * 0.4, b - hw * 0.46, hw * 0.24, hw * 0.24, (1, 1, 1), 5)
        C.ell(cr, sg * hw * 0.36, b - hw * 0.42, hw * 0.11, hw * 0.12, C.OUT, 0)
        C.line(cr, [(sg * hw * 0.16, b - hw * 0.76), (sg * hw * 0.6, b - hw * 0.8)], 8, gold)
    C.ell(cr, 0, b - hw * 0.3, hw * 0.12, hw * 0.1, C.hexc("#3E9B5F"), 4)
    for k in range(7):                                                                  # fluffy fringe
        C.ell(cr, (k - 3) * hw * 0.3, b + (abs(k - 3) - 3) * -1.5 - 4, hw * 0.18, hw * 0.16, (1, 1, 1), 5)
