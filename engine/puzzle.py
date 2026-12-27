"""A big wooden jigsaw a child can really work on: the piece is in the hand, bumps against the board,
gets turned, thrown, put down, and drops into its place.

Scene:   "puzzle": {"x": 690, "picture": "noc", "cols": 2, "rows": 2, "cell": 140,
                    "pieces": [{"k": 0, "at": "mia", "ang": 180}]}
         pieces = only the loose ones (k = place on the board, counted row by row from 0); all others are already in.
         "at" = who holds it, or a number = lying on the floor at that x. "ang" = how wrongly it is turned (0 = right way up).
Events:  [t, "puzzle", "try",   k, who, seconds]   push it against its place; it does not go in and comes back to the hand
         [t, "puzzle", "fit",   k, who, seconds]   it goes in (turn it to 0 first)
         [t, "puzzle", "take",  k, who, seconds]   take it from the board / the floor / someone else's hand
         [t, "puzzle", "turn",  k, degrees, seconds]
         [t, "puzzle", "throw", k, x, seconds]     throw it on the floor at x
         [t, "puzzle", "down",  k, x, seconds]     put it down calmly at x
"""
from __future__ import annotations

import math

import cairo

from . import chars as C

BOTTOM = 1716                 # world y of the bottom of the picture (the board stands on the floor)
FLOOR_Y = 1738                # where a piece lies on the floor
VERBS = ("try", "fit", "take", "turn", "throw", "down")
PICTURES = ("noc", "family")
DUR = {"try": 1.6, "fit": 0.8, "take": 0.6, "turn": 0.5, "throw": 0.6, "down": 0.5}
HOLD_ANG = {True: 0.62, False: 0.8}       # arm angle while holding a piece (child, grown-up)


def seg(t, a, b):
    return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)


def ease(u):
    return u * u * (3 - 2 * u)


def spec(sc):
    p = sc.get("puzzle")
    return dict({"x": 690, "picture": "noc", "cols": 2, "rows": 2, "cell": 140, "pieces": []}, **p) if p else None


def slot(p, k):
    """Middle of place k on the board, world coords."""
    c = p["cell"]
    return (p["x"] + (k % p["cols"] - (p["cols"] - 1) / 2) * c, BOTTOM - (p["rows"] - 1 - k // p["cols"] + 0.5) * c)


def errors(sc, actors):
    p, out = spec(sc), []
    evs = [e for e in sc.get("events", []) if isinstance(e, list) and len(e) > 2 and e[1] == "puzzle"]
    if p is None:
        return ["'puzzle' event but the scene has no \"puzzle\""] if evs else []
    if sc.get("set") in ("tooth", "bathroom", "dining"):
        out.append(f"the puzzle stands on the floor, not in the {sc.get('set')} set")
    if p["picture"] not in PICTURES:
        out.append(f"puzzle picture must be one of {PICTURES}")
    loose = {q["k"]: q for q in p["pieces"]}
    if any(not 0 <= k < p["cols"] * p["rows"] for k in loose):
        out.append("puzzle piece number is outside the board")
    ang = {k: q.get("ang", 0) for k, q in loose.items()}
    for e in sorted(evs, key=lambda e: e[0]):
        if e[2] not in VERBS or len(e) < 5:
            out.append(f"puzzle supports {VERBS}, each with a piece and who / x / degrees: {e}")
        elif e[3] not in loose:
            out.append(f"puzzle piece {e[3]} is not in \"pieces\": {e}")
        elif e[2] in ("try", "fit", "take") and e[4] not in sc.get("cast", {}):
            out.append(f"puzzle: {e[4]} is not in this scene: {e}")
        elif e[2] == "turn":
            ang[e[3]] += e[4]
        elif e[2] == "fit" and ang[e[3]] % 360:
            out.append(f"puzzle: piece {e[3]} is still turned {ang[e[3]] % 360} degrees when it goes in: {e}")
    return out


class View:
    """The puzzle at one moment: where every loose piece is, and whose arm is on it."""

    def __init__(self, sc, events, t, states, body):
        """body(who, state) -> (x, y, scale, shoulder_x, shoulder_y, arm_len, is_child)"""
        self.p, self.body, self.states = spec(sc), body, states
        self.pieces = []          # (k, x, y, angle, mode, who)   mode: board / floor / hand
        for q in self.p["pieces"]:
            self.pieces.append(self.piece(q, [e for e in events if e[1] == "puzzle" and e[3] == q["k"]], t))
        for k, x, y, ang, mode, who in self.pieces:
            if who and states[who]["visible"]:
                self.reach(who, x, y)

    def rest(self, at, k):
        if at == "board":
            return slot(self.p, k)
        if not isinstance(at, str):
            return float(at), FLOOR_Y
        s = self.states[at]
        x, y, sc, sx, sy, L, child = self.body(at, s)
        a, f = HOLD_ANG[child], s["face"]
        return x + f * sc * (sx + math.sin(a) * L) - f * 8, y + sc * (sy + math.cos(a) * L) - 26

    def piece(self, q, evs, t):
        k, at, ang = q["k"], q.get("at", "board"), float(q.get("ang", 0))
        pos, mode, who = None, None, None
        for e in evs:
            if e[0] > t:
                break
            verb, arg = e[2], e[4]
            u = seg(t, e[0], e[0] + float(e[5] if len(e) > 5 else DUR[verb]))
            pos = mode = who = None
            if verb == "turn":
                ang += float(arg) * ease(u)
                continue
            if verb == "try":
                at = arg
                if u < 1:
                    r = ease(seg(u, 0, 0.25)) * (1 - ease(seg(u, 0.8, 1)))       # out to the board, and back
                    x0, y0 = self.rest(arg, k)
                    x1, y1 = slot(self.p, k)
                    j = math.sin((t - e[0]) * 26) * 9 * (1 if 0.25 < u < 0.8 else 0)     # push, push
                    pos, mode, who = (x0 + (x1 - x0) * r + j, y0 + (y1 - y0) * r - abs(j) * 0.6), "hand", arg
                continue
            to = "board" if verb == "fit" else arg
            if u < 1:
                x0, y0 = self.rest(at, k)
                x1, y1 = self.rest(to, k)
                v = ease(u) if verb != "throw" else u
                arc = {"throw": 230, "down": 0}.get(verb, 0) * math.sin(u * math.pi)
                pos = (x0 + (x1 - x0) * v, y0 + (y1 - y0) * v - arc)
                mode = "hand"
                who = {"fit": arg, "take": arg}.get(verb) or (at if verb == "down" and u < 0.6 else None)
                if verb == "throw":
                    ang += 360 * u
            if u >= 1 or verb in ("fit", "take"):
                at_new = to
            else:
                at_new = at
            if u < 1:
                return k, pos[0], pos[1], ang, mode, who
            at = at_new
        if pos is None:
            pos = self.rest(at, k)
            mode = "board" if at == "board" else "hand" if isinstance(at, str) else "floor"
            who = at if mode == "hand" else None
        return k, pos[0], pos[1], ang, mode, who

    def reach(self, who, px, py):
        """Aim the arm at the piece; step / lean in when the arm is too short."""
        s = self.states[who]
        x, y, sc, sx, sy, L, child = self.body(who, s)
        f, grip = s["face"], self.p["cell"] * 0.42
        ax, ay = x + f * sc * sx, y + sc * sy
        dx, dy = px - ax, py - ay
        far = L * sc + grip
        if abs(dy) < far:
            need = abs(dx) - math.sqrt(far * far - dy * dy)
        else:
            need = abs(dx) - 30
        if need > 0 and dx * f > 0:
            s["x"] += f * need
            ax += f * need
            dx -= f * need
        s["reach"] = math.atan2(dx * f, dy)
        s["hand_xy"] = (ax + f * sc * math.sin(s["reach"]) * L, ay + sc * math.cos(s["reach"]) * L)

    # ---------------------------------------------------------------- drawing
    def draw_back(self, cr, r):
        """The board with the pieces already in, and pieces lying on the floor (behind the people)."""
        p = self.p
        c, w, h = p["cell"], p["cell"] * p["cols"], p["cell"] * p["rows"]
        x0, y0 = p["x"] - w / 2, BOTTOM - h
        for sg in (-1, 1):        # feet
            C.rrect(cr, p["x"] + sg * (w / 2 - 26) - 20, BOTTOM + 8, 40, 26, 6); C.shape(cr, C.hexc("#9C5C2E"), 5)
        C.rrect(cr, x0 - 20, y0 - 20, w + 40, h + 40, 16); C.shape(cr, C.hexc("#E2A565"), 7)
        cr.rectangle(x0, y0, w, h); C.shape(cr, C.hexc("#A9713F"), 4)
        loose = {q[0]: q for q in self.pieces}
        for k in range(p["cols"] * p["rows"]):
            sx, sy = slot(p, k)
            if k in loose and loose[k][4] != "board":     # an empty place: the hole shows the shape it needs
                path(cr, p, k, sx, sy)
                cr.set_source_rgb(*C.hexc("#8A5A31")); cr.fill()
        for k in range(p["cols"] * p["rows"]):
            if k not in loose or loose[k][4] == "board":
                draw_piece(cr, p, k, *slot(p, k), 0.0, r)
        for k, x, y, ang, mode, who in self.pieces:
            if mode == "floor":
                draw_piece(cr, p, k, x, y - 22, ang, r, flat=0.5)

    def draw_front(self, cr, r):
        """Pieces in someone's hand or in the air, over the people, with the fingers on top."""
        for k, x, y, ang, mode, who in self.pieces:
            if mode != "hand":
                continue
            draw_piece(cr, self.p, k, x, y, ang, r)
            s = self.states.get(who) if who else None
            if s and s.get("hand_xy"):
                hx, hy = s["hand_xy"]
                C.ell(cr, hx, hy, 18, 18, C.SKIN, 5)


def path(cr, p, k, cx, cy):
    """The outline of piece k around (cx, cy): flat on the outside of the picture, a knob or a hole inside."""
    c, cols, rows = p["cell"], p["cols"], p["rows"]
    col, row = k % cols, k // cols
    out = lambda a, b: 1 if (a + b) % 2 == 0 else -1
    right = 0 if col == cols - 1 else out(col, row)
    left = 0 if col == 0 else -out(col - 1, row)
    bottom = 0 if row == rows - 1 else -out(col, row)
    top = 0 if row == 0 else out(col, row - 1)
    h = c / 2
    R, D = 0.135 * c, 0.10 * c
    half = math.sqrt(R * R - D * D)
    cr.new_path()
    cr.move_to(cx - h, cy - h)
    for kind, (ax, ay), (dx, dy), (nx, ny) in ((top, (-h, -h), (1, 0), (0, -1)), (right, (h, -h), (0, 1), (1, 0)),
                                               (bottom, (h, h), (-1, 0), (0, 1)), (left, (-h, h), (0, -1), (-1, 0))):
        if kind:
            a0 = math.atan2(-D, -half)              # in (along, outward) coords, circle centre at (h, D)
            sweep = 2 * math.pi - (math.atan2(-D, half) - a0)
            for i in range(17):
                a = a0 - sweep * i / 16
                u, v = h + math.cos(a) * R, (D + math.sin(a) * R) * kind
                cr.line_to(cx + ax + dx * u + nx * v, cy + ay + dy * u + ny * v)
        cr.line_to(cx + ax + dx * c, cy + ay + dy * c)
    cr.close_path()


def picture(p, r):
    """The whole picture, drawn once (kept in the renderer's background cache)."""
    key = ("puzzle", p["picture"], p["cols"], p["rows"], p["cell"])
    if key in r.bg:
        return r.bg[key]
    w, h, z = p["cell"] * p["cols"], p["cell"] * p["rows"], 2
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w * z), int(h * z))
    cr = cairo.Context(s)
    cr.scale(z, z)
    cr.set_source_rgb(*C.hexc("#BFE6FA")); cr.paint()
    cr.rectangle(0, h * 0.8, w, h); cr.set_source_rgb(*C.hexc("#A8D98A")); cr.fill()
    if p["picture"] == "noc":
        C.ell(cr, w * 0.88, h * 0.12, 26, 26, C.hexc("#FFD25A"), 0)
        C.noc(cr, w / 2, h * 0.97, h / 330, 1, eyes="open", mood="smile")
    else:                  # Bố, Mía and Mẹ: heads and shoulders, one face in each piece of the top row
        q = h / 250
        C.bo(cr, w * 0.17, h * 0.25 + 475 * 0.36 * q, 0.36 * q, 1, eyes="open", mood="smile")
        C.me(cr, w * 0.83, h * 0.25 + 485 * 0.36 * q, 0.36 * q, -1, mood="smile")
        C.mia(cr, w * 0.5, h * 0.36 + 240 * 0.5 * q, 0.5 * q, 1, eyes="happy", mood="grin")
    r.bg[key] = s
    return s


def draw_piece(cr, p, k, x, y, ang, r, flat=1.0):
    pic = picture(p, r)
    c = p["cell"]
    cr.save()
    cr.translate(x, y)
    cr.scale(1, flat)
    cr.rotate(math.radians(ang))
    path(cr, p, k, 0, 0)
    cr.save()
    cr.clip_preserve()
    cr.translate(-(k % p["cols"] + 0.5) * c, -(k // p["cols"] + 0.5) * c)
    cr.scale(0.5, 0.5)
    cr.set_source_surface(pic)
    cr.get_source().set_extend(cairo.EXTEND_PAD)
    cr.paint()
    cr.restore()
    path(cr, p, k, 0, 0)
    cr.set_source_rgb(*C.OUT); cr.set_line_width(5); cr.stroke()
    cr.restore()
