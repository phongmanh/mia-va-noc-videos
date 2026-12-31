"""Turn an episode script (episodes/*.json) into a 1080x1920 video.

The script format is documented in episodes/README.md.
"""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path

import cairo
import numpy as np

from . import chars as C
from . import fireworks as K
from . import friends as F
from . import outfits as O
from . import puzzle as P
from . import sound
from . import voice

FPS, W, H, SR = 30, 1080, 1920, 48000
END_CARD = 3.5
ACTORS = ("bo", "me", "mia", "noc", "ba", "ong", "ba_noi", "ong_noi",   # ba / ong = Ngoại
          "be_bo", "su", "tin", "co", "shipper")                           # friends, the teacher, the delivery man (friends.py)
GRANDS = ("ba", "ong", "ba_noi", "ong_noi")
ADULTS = ("bo", "me") + GRANDS + F.GROWNUPS
KIDS = ("mia",) + F.KIDS          # same body rig, so the same size, poses and props
# Bump when a rule changes how a finished video looks or sounds: the robot then lists the booked videos made before it.
RULES = "2026-12-30"
SERIES_SHAPES = {"two-ways", "habit-lesson", "safety-lesson", "feelings-lesson"}
MOVES = {"walk", "run", "tiptoe", "enter", "exit", "jump", "fall", "getup", "shake", "laugh", "point", "wave",
         "eat", "brush", "sleep", "hide", "show"}
LIVELY_MAX_STILL = 10.0       # funny series: longest stretch (s) with no movement, gesture, sound or effect
LIVELY_MOVES_PER_MIN = 8.0
TAIL_MAX = 1.5                # a scene ends this soon (s) after the last thing that happens in it
GAP_MAX = 0.8                 # longest pause (s) inside a scene where nobody speaks or moves; longer ones are closed
SILENT_MAX = 3.0              # `audit` fails on a longer stretch with no voice, no sound and no real movement
STILL_MAX = 10.0              # someone on screen this long (s) without a word or a move gets a note in `audit`
# the "meaning" block every episode carries (see episodes/README.md, audit step 3)
MEANING_TEXT = ("worry", "mia_does", "why_line", "pushback_line", "answer_line", "parent_takeaway")
BAD_WORDS = ["đồ khùng", "đồ ngốc", "đồ điên", "đồ quỷ"]
NAMES = {"me": ("Mẹ Heo", "#3FA36B"), "mia": ("Mía", "#FF5C9A"), "bo": ("Bố Ỉn", "#3D6FE0"), "noc": ("Nóc", "#A86B3C"),
         "ba": ("Bà Ngoại", "#A4507F"), "ong": ("Ông Ngoại", "#8C6A4A"),
         "ba_noi": ("Bà Nội", "#3B8884"), "ong_noi": ("Ông Nội", "#4F76A8"),
         "be_bo": ("Bơ", "#6E9E3F"), "su": ("Su", "#8F6BD9"), "tin": ("Tin", "#3F87CF"), "co": ("Cô giáo", "#D9861F"),
         "shipper": ("Chú giao hàng", "#C4661A")}
SERIES = {
    "hoc-ngoan": ("Mía học ngoan", "#FF7FB0"),
    "funny": ("Nhà có Nóc", "#3FB5A8"),
    "bo-hay-me": ("Bố hay Mẹ?", "#F08A3C"),
}
MAX_LENGTH = 150             # hard stop: well under YouTube's 3-minute Shorts limit
SETS = ("living", "living_door", "bathroom", "kitchen", "dining", "bedroom", "garden", "que", "lop", "ban_cong", "tooth")
# feet y on each set; scale per actor; head height (for camera / marks)
FLOOR = {"living": 1700, "living_door": 1700, "kitchen": 1700, "dining": 1700, "bedroom": 1700, "garden": 1700, "que": 1700, "lop": 1700, "ban_cong": 1700, "bathroom": 1540, "tooth": 1700}
# Where people sleep: a "sleep" of SLEEP_MIN seconds or more puts them in the bed (bedroom) or on the sofa
# (living room). head_x = where the head rests, y = body line, slot = shift for a 2nd/3rd person.
# A shorter "sleep" is nodding off where they stand.
BEDS = {"bedroom": dict(head_x=C.BED_X + 140, y=1200, slot=(70, -62), blanket=True),
        "living": dict(head_x=565, y=1110, slot=(0, 0), blanket=False)}
SLEEP_MIN = 2.5
NEW_FROM = {"bm": 37, "fn": 37, "hn": 35}     # first episodes that need "research" and the story's main event
METHOD_FROM = {"bm": 38, "hn": 35}            # first episodes that need sources for what they teach ("method")
LAUGH_S = 1.5             # default length of a laugh on screen
# "dining" set: everyone except Nóc sits on a chair behind the dinner table (feet y while seated).
# Nóc stays on the floor in front of the table. Walking in/out is done standing, then they sit.
SIT_Y = {"bo": 1622, "me": 1618, "ba": 1582, "ong": 1588, "ba_noi": 1582, "ong_noi": 1588, "co": 1582, "shipper": 1588, "mia": 1585,
         **dict.fromkeys(F.KIDS, 1585)}
CHAIR_TOP = {"bo": 1209, "me": 1209, "ba": 1208, "ong": 1214, "ba_noi": 1208, "ong_noi": 1214, "co": 1208, "shipper": 1214, "mia": 1300,
             **dict.fromkeys(F.KIDS, 1300)}


def seated(name, s, set_name):
    return set_name == "dining" and name in SIT_Y and not s.get("move") and s.get("visible", True)
BED_EASE = 0.6
ACTOR_DY = {"me": -40, "bo": 0, "mia": 30, "noc": 100, "ba": -30, "ong": -20, "ba_noi": -30, "ong_noi": -20, "co": -30, "shipper": -20, **dict.fromkeys(F.KIDS, 30)}
SCALE = {"me": 0.95, "bo": 0.92, "mia": 1.05, "noc": 1.05, "ba": 0.9, "ong": 0.92, "ba_noi": 0.88, "ong_noi": 0.95, "co": 0.92, "shipper": 0.94,
         "be_bo": 1.02, "su": 1.08, "tin": 1.04}
BATH_SCALE = {"me": 0.95, "bo": 0.92, "mia": 1.15, "noc": 1.25, "ba": 0.9, "ong": 0.92, "ba_noi": 0.88, "ong_noi": 0.95, "co": 0.92, "shipper": 0.94,
              **dict.fromkeys(F.KIDS, 1.15)}
HEAD = {"me": 485, "bo": 475, "mia": 240, "noc": 215, "ba": 468, "ong": 462, "ba_noi": 468, "ong_noi": 461, "co": 470, "shipper": 470, **dict.fromkeys(F.KIDS, 240)}
# Default camera: zoom in a little and lift the floor, so faces stay above the Reels caption/buttons
# (bottom ~350 px of the phone screen is covered by the page name, caption and buttons).
BASE_ZOOM = 1.15
FEET_ON_SCREEN = 1560
SAFE_X = (170, 910)          # stand inside this so nobody is cut by the zoomed edges
HALF_W = {"bo": 105, "me": 115, "mia": 105, "noc": 100, "ba": 110, "ong": 115, "ba_noi": 118, "ong_noi": 115, "co": 112, "shipper": 118, **dict.fromkeys(F.KIDS, 105), "su": 120}   # body half-width (x scale) for overlap checks
SHOULDER = {"bo": (82, -355, 150), "me": (80, -365, 145), "ba": (78, -352, 140), "ong": (84, -345, 145),
            "ba_noi": (80, -352, 140), "ong_noi": (84, -345, 145), "co": (78, -352, 140), "shipper": (82, -352, 145)}  # local shoulder x, y, arm length
SPOON = 92
EAT_SPEED = 5.0              # spoon bowl -> mouth -> bowl, radians per second (one bite ~1.25 s)
SPOON_REACH = 40             # audit: the spoon must get this close (world px) to the eater's mouth
POSES = {  # (arm_l, arm_r, item angle)
    "stand": (0.25, -0.25, 0.0),
    "hold": (0.25, 1.35, 0.0),
    "raise": (0.25, 2.6, 0.0),
    "armsup": (-2.6, 2.6, 0.0),
    "shrug": (-1.3, 1.3, 0.0),
    "hips": (0.25, -0.25, 0.0),
    "wave": (0.25, 2.5, 0.0),
    "hug": (-1.4, 1.4, 0.0),
    "cheek": (0.25, 3.0, 0.0),
    "elbow": (0.25, -0.25, 0.0),   # cough/sneeze into the elbow: right sleeve over nose and mouth
    "call": (0.25, -0.25, 0.0),    # voice call: the phone (hold "phone") pressed to the ear
}
EYES = {"open", "happy", "shock", "sleepy", "smug", "closed"}
MOODS = {"smile", "grin", "sad", "flat", "cry", "angry"}      # angry: children only
TOOTH_MOODS = {"happy", "worried", "hurt"}
ITEMS = {"toothbrush", "toothbrush_blue", "bowl", "phone", "book", "ball", "candy", "remote", "flower", "spoon", "car", "duck",
         "bauble", "drum", "candle", "parcel", *C.BANANA_LEN}
VERBS = {"say", "laugh", "walk", "run", "tiptoe", "face", "set", "shake", "jump", "fall", "getup", "brush", "point",
         "enter", "exit", "eat", "sleep", "wave", "hide", "show", "climb"}
FX = {"mark", "tip", "sparkle", "hearts", "zzz", "bubbles", "title", "think", "outside", "steam", "countdown", "fireworks"}
TREE_VERBS = {"hang", "drop", "take", "star", "lights", "shake"}
CLIMB_SETS = ("living", "living_door")   # sets with a sofa to climb on
CLIMB_S = 0.8                # seconds a climb up / down takes
HUG_REACH = 330              # a hug closes around someone this near (px); further away = arms open, "come here"
HUG_FADE = 160               # ...and lets go over this many px more
HUG_EASE = 0.35              # seconds to step in / let go
HUG_CROUCH = 150             # how far a grown-up bends down to hug a child (px, before scale)
HUG_KNEEL = {"noc": 85}       # ...and steps down to their floor line (px; 40 for a child), so the shoulders are level
HUG_ARM = 1.15               # longest arm in a hug, compared with the same arm hanging down
LIFT_NEAR = 200              # audit: an adult this close with pose hug / armsup counts as lifting a child
SFX_NAMES = set(sound.SFX)
# Story audit: a thing the dialogue or a title talks about must be on screen (held, on the floor, or the set).
# (label, words that mention it, things that count as showing it, how far: 0 = same scene, 1 = also the next one)
AUDIT_RULES = [
    ("messy toys", r"(dọn|cất|bừa).{0,25}đồ chơi|đồ chơi.{0,25}(dọn|cất|bừa)", {"floor_toys"}, 1),
    ("toys", r"đồ chơi", {"floor_toys", "ball", "book", "blocks", "car", "teddy", "duck"}, 1),
    ("ball", r"\bbóng\b|\bbanh\b", {"ball"}, 0),
    ("candy", r"\bkẹo\b", {"candy"}, 0),
    ("phone", r"điện thoại", {"phone"}, 0),
    ("remote", r"điều khiển|remote", {"remote"}, 0),
    ("toothbrush", r"bàn chải|đánh răng", {"toothbrush", "toothbrush_blue", "brush", "set:tooth", "set:bathroom"}, 0),
    ("book", r"\bsách\b", {"book"}, 0),
    ("bowl / food", r"\btô\b|\bchén\b|\bcanh\b|\bcơm\b", {"bowl", "dog_bowl", "eat", "set:kitchen", "set:dining"}, 0),
    ("banana", r"\bchuối\b", set(C.BANANA_LEN), 0),
    ("spoon", r"\bmuỗng\b|\bthìa\b", {"spoon", "eat"}, 0),
    ("flower", r"bông hoa|\bhoa\b(?! hậu)", {"flower"}, 0),
    ("teddy", r"gấu bông", {"teddy"}, 0),
    ("toy car", r"xe đồ chơi|xe hơi", {"car"}, 0),
    ("duck", r"con vịt", {"duck"}, 0),
    ("blocks", r"xếp hình|khối gỗ", {"blocks"}, 0),
    ("puzzle", r"miếng hình|ghép hình|ráp hình|miếng cuối", {"puzzle"}, 0),
    ("Christmas tree", r"cây thông|cây noel", {"tree"}, 0),
    ("ornament", r"trái châu", {"bauble"}, 0),
    ("drum", r"cái trống|đánh trống", {"drum"}, 0),
    ("parcel", r"gói hàng|thùng hàng|cái hộp", {"parcel"}, 0),
    ("gift box", r"hộp quà|mở quà", {"gift"}, 0),
    ("candle", r"thắp nến|cây nến|ngọn nến", {"candle"}, 0),
    ("bedroom", r"lên giường|giường", {"set:bedroom"}, 1),
    ("garden", r"\bvườn\b|ngoài sân|ra sân|\bsân\b|ra ngoài chơi|tưới cây|tưới hoa", {"set:garden", "set:que"}, 0),
]
TOY_Y = 1735                 # where floor toys sit (just in front of the sofa, behind people's feet)
DOOR_S = 0.45                # seconds the front door takes to open or close
TREE_DROP = 0.45             # seconds an ornament takes to fall off the tree
TOY_FLY = 0.55               # seconds a toy takes to fly into the toy box


def outside_end(e):
    """When a [t, "fx", "outside", who, arrive, stay] view ends (stay defaults to the rest of the scene)."""
    return e[0] + float(e[4] if len(e) > 4 else 2.0) + float(e[5] if len(e) > 5 else 1e9)


def seg(t, a, b):
    return 0.0 if b <= a and t < a else 1.0 if b <= a else min(1.0, max(0.0, (t - a) / (b - a)))


def ease(u):
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


# ------------------------------------------------------------------ loading / checking
class Episode:
    def __init__(self, path):
        self.path = Path(path)
        self.d = json.loads(self.path.read_text(encoding="utf-8"))
        self.series = self.d.get("series", "hoc-ngoan")
        self.outfit = self.d.get("outfit")      # holiday clothes for the whole episode (engine/outfits.py)
        self.scenes = self.d["scenes"]
        self.birthday = self.d.get("birthday")  # who has the birthday (with outfit "sinh-nhat")
        self.starts = []
        t = 0.0
        for sc in self.scenes:
            self.starts.append(t)
            t += float(sc["length"])
        self.body = t
        self.length = t + END_CARD
        self.lines = []      # (abs_t, who, vn, en, audio)
        self.laughs = []     # same shape, no subtitle
        self.events = []     # (abs_t, scene_idx, ev)

    @staticmethod
    def busy_for(e, audio_of):
        """How long (s) one event keeps the scene alive: a spoken line, a move, a new face..."""
        nums = [float(x) for x in e[3:] if isinstance(x, (int, float)) and not isinstance(x, bool)]
        if e[2] == "say":
            return len(audio_of[id(e)]) / SR
        if e[2] in ("walk", "run", "tiptoe", "enter", "exit"):
            return float(e[4])
        if e[1] == "camera":
            return 0.0                    # a zoom on people who do nothing is not an action
        if e[2] in ("set", "face", "hide", "show"):
            return 0.6
        return max([x for x in nums if x <= 20] + [1.5])     # any other number may be how long it takes

    def close_gaps(self, audio_of):
        """Pull later events earlier when nobody speaks or moves for more than GAP_MAX s (Liam, 30 Dec 2026: bm32 had
        pauses for no reason). Start times are guessed before the voice exists; a line shorter than the guess left a
        hole, and only lines that were too long were ever corrected."""
        out = []
        for si, sc in enumerate(self.scenes):
            evs = sorted(sc.get("events", []), key=lambda e: e[0])
            end, cut = 0.0, 0.0
            for e in evs:
                t = float(e[0]) - cut
                if t - end > GAP_MAX + 0.01:
                    cut += t - end - GAP_MAX
                    t = end + GAP_MAX
                e[0] = round(t, 2)
                end = max(end, t + self.busy_for(e, audio_of))
            if cut > 0.05:
                sc["length"] = round(float(sc["length"]) - cut, 2)
                out.append(f"scene {si + 1}: {cut:.1f}s of pauses where nothing happens were closed")
        return out

    def english_audit(self):
        """Words the voice would read as English ("to" sounded like "too", Liam, 30 Dec 2026)."""
        bad = {}
        for si, who, text in self.spoken():
            if who != "noc":
                for w in voice.english_words(text):
                    bad.setdefault(w, si)
        return [f"voice: \"{w}\" (scene {si}) is read the English way; add its Vietnamese sounds to READ_AS in "
                "engine/voice.py, or to LOANWORDS if that is how people say it" for w, si in bad.items()]

    def silence_audit(self):
        """Pauses in the finished timing (needs `check` with voices): nobody talks or laughs for SILENT_MAX s and nothing
        big happens either. A silent chase, a long eat or fireworks are fine; new faces alone are not."""
        out = []
        if not self.lines:
            return out
        for si, sc in enumerate(self.scenes):
            a, b = self.starts[si], self.starts[si] + float(sc["length"])
            busy = [(t, t + len(x[4]) / SR) for x in self.lines + self.laughs for t in [x[0]] if a <= t < b]
            for e in sc.get("events", []):
                pose = e[2] == "set" and isinstance(e[3], dict) and e[3].get("pose") not in (None, "stand")   # a hug is a moment
                if e[2] != "say" and (pose or e[2] in MOVES or e[1] in ("sfx", "fx", "toys", "tree", "puzzle", "door")):
                    d = 1.5 if pose else 0.8 if e[1] == "sfx" else self.busy_for(e, {})
                    busy.append((a + float(e[0]), a + float(e[0]) + d))
            end = a
            for x, y in sorted(busy) + [(b, b)]:
                if x - end > SILENT_MAX:
                    out.append(f"silence: scene {si + 1} is quiet for {x - end:.1f}s (from {end - a:.1f}s, max "
                               f"{SILENT_MAX:g}s): nobody talks or moves; shorten it or let something happen")
                end = max(end, y)
        return out

    def trim_tails(self, audio_of):
        """End a scene TAIL_MAX seconds after the last thing that happens in it (Liam, 28 Dec 2026: Mẹ stood alone in
        the empty bedroom for 8 s after everyone had run out)."""
        out = []
        for si, sc in enumerate(self.scenes):
            end = max([0.0] + [float(e[0]) + self.busy_for(e, audio_of) for e in sc.get("events", [])])
            want = round(end + TAIL_MAX, 2)
            if float(sc["length"]) > want + 0.05:
                out.append(f"scene {si + 1}: nothing happens in the last {float(sc['length']) - end:.1f}s; "
                           f"ends at {want:g}s instead of {float(sc['length']):g}s")
                sc["length"] = want
        return out

    def still_notes(self):
        """People who stand on screen for more than STILL_MAX s without a word, a move or a new face
        (Liam, 28 Dec 2026). Listening is fine for a while; after that give them something to do."""
        out = []
        for si, sc in enumerate(self.scenes):
            seen, length = self.seen(si), float(sc.get("length", 0))
            for a in sc.get("cast", {}):
                if a not in ACTORS or a == "noc":
                    continue
                b = sorted([0.0, length] + [float(e[0]) for e in sc.get("events", []) if e[1] == a])
                for x, y in zip(b, b[1:]):
                    if y - x > STILL_MAX and sum(x < t < y for t in seen.get(a, ())) / 4 > STILL_MAX:
                        out.append(f"scene {si + 1}: {a} does nothing for {y - x:.0f}s (from {x:g}s); give them a gesture, "
                                   "a look, a step or a line, or let them leave")
        return out

    def layout_warnings(self):
        """People too close (bodies overlap) or standing where the zoomed frame cuts them."""
        out = []
        for si, sc in enumerate(self.scenes):
            sc_ = (BATH_SCALE if sc.get("set") == "bathroom" else SCALE)
            if sc.get("set") == "tooth":
                continue
            # rest positions: start x, then the end of every move
            spots = {a: [(0.0, st.get("x", 540))] for a, st in sc.get("cast", {}).items()
                     if a in ACTORS and st.get("visible", True)}
            for ev in sorted(sc.get("events", []), key=lambda e: e[0]):
                if len(ev) > 4 and ev[1] in ACTORS and ev[2] in ("walk", "run", "tiptoe", "enter"):
                    spots.setdefault(ev[1], []).append((ev[0] + float(ev[4]), float(ev[3])))
            for ev in sc.get("events", []):
                if len(ev) > 2 and ev[1] in KIDS + ADULTS and ev[2] == "fall":
                    xs = [max([p for p in spots[o] if p[0] <= ev[0] + 0.01], default=spots[o][0])[1]
                          for o in spots]
                    me_x = max([p for p in spots[ev[1]] if p[0] <= ev[0] + 0.01], default=spots[ev[1]][0])[1]
                    others = [x for x in xs if x != me_x]
                    room = max(min([me_x - x for x in others if x < me_x] + [me_x - SAFE_X[0] + 120]),
                               min([x - me_x for x in others if x >= me_x] + [SAFE_X[1] + 120 - me_x]))
                    need = HEAD[ev[1]] * sc_[ev[1]] + 60
                    if room < need:
                        out.append(f"scene {si + 1}: {ev[1]} falls at {ev[0]}s but has only {room:.0f} px of room "
                                   f"(needs {need:.0f}); move people apart")
            lying = {a for a, st in sc.get("cast", {}).items() if st.get("lie")}
            names = list(spots)
            for a in names:
                for t, x in spots[a]:
                    if not (SAFE_X[0] - 20 <= x <= SAFE_X[1] + 20) and not (x < -100 or x > 1180):
                        out.append(f"scene {si + 1}: {a} stops at x={x:.0f}, the edge of the frame cuts them "
                                   f"(keep {SAFE_X[0]}-{SAFE_X[1]})")
            for i, a in enumerate(names):
                for b in names[i + 1:]:
                    if a in lying or b in lying:
                        continue
                    if sc.get("front_door") and any(sc["cast"].get(n, {}).get("in_door") for n in (a, b)):
                        continue          # on the other side of the front door
                    need = HALF_W[a] * sc_[a] + HALF_W[b] * sc_[b]
                    for t, xa in spots[a]:
                        xb = max([p for p in spots[b] if p[0] <= t + 0.01], default=spots[b][0])[1]
                        if abs(xa - xb) < need and -100 <= xa <= 1180:
                            out.append(f"scene {si + 1}: {a} and {b} overlap at x={xa:.0f}/{xb:.0f} "
                                       f"(need {need:.0f} px apart)")
                            break
        return out

    def shown(self, sc):
        """Everything a viewer can see in a scene: held items, floor toys, actions, the set."""
        out = {f"set:{sc.get('set')}"}
        for st in sc.get("cast", {}).values():
            if st.get("hold"):
                out.add(st["hold"])
        toys = sc.get("toys", [])
        for ty in toys:
            out.add(ty.get("item") if isinstance(ty, dict) else ty)
        if toys:
            out.add("floor_toys")
        if sc.get("call"):         # a video call: the whole scene is the phone screen
            out.add("phone")
        if sc.get("puzzle"):
            out.add("puzzle")
        if sc.get("tree"):
            out.add("tree")
            if sc["tree"].get("balls"):
                out.add("bauble")
        for ev in sc.get("events", []):
            if len(ev) > 4 and ev[1] == "fx" and ev[2] == "think":
                out.add(ev[4])
            if len(ev) > 3 and ev[2] == "set" and isinstance(ev[3], dict) and ev[3].get("hold"):
                out.add(ev[3]["hold"])
            if len(ev) > 2 and ev[2] in ("eat", "brush"):
                out.add(ev[2])
        return out

    def audit(self):
        """Story vs screen: things the lines and titles talk about that viewers can't see.
        A finding that is fine on purpose (e.g. the ball is only on the phone screen) goes in the episode's
        "audit_ok": {"ball": "why it's fine"} so it is not reported again."""
        import re
        ok = self.d.get("audit_ok", {})
        shown = [self.shown(sc) for sc in self.scenes]
        out = []
        for si, sc in enumerate(self.scenes):
            for ev in sc.get("events", []):
                if len(ev) < 4:
                    continue
                if ev[2] == "say" and ev[1] in ACTORS:
                    text = str(ev[3])
                elif ev[1] == "fx" and ev[2] in ("title", "tip"):
                    text = " ".join(str(x) for x in ev[3:] if isinstance(x, str))
                else:
                    continue
                low = text.lower()
                for label, rx, need, reach in AUDIT_RULES:
                    if label in ok or not re.search(rx, low):
                        continue
                    seen = set().union(*shown[si:si + 1 + reach])
                    if not (need & seen):
                        out.append(f"scene {si + 1}: \"{text}\" talks about {label}, but there is no "
                                   f"{' / '.join(sorted(need))} on screen")
                    break   # one finding per line is enough
        # actions, not only things: a cough/sneeze shown as the right way must really cover nose and mouth.
        # "cheek" is a hand on the cheek, never a cover. Once a line or tip teaches covering, every later
        # sneeze/cough needs pose "elbow"; before that (the "wrong way" part of the story) it may be uncovered.
        if "sneeze" not in ok:
            sneeze_rx = r"(hắt xì|hắt hơi|(^|[\s.,…])xì|khụ)\s*!"   # the sneeze/cough itself, not talk about it
            teach_rx = r"khuỷu tay|che (miệng|mũi)"
            taught = False
            for si, sc in enumerate(self.scenes):
                pose = {n: (c or {}).get("pose", "stand") for n, c in sc.get("cast", {}).items()}
                elbow_here = any(p == "elbow" for p in pose.values()) or any(
                    len(e) > 3 and e[2] == "set" and isinstance(e[3], dict) and e[3].get("pose") == "elbow"
                    for sc2 in self.scenes[si:si + 2] for e in sc2.get("events", []))
                for ev in sorted(sc.get("events", []), key=lambda e: e[0]):
                    if len(ev) < 4:
                        continue
                    if ev[2] == "set" and isinstance(ev[3], dict) and "pose" in ev[3]:
                        pose[ev[1]] = ev[3]["pose"]
                        continue
                    if ev[2] == "say" and ev[1] in ACTORS:
                        text = str(ev[3])
                    elif ev[1] == "fx" and ev[2] in ("title", "tip"):
                        text = " ".join(str(x) for x in ev[3:] if isinstance(x, str))
                    else:
                        continue
                    low = text.lower()
                    if ev[2] == "say" and ev[1] != "noc" and re.search(sneeze_rx, low):
                        p = pose.get(ev[1], "stand")
                        if p == "cheek":
                            out.append(f"scene {si + 1}: {ev[1]} says \"{text}\" with pose cheek; a hand on the "
                                       f"cheek does not cover the mouth (use pose elbow)")
                        elif taught and p != "elbow":
                            out.append(f"scene {si + 1}: {ev[1]} says \"{text}\" after covering was taught, but "
                                       f"is not covering (set pose elbow before the line)")
                    if re.search(teach_rx, low):
                        taught = True
                        if "khuỷu tay" in low and not elbow_here:
                            out.append(f"scene {si + 1}: \"{text}\" talks about the elbow, but nobody uses "
                                       f"pose elbow in this scene or the next")
        # sleeping must happen in a bed or on the sofa (a short nod-off standing up is fine)
        if "bed" not in ok:
            for si, sc in enumerate(self.scenes):
                for ev in sc.get("events", []):
                    if len(ev) > 2 and ev[2] == "sleep" and ev[1] != "noc":
                        dur = float(ev[3]) if len(ev) > 3 else 3
                        if dur >= SLEEP_MIN and sc.get("set") not in BEDS:
                            out.append(f"scene {si + 1}: {ev[1]} sleeps {dur:g}s in the {sc.get('set')}, where "
                                       f"there is no bed or sofa (use set bedroom or living)")
        return out + self.meaning_audit() + self.story_audit() + self.lively_audit() + self.climb_audit() + self.outfit_audit() + self.new_year_audit() \
            + self.phone_audit() + self.hug_audit() + self.retold_audit() + self.opening_audit() \
            + self.narrator_audit() + self.tip_audit() + self.research_audit()

    def seen(self, si):
        """{who: set of times} for everyone really in the picture during scene si (looked at 4 times a second)."""
        sc = self.scenes[si]
        out = {}
        for n, start in sc.get("cast", {}).items():
            if n not in ACTORS:
                continue
            a = Actor(n, start, sc.get("set"))
            a.events = sorted([e for e in sc.get("events", []) if len(e) > 2 and e[1] == n], key=lambda e: e[0])
            for k in range(int(float(sc.get("length", 0)) * 4) + 1):
                st = a.state(k / 4)
                if n in sc.get("call", []) or (st["visible"] and -40 < st["x"] < 1120):
                    out.setdefault(n, set()).add(k / 4)
        return out

    def retold_audit(self):
        """Act the story, don't retell it (Liam, 27 Dec 2026: hn29 Mía shows a car to Bơ, who is never seen; bm27
        is about Tin being left out at school, told in the living room). Checks:
        - a friend the lines are about (Bơ, Su, Tin, any "bạn/bé X") is on screen in the episode
        - someone who is called or spoken to ("Bơ ơi!") is on screen in that very scene
        - a story about school (2+ lines) has a scene at school (set lop)
        - new episodes name the main event, the scene that acts it and who is in it ("story": event, event_scene,
          event_who), and those people are really there
        Fine on purpose: audit_ok "retold"."""
        import re
        if "retold" in self.d.get("audit_ok", {}):
            return []
        out = []
        seen = [self.seen(si) for si in range(len(self.scenes))]
        anyone = set().union(*seen) if seen else set()
        lines = self.spoken()
        for name, who in F.NAMES.items():
            about = [(sn, t) for sn, w, t in lines if w != who and re.search(rf"\b{name}\b", t)]
            if about and who not in anyone:
                out.append(f"retold: {len(about)} line(s) are about {name} (\"{about[0][1]}\"), but {name} is never on "
                           f"screen; put \"{who}\" in the scene and act it")
                continue
            for sn, t in about:
                if re.search(rf"\b{name} ơi\b", t) and who not in seen[sn - 1]:
                    out.append(f"retold: scene {sn}: \"{t}\" talks to {name}, but {name} is not in this scene")
        other = {}
        for sn, w, t in lines:
            for m in re.findall(r"\b(?:[Bb]ạn|[Bb]é) ([A-ZĐÂÊÔƠƯ]\w*)", t):
                if m not in F.NAMES and m not in ("Mía", "Nóc", "Bố", "Mẹ"):
                    other.setdefault(m, []).append(t)
        for m, ts in other.items():
            if len(ts) >= 2:
                out.append(f"retold: {len(ts)} lines are about \"{m}\", a child the engine can't draw; use Bơ, Su or Tin, "
                           "or add the child to engine/friends.py")
        school = [t for sn, w, t in lines if re.search(r"(ở|trên|vô|tới|trong|cả) (lớp|trường)\b|\bcô giáo\b", t.lower())]
        if len(school) >= 2 and not any(sc.get("set") == "lop" for sc in self.scenes):
            out.append(f"retold: {len(school)} lines are about school (\"{school[0]}\"), but no scene is at school; act it "
                       "in the classroom (set lop)")
        if self.is_new():
            st = self.d.get("story") or {}
            who, k = st.get("event_who"), st.get("event_scene")
            if not (st.get("event") and isinstance(who, list) and who and isinstance(k, int) and 1 <= k <= len(self.scenes)):
                out.append("retold: \"story\" needs \"event\" (the thing that happens), \"event_scene\" (1, 2...: the scene "
                           "that acts it) and \"event_who\" (who is in it), so the story is shown and not only told")
            else:
                gone = [w for w in who if w not in seen[k - 1]]
                if gone:
                    out.append(f"retold: the main event is in scene {k}, but {', '.join(map(str, gone))} is not on screen there")
        return out

    def is_new(self):
        """Written after 27 Dec 2026: rules that need extra fields only count from these numbers on."""
        import re
        m = re.match(r"([a-z]+)(\d+)", self.d.get("id", ""))
        return bool(m) and int(m.group(2)) >= NEW_FROM.get(m.group(1), 0)

    def opening_audit(self):
        """The first seconds decide if people stay (YouTube Studio, 11 Dec 2026; Liam: action early, no title card).
        A close-up from the first frame, words within 0.6 s, a real action by 10 s, no big title before 15 s."""
        if "opening" in self.d.get("audit_ok", {}) or not self.scenes:
            return []
        out = []
        evs, t0 = [], 0.0
        for sc in self.scenes:
            evs += [(t0 + float(e[0]), e) for e in sc.get("events", []) if len(e) > 2]
            t0 += float(sc.get("length", 0))
        if not any(t <= 0.3 and e[1] == "camera" for t, e in evs):
            out.append("opening: no close-up at the start; add [0.0, \"camera\", \"zoom\", who, 1.5, 2]")
        first = min([t for t, e in evs if e[2] == "say" and e[1] in ACTORS and e[1] != "noc"], default=99)
        if first > 0.6:
            out.append(f"opening: the first words come at {first:g}s; someone must talk within 0.6 s")
        if not any(1.0 <= t <= 10.5 and e[1] in ACTORS and e[2] in MOVES - {"laugh"} | {"climb"} for t, e in evs):
            out.append("opening: nobody does anything in the first 10 s; show Mía acting on what she wants")
        for t, e in evs:
            if e[1] == "fx" and e[2] == "title" and t < 15:
                out.append(f"opening: big title \"{e[3]}\" at {t:g}s; no title card in the first 15 s")
        return out

    def narrator_audit(self):
        """No invisible narrator (Liam, 11 Dec 2026: explanations are said by a parent to Mía, in the moment).
        Someone out of the picture may call out once per scene ("Mía ơi!"), not explain."""
        if "narrator" in self.d.get("audit_ok", {}):
            return []
        out = []
        for si, sc in enumerate(self.scenes):
            seen = self.seen(si)
            hidden = [e for e in sc.get("events", []) if len(e) > 3 and e[2] == "say" and e[1] in ACTORS and e[1] != "noc"
                      and not any(abs(t - float(e[0])) <= 1.0 for t in seen.get(e[1], ()))]
            for who in {e[1] for e in hidden}:
                mine = [e for e in hidden if e[1] == who]
                if len(mine) > 1:
                    out.append(f"scene {si + 1}: {who} says {len(mine)} lines without being on screen (\"{mine[0][3]}\"); "
                               "bring them into the picture")
        return out

    def tip_audit(self):
        """Tip cards stay readable (Liam, 11 Dec 2026: text ran out of the box). The engine shrinks long lines; a
        line that has to shrink below 80 % is too long to read."""
        cr = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8))
        out = []
        for si, sc in enumerate(self.scenes):
            for e in sc.get("events", []):
                if len(e) > 3 and e[1] == "fx" and e[2] == "tip":
                    for txt, size in zip([x for x in e[3:5] if isinstance(x, str)], (54, 46)):
                        if txt and fit_size(cr, txt, size, TIP_TEXT_W) < size * 0.8:
                            out.append(f"scene {si + 1}: tip line \"{txt}\" is too long for the box; shorten it (~26 letters)")
        return out

    def research_audit(self):
        """Research before writing (project rule, 24 Dec 2026): new episodes list 2+ pages that were read.
        What the story TEACHES needs sources too (Liam, 27 Dec 2026: "why shake?" - the way to calm down in hn35 was
        the writer's own idea): "method" = what is taught, the line that says it, why it works, and 2+ of those pages."""
        import re
        if not self.is_new():
            return []
        src = self.d.get("research")
        links = [u for u in src if str(u).startswith("http")] if isinstance(src, list) else []
        out = [] if len(links) >= 2 else ["research: list the pages you read for this story in \"research\" (2+ links, 1+ "
                                          "Vietnamese when there is one); never add a link you did not open"]
        m = re.match(r"([a-z]+)(\d+)", self.d.get("id", ""))
        if self.series == "funny" or int(m.group(2)) < METHOD_FROM.get(m.group(1), 0):
            return out
        me = self.d.get("method")
        me = me if isinstance(me, dict) else {}
        if not all(isinstance(me.get(k), str) and me[k].strip() for k in ("what", "line", "why")):
            return out + ["method: add \"method\": {\"what\": the way to handle it that the story teaches, \"line\": the spoken line "
                          "that teaches it, \"why\": why it works, \"sources\": [2+ links from \"research\" that recommend it]}"]
        if me["line"] not in [t for _, _, t in self.spoken()]:
            out.append(f"method: nobody says \"{me['line']}\" in the episode")
        sites = {str(u).split("/")[2].removeprefix("www.") for u in me.get("sources") or [] if u in links}
        if len(sites) < 2:
            out.append(f"method: \"{me['what']}\" needs 2+ pages from different sites that recommend it (from \"research\"); "
                       "if you can't find them, teach something the sources do recommend")
        return out

    def outfits_used(self):
        """(where, outfit) for every place the script names one: episode, scene, cast and set events."""
        out = [("episode", self.outfit)] if "outfit" in self.d else []
        for si, sc in enumerate(self.scenes):
            where = f"scene {si + 1}"
            if "outfit" in sc:
                out.append((where, sc["outfit"]))
            out += [(f"{where}: {a}", st["outfit"]) for a, st in sc.get("cast", {}).items() if "outfit" in st]
            out += [(f"{where}: {e[1]}", e[3]["outfit"]) for e in sc.get("events", [])
                    if isinstance(e, list) and len(e) > 3 and e[2] == "set" and isinstance(e[3], dict) and "outfit" in e[3]]
        return out

    def outfit_audit(self):
        """On a holiday the family dresses for it (Liam, 24 Dec 2026). An episode held for a dress-up day
        ("post_on", see outfits.for_day) must use that day's clothes at least once."""
        want = O.for_day(self.d.get("post_on", ""))
        used = [o for _, o in self.outfits_used()]
        if not want or "outfit" in self.d.get("audit_ok", {}) or want in used or O.BIRTHDAY in used:
            return []
        return [f"outfit: posts on {self.d['post_on']}, a day the family dresses up, but nobody wears \"{want}\"; add "
                f"\"outfit\": \"{want}\" to the episode or scene (or say why not in audit_ok \"outfit\")"]

    def new_year_audit(self):
        """Tết is the lunar New Year; 1 January is only Tết Dương lịch, one day off (Liam, 28 Dec 2026: bm33 called
        it "mùng 1" and "năm mới thiệt"). For an episode held for 1 January: no "mùng 1", no "real" new year, no
        lunar Tết clothes, and somebody says that Tết ta is still to come."""
        import re
        if not str(self.d.get("post_on", "")).endswith("-01-01") or "new year" in self.d.get("audit_ok", {}):
            return []
        said = [t for _, _, t in self.spoken()]
        titles = [str(e[3]) for sc in self.scenes for e in sc.get("events", [])
                  if isinstance(e, list) and len(e) > 3 and e[1:3] == ["fx", "title"]]
        out = [f"new year: \"{t}\" makes 1 January sound like the lunar Tết; say \"1 tháng 1\" / \"Tết Dương lịch\""
               for t in said + titles + [self.d.get("title", ""), self.d.get("caption", "")]
               if re.search(r"m[ùồ]ng (1|một)\b|năm mới thiệt", t, re.I)]
        if "tet" in [o for _, o in self.outfits_used()]:
            out.append("new year: outfit \"tet\" is for the lunar Tết; 1 January wears \"nam-moi\"")
        if not re.search(r"tết ta|tết âm|tết nguyên đán", " ".join(said), re.I):
            out.append("new year: nobody says that Tết ta (the lunar one) is still to come")
        return out

    def phone_audit(self):
        """A voice call is held to the ear (Liam, 25 Dec 2026: bm28 Bố and Mẹ talked on a phone held out in front).
        - whoever holds a phone and talks to someone on it needs pose "call" at that line
        - a line about someone talking on the phone needs somebody in pose "call" in that scene
        - pose "call" needs the phone in the hand
        Video calls, games and photos keep the phone in front. Fine on purpose: audit_ok "phone call"."""
        import re
        if "phone call" in self.d.get("audit_ok", {}):
            return []
        out = []
        video_rx = r"video|thấy mặt"
        any_rx = r"\ba ?l[ôo]\b|cúp máy|chào (anh|chị|cô|chú|sếp) (nha|nhé|ạ)|\b(bà|ông) nói"
        # a grown-up says "Dạ" to a boss, customer, teacher or parent, so with a phone in hand it is a call
        # (but "Dạ… con." is said to Mía)
        adult_rx = r"^\W*dạ\b(?!.*\bcon\W*$)"
        about_rx = r"(nói chuyện|nói|nghe) (qua )?điện thoại|nói chuyện với (bà|ông|cô|chú|sếp|khách)|đang gọi (cho )?(bà|ông|cô|chú|sếp)"
        for si, sc in enumerate(self.scenes):
            evs = sorted([e for e in sc.get("events", []) if len(e) > 2], key=lambda e: e[0])
            says = [e for e in evs if len(e) > 3 and e[2] == "say" and e[1] in ACTORS]
            if sc.get("call") or any(re.search(video_rx, str(e[3]).lower()) for e in says):
                continue
            actors = {}
            for n, start in sc.get("cast", {}).items():
                if n in ACTORS and n != "noc":
                    actors[n] = a = Actor(n, start, sc.get("set"))
                    a.events = [e for e in evs if e[1] == n]
            where, told = f"scene {si + 1}", set()
            for t in sorted({0.0} | {float(e[0]) for e in evs}):
                for n, a in actors.items():
                    st = a.state(t)
                    if st["pose"] == "call" and st["hold"] != "phone" and n not in told:
                        told.add(n)
                        out.append(f"{where}: {n} has pose call at {t:g}s but holds no phone (add \"hold\": \"phone\")")
            for e in says:
                low = str(e[3]).lower()
                st = {n: a.state(float(e[0])) for n, a in actors.items()}
                me = st.get(e[1])
                if me and me["hold"] == "phone" and me["pose"] != "call" and (
                        re.search(any_rx, low) or (e[1] in ADULTS and re.search(adult_rx, low))):
                    out.append(f"{where}: {e[1]} says \"{e[3]}\" on the phone, but the phone is not at the ear "
                               f"(use pose \"call\" with hold \"phone\")")
                elif re.search(about_rx, low) and any(o["hold"] == "phone" for o in st.values()) and not any(
                        o["pose"] == "call" for o in st.values()):
                    out.append(f"{where}: \"{e[3]}\" is about a phone call, but nobody holds the phone to the ear "
                               f"(use pose \"call\")")
        return out

    def hug_audit(self):
        """A hug must touch (Liam, 26 Dec 2026: people "hugged" with their arms straight out, a step apart).
        - pose "hug" needs someone within reach before it ends (arms open while they run in is fine)
        - a line that says someone is hugged now (ôm) needs a hug in that scene
        Fine on purpose: audit_ok "hug"."""
        import re
        if "hug" in self.d.get("audit_ok", {}):
            return []
        out = []
        for si, sc in enumerate(self.scenes):
            if sc.get("set") in ("dining", "tooth"):
                continue
            evs = sorted([e for e in sc.get("events", []) if len(e) > 2], key=lambda e: e[0])
            actors = {}
            for n, start in sc.get("cast", {}).items():
                if n in ACTORS:
                    actors[n] = a = Actor(n, start, sc.get("set"))
                    a.events = [e for e in evs if e[1] == n]
            touched, alone = set(), {}     # alone: who -> when the hug that reached nobody started
            for k in range(int(float(sc.get("length", 0)) * 5) + 1):
                st = {n: a.state(k / 5) for n, a in actors.items()}
                for n, s_ in st.items():
                    if s_["hug"] <= 0.5 or not -60 < s_["x"] < 1140:
                        if n in alone and n not in touched:
                            out.append(self._no_hug(si, n, alone[n]))
                        alone.pop(n, None)
                        touched.discard(n)
                        continue
                    alone.setdefault(n, k / 5)
                    p = Renderer.hug_partner(n, st)
                    if p and p[1] >= 1:
                        touched.add(n)
            out += [self._no_hug(si, n, t) for n, t in alone.items() if n not in touched]
            hugged = any(c.get("pose") == "hug" for c in sc.get("cast", {}).values()) or any(
                e[2] == "set" and len(e) > 3 and isinstance(e[3], dict) and e[3].get("pose") == "hug" for e in evs)
            for e in evs:
                if e[2] == "say" and len(e) > 3 and not hugged and re.search(
                        r"\bôm\b.{0,12}\b(nè|nha|cái|đi|chặt)\b", str(e[3]).lower()):
                    out.append(f"scene {si + 1}: \"{e[3]}\" is about a hug, but nobody hugs (use pose \"hug\")")
        return out

    @staticmethod
    def _no_hug(si, n, t):
        return (f"scene {si + 1}: {n} hugs the air at {t:g}s; bring the other person within {HUG_REACH} px "
                f"(or use another pose)")

    def climb_audit(self):
        """Climbing and looking out must be real (Liam, 21 Dec 2026: hn23 Mía "leo" but floated in mid-air,
        far from the window, with nothing outside). Checks:
        - nobody hangs in the air: up more than 40 px needs climb sofa, or an adult close by with pose hug
        - a line that says someone climbs (leo / trèo, not "hông leo") needs a climb in that scene
        - climbing to the window, or a line about the sofa being by the window, needs "window": "sofa"
        - a line that sees someone come home through the window needs fx outside in that scene"""
        import re
        if "climb" in self.d.get("audit_ok", {}):
            return []
        out = []
        climb_rx = r"\b(leo|trèo)\b"
        not_rx = r"(hông|không|đừng|cấm|chưa|thôi)\s+(được\s+|có\s+)?(leo|trèo)"
        for si, sc in enumerate(self.scenes):
            if sc.get("set") == "tooth":
                continue
            where = f"scene {si + 1}"
            evs = sc.get("events", [])
            climbs = [e for e in evs if len(e) > 3 and e[2] == "climb" and e[3] == "sofa"]
            sofa_win = sc.get("window") == "sofa"
            outside = any(len(e) > 2 and e[1] == "fx" and e[2] == "outside" for e in evs)
            # 1. floating
            actors = {}
            for name, start in sc.get("cast", {}).items():
                if name in ACTORS:
                    a = Actor(name, start, sc.get("set"))
                    a.events = sorted([e for e in evs if e[1] == name], key=lambda e: e[0])
                    actors[name] = a
            told = set()
            views = [e for e in evs if len(e) > 3 and e[1] == "fx" and e[2] == "outside"]
            for k in range(int(float(sc.get("length", 0)) * 4) + 1):
                t = k / 4
                st = {n: a.state(t) for n, a in actors.items()}
                for e in views:
                    o = st.get(e[3])
                    if (e[0] <= t < outside_end(e) and o and o["visible"] and -60 < o["x"] < 1140
                            and ("two", e[3]) not in told):
                        told.add(("two", e[3]))
                        out.append(f"{where}: {e[3]} is outside the window and in the room at {t:g}s; end the "
                                   f"outside view (its 6th value = seconds to stay) before {e[3]} comes in")
                for n, s_ in st.items():
                    if n in told or not s_["visible"] or s_.get("inbed") or s_.get("bed", 0) > 0:
                        continue
                    if s_["dy"] < -40 and not s_.get("on") and not (s_.get("in_door") and sc.get("front_door")):
                        lifted = n in KIDS + ("noc",) and any(
                            m in ADULTS and o["visible"] and o["pose"] in ("hug", "armsup") and abs(o["x"] - s_["x"]) <= LIFT_NEAR
                            for m, o in st.items() if m != n)
                        if not lifted:
                            told.add(n)
                            out.append(f"{where}: {n} is {-s_['dy']:.0f} px up in the air at {t:g}s with nothing "
                                       f"under them; use [t, \"{n}\", \"climb\", \"sofa\"] or have an adult "
                                       f"next to them lift them (pose hug or armsup)")
            # 2.-4. what the lines say
            for ev in evs:
                if len(ev) < 4 or ev[2] != "say" or ev[1] not in ACTORS:
                    continue
                text = str(ev[3])
                low = text.lower()
                if re.search(climb_rx, low) and not re.search(not_rx, low) and not climbs and ev[1] != "noc":
                    out.append(f"{where}: \"{text}\" says someone climbs, but nobody climbs in this scene "
                               f"(use [t, who, \"climb\", \"sofa\"])")
                if re.search(r"(sát|gần|cạnh|kế)\s+cửa sổ", low) and not sofa_win:
                    out.append(f"{where}: \"{text}\" puts the sofa by the window, but the window is on the far "
                               f"wall; add \"window\": \"sofa\" to the scene")
                if re.search(r"thấy (bố|mẹ|ông|bà)|(bố|mẹ|ông|bà) về rồi", low) and sofa_win and not outside:
                    out.append(f"{where}: \"{text}\" sees someone outside, but nothing is in the window; "
                               f"add [t, \"fx\", \"outside\", \"bo\", 2]")
            text_all = " ".join(str(e[3]).lower() for e in evs if len(e) > 3 and e[2] == "say")
            if climbs and "cửa sổ" in (text_all + " " + json.dumps(self.d.get("meaning", {}), ensure_ascii=False).lower()) \
                    and not sofa_win:
                out.append(f"{where}: someone climbs to look out of the window, but the window is far from the "
                           f"sofa; add \"window\": \"sofa\" to the scene")
        return out

    def story_audit(self):
        """Never repeat a story (Liam, 15 Dec 2026). episodes/STORIES.tsv lists every episode's topic (the
        parent's worry) and shape (the plot/joke engine). A topic may be used once; a shape may not come back in
        the same series within 10 episodes (series-wide shapes are exempt)."""
        import re
        path = Path(__file__).resolve().parent.parent / "episodes" / "STORIES.tsv"
        eid = self.d.get("id", "")
        if not path.exists():
            return []
        rows = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                parts = line.split("\t")
                if len(parts) >= 3:
                    rows[parts[0].strip()] = (parts[1].strip(), parts[2].strip())
        for f in sorted(path.parent.glob("*.json")):   # newer episodes carry "story": {"topic", "shape"}
            try:
                st = json.loads(f.read_text(encoding="utf-8")).get("story")
            except Exception:
                continue
            if isinstance(st, dict) and st.get("topic") and st.get("shape"):
                rows[f.stem] = (str(st["topic"]).strip(), str(st["shape"]).strip())
        st = self.d.get("story")
        if isinstance(st, dict) and st.get("topic") and st.get("shape"):
            rows[eid] = (str(st["topic"]).strip(), str(st["shape"]).strip())
        if eid not in rows:
            return [f"story: no \"story\" block. Read episodes/STORIES.tsv and the \"story\" of every episode, check "
                    "your story is new, then add \"story\": {\"topic\": the parent's worry, \"shape\": the plot/joke "
                    "engine}"]
        topic, shape = rows[eid]
        out = []
        for oid, (t, sh) in rows.items():
            if oid != eid and t == topic:
                out.append(f"story: topic \"{topic}\" is already told in {oid}; pick another story")
        num = re.match(r"([a-z]+)(\d+)", eid)
        if num and shape not in SERIES_SHAPES:
            for oid, (t, sh) in rows.items():
                m = re.match(r"([a-z]+)(\d+)", oid)
                if (oid != eid and sh == shape and m and m.group(1) == num.group(1)
                        and abs(int(m.group(2)) - int(num.group(2))) <= 10):
                    out.append(f"story: shape \"{shape}\" was used by {oid} (within 10 episodes); "
                               "change the plot engine, not just the situation")
        return out

    def lively_audit(self):
        """Funny episodes need atmosphere (Liam, 15 Dec 2026: fn17-fn23 had grown into long talks with people
        standing still). Counts movement, sounds and laughs, and the longest stretch where nothing moves."""
        if self.series != "funny":
            return []
        out, moves, sfx, laughs, total = [], 0, 0, 0, 0.0
        for si, sc in enumerate(self.scenes):
            length = float(sc.get("length", 0))
            total += length
            beats = [0.0]
            for ev in sc.get("events", []):
                if len(ev) < 3:
                    continue
                verb = ev[2]
                if verb in MOVES:
                    moves += 1
                    beats.append(float(ev[0]))
                if ev[1] == "sfx":
                    sfx += 1
                    beats.append(float(ev[0]))
                if (ev[1] == "fx" and verb != "title") or ev[1] == "camera" or verb == "face":
                    beats.append(float(ev[0]))
                if verb == "laugh":
                    laughs += 1
                if verb == "set" and len(ev) > 3 and isinstance(ev[3], dict) and "pose" in ev[3]:
                    beats.append(float(ev[0]))
            beats = sorted(beats) + [length]
            gap = max((b - a for a, b in zip(beats, beats[1:])), default=0)
            if gap > LIVELY_MAX_STILL:
                out.append(f"lively: scene {si + 1} has {gap:.0f}s where nobody moves (max {LIVELY_MAX_STILL:g}s); "
                           "add a real action: Nóc reacts, someone walks over, a gesture, a sound")
        if total and moves / total * 60 < LIVELY_MOVES_PER_MIN:
            out.append(f"lively: {moves / total * 60:.1f} movements a minute (need {LIVELY_MOVES_PER_MIN}); "
                       "funny episodes are acted, not only talked")
        if sfx < 2:
            out.append("lively: fewer than 2 sound effects; add sounds the action makes (boing, whoosh, pop…)")
        if laughs < 1:
            out.append("lively: nobody laughs; a funny episode needs at least one real laugh")
        return out

    def spoken(self):
        """Spoken lines in story order: [(scene_no, who, text)]."""
        out = []
        for si, sc in enumerate(self.scenes):
            evs = [e for e in sc.get("events", []) if len(e) >= 4 and e[2] == "say" and e[1] in ACTORS]
            for e in sorted(evs, key=lambda e: e[0]):
                out.append((si + 1, e[1], str(e[3])))
        return out

    def meaning_audit(self):
        """Meaning, not only pictures (Liam, 12 Dec 2026). Every episode carries a "meaning" block that quotes
        its own lines; this checks that those lines are really in the script, said by the right person, in the
        right order. It can't judge whether a reason is TRUE (the second reader does that), but it stops a
        script that has no reason, no push-back from Mía, or an adult who never owns their part."""
        import re
        m = self.d.get("meaning")
        if not isinstance(m, dict):
            return ["meaning: no \"meaning\" block. Add worry, mia_does, why_line, pushback_line, answer_line, "
                    "adult_caused, parent_takeaway (see episodes/README.md, step 3)"]
        out = []
        for k in MEANING_TEXT:
            if not str(m.get(k, "")).strip():
                out.append(f"meaning: \"{k}\" is missing or empty")
        if not isinstance(m.get("adult_caused"), bool):
            out.append("meaning: \"adult_caused\" must be true or false (did an adult start or model the "
                       "thing Mía gets wrong? e.g. asked her to hide something, lied, laughed, used the phone)")
        lines = self.spoken()

        def norm(t):
            return re.sub(r"[\s.,!?…:;\"'“”]+", " ", str(t).lower()).strip()

        def find(key, who):
            q = norm(m.get(key, ""))
            if not q:
                return None
            hits = [(i, sn, w) for i, (sn, w, text) in enumerate(lines) if q in norm(text)]
            for i, sn, w in hits:      # the same words may be said by several people: take the right speaker
                if w in who:
                    return i
            if hits:
                i, sn, w = hits[0]
                out.append(f"meaning: {key} \"{m[key]}\" is said by {w} (scene {sn}); "
                           f"it must be said by {' / '.join(who)}")
                return i
            out.append(f"meaning: {key} \"{m[key]}\" is not a line in the script (quote the spoken words exactly)")
            return None

        why = find("why_line", ADULTS)
        push = find("pushback_line", ("mia",))
        ans = find("answer_line", ADULTS)
        if push is not None and ans is not None and ans <= push:
            out.append("meaning: answer_line comes before pushback_line; the parent must answer Mía's objection "
                       "after she says it")
        if why is not None and why == len(lines) - 1 and self.series != "bo-hay-me":
            out.append("meaning: why_line is the very last line; let the meaning land, then show Mía using it")
        secret_rx = r"đừng (nói|kể)( cho)? (mẹ|bố|ba|má)|hông cho (mẹ|bố) biết|giấu (mẹ|bố)"
        hide = [(sn, w, t) for sn, w, t in lines if w in ADULTS and re.search(secret_rx, t.lower())]
        if hide and m.get("adult_caused") is False:
            sn, w, t = hide[0]
            out.append(f"meaning: {w} says \"{t}\" (scene {sn}), so an adult asked Mía to keep something from a "
                       "parent; set adult_caused true and add adult_owns_line")
        if m.get("adult_caused") is True:
            find("adult_owns_line", ADULTS)
        # Mía must use the lesson herself after the answer (Liam, 15 Dec: bm18 gave the reason to Bố, not to
        # Mía, and ended on "Em cũng hông biết" + a Nóc gag, so the child never showed she understood)
        if not str(m.get("mia_uses_line", "")).strip():
            out.append("meaning: \"mia_uses_line\" is missing: quote the line where Mía uses what she learned, "
                       "after the answer (often the one repeatable line)")
        else:
            use = find("mia_uses_line", ("mia",))
            if use is not None and ans is not None and use <= ans:
                out.append("meaning: mia_uses_line comes before answer_line; show Mía using the lesson after "
                           "the parent answers her")
        # no punt endings: adults ending on "we don't know" leaves the viewer and Mía with no reason
        for sn, w, t in lines[-4:]:
            if w in ADULTS and re.search(r"(hông|không|chả|chẳng) biết", t.lower()):
                out.append(f"meaning: {w} says \"{t}\" (scene {sn}) near the end; don't end on the adults not "
                           "knowing. Bố hay Mẹ? can leave the choice to viewers, but Mía still gets a real reason "
                           "and the ending shows what she learned")
        # show the fix more than the mistake (Cingel et al. 2019: long bad behaviour + short fix = kids copy it)
        bad = [str(b).lower() for b in m.get("bad_behavior", [])] + BAD_WORDS
        for b in bad:
            n = sum(1 for _, w, t in lines if w == "mia" and b in t.lower())
            if n > 2:
                out.append(f"meaning: Mía says \"{b}\" {n} times; show the bad behaviour at most twice")
        return out

    def check(self, with_voice=True):
        """Return (errors, warnings). Fills timings when with_voice."""
        err, warn = [], []
        d = self.d
        for k in ("id", "series", "title", "caption", "scenes"):
            if k not in d:
                err.append(f"missing '{k}'")
        if self.series not in SERIES:
            err.append(f"series must be one of {list(SERIES)}")
        if self.length > MAX_LENGTH:
            err.append(f"total length {self.length:.1f}s is over {MAX_LENGTH}s "
                       "(YouTube only treats videos up to 3 min as Shorts)")
        elif self.length < 15:
            warn.append(f"total length {self.length:.1f}s is very short; is the story complete?")
        for where, o in self.outfits_used():
            if o is not None and o not in O.WARDROBE:
                err.append(f"{where}: outfit '{o}' unknown ({sorted(O.WARDROBE)}, or null for everyday clothes)")
        if self.birthday is not None and self.birthday not in ACTORS:
            err.append(f"birthday must be one of {ACTORS}")
        if (self.birthday is None) == (O.BIRTHDAY in [o for _, o in self.outfits_used()]):
            err.append(f"\"birthday\": \"<who>\" and outfit \"{O.BIRTHDAY}\" go together: add the missing one")
        for si, sc in enumerate(self.scenes):
            where = f"scene {si + 1}"
            if sc.get("set") not in SETS:
                err.append(f"{where}: set must be one of {SETS}")
            if "food" in sc and (sc.get("set") != "dining" or sc["food"] not in ("dinner", "fruit")):
                err.append(f"{where}: food (on the dining table) must be \"dinner\" or \"fruit\"")
            toys = sc.get("toys", [])
            for k, ty in enumerate(toys):
                name = ty.get("item") if isinstance(ty, dict) else ty
                if name not in C.FLOOR_TOYS:
                    err.append(f"{where}: toy {k} '{name}' unknown ({list(C.FLOOR_TOYS)})")
            if sc.get("window", "left") not in ("left", "sofa"):
                err.append(f"{where}: window must be \"left\" or \"sofa\"")
            if sc.get("window") == "sofa" and sc.get("set") not in CLIMB_SETS:
                err.append(f"{where}: window \"sofa\" only works in {CLIMB_SETS}")
            if toys and sc.get("set") in ("bathroom", "tooth"):
                err.append(f"{where}: floor toys only work in sets with a floor (not {sc.get('set')})")
            call = sc.get("call", [])
            if call and (not isinstance(call, list) or len(call) > 2 or any(c not in sc.get("cast", {}) for c in call)):
                err.append(f"{where}: \"call\" is a list of one or two people from the cast (the ones at our end)")
            elif call:
                if sc.get("set") in ("tooth", "bathroom", "dining"):
                    err.append(f"{where}: a video call doesn't work in the {sc.get('set')} set")
                if any(sc["cast"][c].get("visible", True) for c in call):
                    err.append(f"{where}: people in \"call\" need \"visible\": false (they are in the small picture)")
            if (sc.get("front_door") or "bike" in sc) and sc.get("set") not in F.DOOR_SETS:
                err.append(f"{where}: \"front_door\" and \"bike\" only work in {F.DOOR_SETS}")
            tree = sc.get("tree")
            if tree is not None and sc.get("set") not in ("living", "living_door"):
                err.append(f"{where}: the Christmas tree only works in living / living_door")
            for a, st in sc.get("cast", {}).items():
                if a not in ACTORS:
                    err.append(f"{where}: unknown actor '{a}'")
                    continue
                for k, v in st.items():
                    if k == "pose" and v not in POSES:
                        err.append(f"{where}: {a} pose '{v}' unknown ({sorted(POSES)})")
                    if k == "hold" and v and v not in ITEMS:
                        err.append(f"{where}: {a} item '{v}' unknown ({sorted(ITEMS)})")
                    if k == "eyes" and v not in EYES:
                        err.append(f"{where}: {a} eyes '{v}' unknown ({sorted(EYES)})")
                    if k == "mood" and v not in MOODS:
                        err.append(f"{where}: {a} mood '{v}' unknown ({sorted(MOODS)})")
            for a, moods in [(a, [st.get("mood")]) for a, st in sc.get("cast", {}).items()] + [
                    (e[1], [e[3].get("mood")]) for e in sc.get("events", []) if len(e) > 3 and isinstance(e[3], dict)]:
                if "angry" in moods and a not in KIDS:
                    err.append(f"{where}: mood 'angry' is only drawn for children, not {a}")
            err += [f"{where}: {m}" for m in P.errors(sc, ACTORS)]
            for ev in sc.get("events", []):
                if not isinstance(ev, list) or len(ev) < 3:
                    err.append(f"{where}: bad event {ev}")
                    continue
                t, who, verb = ev[0], ev[1], ev[2]
                if not isinstance(t, (int, float)) or t < 0 or t > sc["length"]:
                    err.append(f"{where}: event time {t} outside 0..{sc['length']}: {ev}")
                if who in ACTORS:
                    if who not in sc.get("cast", {}):
                        err.append(f"{where}: {who} is used but not in this scene's cast")
                    if verb not in VERBS:
                        err.append(f"{where}: unknown verb '{verb}' ({sorted(VERBS)})")
                    if verb == "say" and (len(ev) < 5 or not ev[3] or not ev[4]):
                        err.append(f"{where}: say needs Vietnamese and English text: {ev}")
                    if verb == "set" and (len(ev) < 4 or not isinstance(ev[3], dict)):
                        err.append(f"{where}: set needs an object: {ev}")
                    if verb == "climb" and (len(ev) < 4 or ev[3] not in ("sofa", "down")):
                        err.append(f"{where}: climb needs \"sofa\" or \"down\": {ev}")
                    elif verb == "climb" and sc.get("set") not in CLIMB_SETS:
                        err.append(f"{where}: climb needs a sofa (set {' or '.join(CLIMB_SETS)}): {ev}")
                    if verb in ("walk", "run", "tiptoe", "enter", "exit") and len(ev) < 5:
                        err.append(f"{where}: {verb} needs x and duration: {ev}")
                elif who == "fx":
                    if verb not in FX:
                        err.append(f"{where}: unknown fx '{verb}' ({sorted(FX)})")
                    if verb == "think" and (len(ev) < 5 or ev[4] not in C.FLOOR_TOYS):
                        err.append(f"{where}: think needs an actor and a thing ({list(C.FLOOR_TOYS)}): {ev}")
                    elif verb in ("countdown", "fireworks") and (
                            sc.get("set") != K.SET or len(ev) < 4 or not isinstance(ev[3], (int, float))):
                        err.append(f"{where}: {verb} needs set \"{K.SET}\" and a number: {ev}")
                    elif verb == "outside" and sc.get("window") != "sofa":
                        err.append(f"{where}: fx outside is seen through the sofa window; add \"window\": \"sofa\"")
                elif who == "tree":
                    if tree is None:
                        err.append(f"{where}: 'tree' event but the scene has no \"tree\"")
                    elif verb not in TREE_VERBS:
                        err.append(f"{where}: unknown tree verb '{verb}' ({sorted(TREE_VERBS)})")
                    elif verb in ("hang", "drop", "take") and not (
                            len(ev) > 3 and isinstance(ev[3], int) and 0 <= ev[3] < len(tree.get("balls", []))):
                        err.append(f"{where}: tree {verb} needs an ornament number "
                                   f"0..{len(tree.get('balls', [])) - 1}: {ev}")
                elif who == "door":
                    if not sc.get("front_door"):
                        err.append(f"{where}: 'door' event but the scene has no \"front_door\"")
                    elif verb not in ("open", "close"):
                        err.append(f"{where}: door supports open and close: {ev}")
                elif who == "puzzle":
                    pass          # checked by puzzle.errors
                elif who == "sfx":
                    if verb not in SFX_NAMES:
                        err.append(f"{where}: unknown sfx '{verb}' ({sorted(SFX_NAMES)})")
                elif who == "tooth":
                    if sc.get("set") != "tooth":
                        err.append(f"{where}: 'tooth' events only work in the tooth set")
                    if verb not in ("set", "brush"):
                        err.append(f"{where}: tooth supports set and brush")
                    if verb == "set" and isinstance(ev[3], dict) and ev[3].get("mood", "happy") not in TOOTH_MOODS:
                        err.append(f"{where}: tooth mood must be one of {sorted(TOOTH_MOODS)}")
                elif who == "toys":
                    if verb not in ("tidy", "mess", "roll", "take"):
                        err.append(f"{where}: toys supports tidy, mess, roll and take: {ev}")
                    elif verb == "roll" and (len(ev) < 6 or not isinstance(ev[3], int)):
                        err.append(f"{where}: roll needs one toy number, x and seconds: {ev}")
                    elif not toys:
                        err.append(f"{where}: 'toys' event but the scene has no \"toys\" list")
                    else:
                        idx = ev[3] if len(ev) > 3 else "all"
                        idx = list(range(len(toys))) if idx == "all" else (idx if isinstance(idx, list) else [idx])
                        if any(not isinstance(i, int) or not 0 <= i < len(toys) for i in idx):
                            err.append(f"{where}: toy number must be 0..{len(toys) - 1} or \"all\": {ev}")
                    if verb == "tidy" and "toybox" not in sc:
                        warn.append(f"{where}: toys tidy with no \"toybox\": toys just pop away")
                elif who == "camera":
                    if verb != "zoom":
                        err.append(f"{where}: camera only supports zoom")
                else:
                    err.append(f"{where}: unknown subject '{who}' (actor, fx, sfx, toys, tree, door, puzzle or camera)")
        warn += self.layout_warnings()
        if err or not with_voice:
            return err, warn
        # voice timings. Real voice lengths differ a little between voice engines, so instead of
        # failing, push later events back when a line would run into the next one.
        self.lines.clear()
        audio_of = {}
        for si, sc in enumerate(self.scenes):
            says = sorted([e for e in sc.get("events", []) if len(e) > 2 and e[2] == "say"], key=lambda e: e[0])
            for i, e in enumerate(says):
                audio = voice.speak(e[1], e[5] if len(e) > 5 else e[3])
                audio_of[id(e)] = audio
                dur = len(audio) / SR
                end_local = e[0] + dur
                if i + 1 < len(says) and end_local > says[i + 1][0] - 0.15:
                    delta = round(end_local + 0.15 - says[i + 1][0], 2)
                    t_next = says[i + 1][0]
                    for ev in sc.get("events", []):
                        if ev[0] >= t_next and ev is not e:
                            ev[0] = round(ev[0] + delta, 2)
                    sc["length"] = round(float(sc["length"]) + delta, 2)
                    warn.append(f"scene {si + 1}: '{e[3]}' is {dur:.1f}s long; later events moved {delta:.2f}s")
                if end_local + 0.3 > float(sc["length"]):
                    sc["length"] = round(end_local + 0.3, 2)
        warn += self.close_gaps(audio_of)
        warn += self.trim_tails(audio_of)
        t = 0.0
        self.starts = []
        for sc in self.scenes:
            self.starts.append(t)
            t += float(sc["length"])
        self.body, self.length = t, t + END_CARD
        for si, sc in enumerate(self.scenes):
            for e in sc.get("events", []):
                if len(e) > 2 and e[2] == "say":
                    self.lines.append((self.starts[si] + e[0], e[1], e[3], e[4], audio_of[id(e)]))
        self.lines.sort(key=lambda x: x[0])
        self.laughs = []
        for si, sc in enumerate(self.scenes):
            for e in sc.get("events", []):
                if len(e) > 2 and e[2] == "laugh" and e[1] in ACTORS:
                    audio = voice.laugh(e[1], e[4] if len(e) > 4 else None)
                    if audio is not None:
                        self.laughs.append((self.starts[si] + e[0], e[1], "", "", audio))
        return err, warn


# ------------------------------------------------------------------ actor state
class Actor:
    def __init__(self, name, start, set_name):
        self.name = name
        self.s = dict(x=540, face=1, pose="stand", eyes="sleepy" if name == "bo" else "open", mood="smile",
                      hold=None, brow=0.0, sweat=False, crown=False, chin=0.0, lie=0.0, point=False,
                      visible=True, dy=0.0, teeth=False, sit=False, inbed=False)
        self.s.update(start)
        self.set_name = set_name
        self.events = []

    def state(self, t):
        s = dict(self.s)
        s.update(move=None, shake=0.0, step=0.0, jump=0.0, brushing=False, talk=0.0, eating=False, sleeping=False,
                 laughing=False)
        can_bed = self.set_name in BEDS and self.name != "noc"
        bed = 1.0 if (s["inbed"] and can_bed) else 0.0
        hug, hug_t = (1.0 if s["pose"] == "hug" else 0.0), 0.0     # hug strength, and when it last changed

        def hug_to(at, on):    # strength at time `at`, on its way to on / off since hug_t
            step = (at - hug_t) / HUG_EASE
            return min(1.0, hug + step) if on else max(0.0, hug - step)
        for ev in self.events:
            et, verb, args = ev[0], ev[2], ev[3:]
            if et > t:
                break
            if verb in ("walk", "run", "tiptoe", "enter", "exit"):
                x1, dur = float(args[0]), float(args[1])
                hug, hug_t = hug_to(et, s["pose"] == "hug"), et    # nobody hugs while walking
                if s["pose"] == "hug":
                    end = min(t, et + dur)
                    hug, hug_t = hug_to(end, False), end
                x0 = s["x"]
                u = seg(t, et, et + dur)
                if x1 != x0:
                    s["face"] = 1 if x1 > x0 else -1
                s["x"] = lerp(x0, x1, ease(u) if verb == "tiptoe" else u)
                if u < 1:
                    speed = {"run": 18, "walk": 11, "tiptoe": 8, "enter": 11, "exit": 11}[verb]
                    s["step"] = t * speed
                    s["move"] = verb
                if verb == "enter":
                    s["visible"] = True
                if verb == "exit" and u >= 1:
                    s["visible"] = False
            elif verb == "face":
                s["face"] = 1 if args[0] in (1, "right") else -1
            elif verb == "set":
                if "inbed" in args[0] and can_bed:   # get into / out of bed smoothly
                    b0, b1 = bed, 1.0 if args[0]["inbed"] else 0.0
                    bed = lerp(b0, b1, ease(seg(t, et, et + BED_EASE)))
                if args[0].get("pose", s["pose"]) != s["pose"]:
                    hug, hug_t = hug_to(et, s["pose"] == "hug"), et
                dy0 = s["dy"]
                s.update(args[0])
                if "dy" in args[0] and self.name in KIDS + ("noc",):     # picked up / put down, not teleported
                    s["dy"] = lerp(dy0, float(args[0]["dy"]), ease(seg(t, et, et + HUG_EASE)))
            elif verb == "shake":
                if t < et + float(args[0] if args else 0.6):
                    s["shake"] = math.sin((t - et) * 28) * 0.18
            elif verb == "jump":
                dur = float(args[0]) if args else 0.5
                if t < et + dur:
                    s["jump"] = math.sin(seg(t, et, et + dur) * math.pi) * 90
            elif verb == "laugh":
                if t < et + (float(args[0]) if args else LAUGH_S):
                    s["laughing"] = True
            elif verb == "climb":
                # [t, who, "climb", "sofa" | "down", (seconds)]: really stand on the sofa seat, with a little hop
                dur = float(args[1]) if len(args) > 1 else CLIMB_S
                u = seg(t, et, et + dur)
                up = args[0] != "down"
                x0, dy0 = s["x"], s["dy"]
                if up:
                    x1 = min(max(x0, C.SOFA_X[0]), C.SOFA_X[1])
                    dy1 = C.SOFA_SEAT_Y - FLOOR.get(self.set_name, 1700) - ACTOR_DY[self.name]
                else:
                    x1, dy1 = x0, 0.0
                s["x"] = lerp(x0, x1, ease(u))
                s["dy"] = lerp(dy0, dy1, ease(u))
                if u < 1:
                    s["jump"] = math.sin(u * math.pi) * 60
                    s["pose"] = "armsup" if up else s["pose"]
                s["on"] = "sofa" if up else None
            elif verb == "fall":
                s["lie"] = ease(seg(t, et, et + 0.5)) * (1 if self.name != "noc" else 0.3)
                s["sweat"] = True
                if s.get("on"):     # falling off the sofa: drop to the floor first
                    s["dy"] = lerp(s["dy"], 0.0, ease(seg(t, et, et + 0.35)))
                    if t >= et + 0.35:
                        s["on"] = None
            elif verb == "getup":
                s["lie"] = s["lie"] * (1 - ease(seg(t, et, et + 0.5)))
            elif verb == "brush":
                if t < et + float(args[0] if args else 3):
                    s["brushing"] = True
            elif verb == "eat":
                if t < et + float(args[0] if args else 3):
                    s["eating"] = True
            elif verb == "sleep":
                dur = float(args[0] if args else 3)
                if t < et + dur:
                    s["sleeping"] = True
                if can_bed and dur >= SLEEP_MIN and not s["inbed"]:
                    u_in = 1.0 if et < 0.05 else ease(seg(t, et, et + BED_EASE))
                    u_out = 1 - ease(seg(t, et + dur, et + dur + BED_EASE))
                    bed = max(bed, min(u_in, u_out))
            elif verb == "point":
                s["point"] = t < et + float(args[0] if args else 2)
            elif verb == "wave":
                if s["pose"] == "hug":      # lets go to wave
                    hug, hug_t = hug_to(et, True), et
                    end = min(t, et + float(args[0] if args else 1.5))
                    hug, hug_t = hug_to(end, False), end
                if t < et + float(args[0] if args else 1.5):
                    s["pose"] = "wave"
                    s["wave_t"] = t - et
            elif verb == "hide":
                s["visible"] = False
            elif verb == "show":
                s["visible"] = True
        s["bed"] = bed if s["visible"] else 0.0
        busy = s["lie"] or s["bed"] or s["eating"] or s["brushing"] or s["point"] or not s["visible"] or self.name == "noc"
        s["hug"] = 0.0 if busy else ease(hug_to(t, s["pose"] == "hug" and not s["move"]))
        return s


# ------------------------------------------------------------------ drawing helpers
def font(cr, size, bold=True):
    cr.select_font_face("Be Vietnam Pro", cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)


TIP_TEXT_W = 760   # widest a tip-card line may be (the box is 840 px wide)


def fit_size(cr, txt, size, max_w, bold=True):
    """Font size for txt: `size`, or smaller so the line is at most max_w px wide."""
    font(cr, size, bold)
    w = cr.text_extents(txt).width
    return size if w <= max_w else size * max_w / w


def center_text(cr, txt, cx, y, size, col=C.OUT, bold=True, outline=None):
    font(cr, size, bold)
    e = cr.text_extents(txt)
    cr.move_to(cx - e.width / 2 - e.x_bearing, y)
    if outline:
        cr.text_path(txt)
        cr.set_source_rgb(*outline)
        cr.set_line_width(size * 0.18)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.stroke_preserve()
        cr.set_source_rgb(*col)
        cr.fill()
    else:
        cr.set_source_rgb(*col)
        cr.show_text(txt)
    cr.new_path()


def wrap(cr, txt, size, maxw, bold=True):
    font(cr, size, bold)
    out, cur = [], ""
    for w_ in txt.split():
        test = (cur + " " + w_).strip()
        if cr.text_extents(test).width > maxw and cur:
            out.append(cur)
            cur = w_
        else:
            cur = test
    out.append(cur)
    return out


def sparkle(cr, x, y, r, a=1.0):
    cr.move_to(x, y - r)
    for k in range(4):
        ang = k * math.pi / 2
        cr.curve_to(x + math.sin(ang) * r * 0.15, y - math.cos(ang) * r * 0.15,
                    x + math.sin(ang + math.pi / 2) * r * 0.15, y - math.cos(ang + math.pi / 2) * r * 0.15,
                    x + math.sin(ang + math.pi / 2) * r, y - math.cos(ang + math.pi / 2) * r)
    cr.set_source_rgba(1, 0.92, 0.4, a)
    cr.fill_preserve()
    cr.set_source_rgba(0.9, 0.6, 0.1, a)
    cr.set_line_width(3)
    cr.stroke()


def heart(cr, x, y, r, a=1.0):
    cr.move_to(x, y + r * 0.9)
    cr.curve_to(x - r * 1.6, y - r * 0.2, x - r * 0.6, y - r * 1.3, x, y - r * 0.4)
    cr.curve_to(x + r * 0.6, y - r * 1.3, x + r * 1.6, y - r * 0.2, x, y + r * 0.9)
    cr.set_source_rgba(1, 0.4, 0.55, a)
    cr.fill_preserve()
    cr.set_source_rgba(0.7, 0.15, 0.3, a)
    cr.set_line_width(3)
    cr.stroke()


def bubbles(cr, t, x0, y0, seed, n=9):
    rng = np.random.default_rng(seed)
    for i in range(n):
        ph = rng.uniform(0, 3)
        u = ((t + ph) % 2.2) / 2.2
        x = x0 + rng.uniform(-90, 90) + math.sin(t * 2 + i) * 15
        y = y0 - u * 380
        r = rng.uniform(10, 26) * (0.5 + u * 0.6)
        cr.arc(x, y, r, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.75 * (1 - u))
        cr.fill_preserve()
        cr.set_source_rgba(0.5, 0.75, 0.9, 0.7 * (1 - u))
        cr.set_line_width(3)
        cr.stroke()


# ------------------------------------------------------------------ renderer
class Renderer:
    def __init__(self, ep: Episode):
        self.ep = ep
        self.bg = {}
        self.env = []   # (start, who, envelope)
        for st, who, vn, en, audio in ep.lines + ep.laughs:
            hop = SR // FPS
            r = np.array([np.sqrt((audio[i:i + hop] ** 2).mean()) for i in range(0, len(audio), hop)])
            self.env.append((st, who, np.clip(r / (r.max() + 1e-6) * 1.4, 0, 1)))
        self.scenes = []
        for si, sc in enumerate(ep.scenes):
            actors = {}
            for name, start in sc.get("cast", {}).items():
                a = Actor(name, {"outfit": O.default_for(name, sc.get("outfit", ep.outfit), ep.birthday), **start}, sc["set"])
                a.events = sorted([e for e in sc.get("events", []) if e[1] == name], key=lambda e: e[0])
                actors[name] = a
            order = list(sc.get("cast", {}).keys())
            other = sorted([e for e in sc.get("events", []) if e[1] in ("fx", "camera", "toys", "tree", "puzzle", "door")], key=lambda e: e[0])
            self.scenes.append((sc, actors, order, other))

    # -------------------------------------------------------------- tooth close-up
    def tooth_state(self, sc, t):
        st = dict(mood="happy", germs=0, cavity=0.0, food=False, shine=False)
        born = []        # appear time of each germ
        gone = {}        # germ index -> time it is brushed off
        cav_from, cav_to, cav_t = 0.0, 0.0, 0.0
        for e in sorted([e for e in sc.get("events", []) if e[1] == "tooth"], key=lambda e: e[0]):
            if e[0] > t:
                break
            if e[2] == "set":
                d = e[3]
                if "germs" in d:
                    n = int(d["germs"])
                    before = len(born)
                    for k in range(before, n):
                        born.append(e[0] + 0.18 * (k - before))
                    if n < len(born):
                        for i in range(n, len(born)):
                            gone.setdefault(i, e[0])
                if "cavity" in d:
                    cav_from, cav_to, cav_t = st["cavity"], float(d["cavity"]), e[0]
                for k in ("mood", "food", "shine"):
                    if k in d:
                        st[k] = d[k]
            elif e[2] == "brush":
                dur = float(e[3]) if len(e) > 3 else 3
                alive = [i for i in range(len(born)) if i not in gone]
                for j, i in enumerate(alive):
                    gone[i] = e[0] + dur * (j + 1) / (len(alive) + 1)
                st["brush"] = (e[0], dur)
        st["cavity"] = lerp(cav_from, cav_to, ease(seg(t, cav_t, cav_t + 1.5)))
        st["born"], st["gone"] = born, gone
        return st

    def draw_tooth(self, cr, sc, t):
        st = self.tooth_state(sc, t)
        C.big_tooth(cr, t, st["mood"], st["cavity"], st["food"], st["shine"])
        for i, b in enumerate(st["born"]):
            if t < b:
                continue
            x, y = C.GERM_POS[i % len(C.GERM_POS)]
            grow = ease(seg(t, b, b + 0.3))
            if grow <= 1e-3:          # not visible yet (size 0 would crash cairo's scale)
                continue
            a, dx, dy = 1.0, 0, 0
            if i in st["gone"] and t >= st["gone"][i]:
                u = seg(t, st["gone"][i], st["gone"][i] + 0.6)
                a, dx, dy = 1 - u, (1 if x > 540 else -1) * 500 * u, -300 * u
                if u >= 1:
                    continue
            C.germ(cr, x + dx, y + dy, 1.1 * grow, t, i, a)
        if "brush" in st:
            b0, dur = st["brush"]
            if b0 <= t < b0 + dur:
                x = 540 + math.sin((t - b0) * 9) * 230
                cr.save()
                cr.translate(x, 620)
                cr.rotate(math.pi / 2)
                C.rrect(cr, -40, -700, 80, 560, 30)
                C.shape(cr, C.hexc("#FF8FB8"), 8)
                C.rrect(cr, -70, -140, 140, 200, 20)
                C.shape(cr, (1, 1, 1), 8)
                for k in range(6):
                    C.line(cr, [(-70, -110 + k * 32), (-130, -110 + k * 32)], 10, C.hexc("#9ED8FF"))
                cr.restore()
                bubbles(cr, t, 540, 900, 11, 14)

    # -------------------------------------------------------------- floor toys
    @staticmethod
    def toy_list(sc):
        out = []
        toys = sc.get("toys", [])
        for k, ty in enumerate(toys):
            d = ty if isinstance(ty, dict) else {"item": ty}
            x = d.get("x", 200 + k * (680 / max(1, len(toys) - 1)) if len(toys) > 1 else 540)
            out.append(dict(item=d["item"], x=float(x), y=TOY_Y + float(d.get("dy", 0)),
                            ang=float(d.get("tilt", 0)) * math.pi / 180, out=bool(d.get("hidden", False))))
        return out

    def toy_states(self, sc, other, t):
        """Each toy: (x, y, scale, angle, alpha) or None when it is put away."""
        toys = self.toy_list(sc)
        box = sc.get("toybox")
        bx, by = (float(box), TOY_Y + 20) if box is not None else (None, None)
        plan = [[] for _ in toys]            # per toy: (time, "tidy"/"mess")
        for e in other:
            if e[1] != "toys":
                continue
            if e[2] == "roll":
                plan[e[3]].append((e[0], ("roll", float(e[4]), float(e[5]))))
                continue
            idx = e[3] if len(e) > 3 else "all"
            idx = list(range(len(toys))) if idx == "all" else (idx if isinstance(idx, list) else [idx])
            gap = float(e[4]) if len(e) > 4 else 0.25
            for n, i in enumerate(idx):
                plan[i].append((e[0] + n * gap, e[2]))
        res = []
        for ty, p in zip(toys, plan):
            st = (ty["x"], ty["y"], 1.0, ty["ang"], 1.0)
            gone = ty["out"]
            for et, verb in p:
                if et > t:
                    break
                if isinstance(verb, tuple):   # roll along the floor
                    _, x1, dur = verb
                    u = seg(t, et, et + dur)
                    x = lerp(st[0], x1, 1 - (1 - u) ** 2)
                    st = (x, st[1], st[2], st[3] + (x - st[0]) / 40, st[4])
                    continue
                if verb == "take":     # someone picked it up: it is in their hand now
                    gone = True
                    continue
                if verb == "tidy":
                    u = seg(t, et, et + TOY_FLY)
                    if u >= 1:
                        gone = True
                        continue
                    if bx is None:   # no box: shrink away
                        st = (ty["x"], ty["y"], 1 - u, ty["ang"], 1 - u)
                    else:            # hop up and into the box
                        x = lerp(ty["x"], bx, u)
                        y = lerp(ty["y"], by - 60, u) - math.sin(u * math.pi) * 260
                        st = (x, y, 1 - 0.35 * u, ty["ang"] + u * 2 * math.pi, 1.0)
                else:                # mess: pops back onto the floor
                    gone = False
                    u = seg(t, et, et + 0.3)
                    k = 1 + 0.25 * math.sin(u * math.pi)
                    st = (ty["x"], ty["y"] - math.sin(u * math.pi) * 60, min(1, u * 1.5) * k, ty["ang"], 1.0)
            res.append((ty["item"], None if gone else st))
        return res

    def draw_toys(self, cr, sc, other, t):
        if not sc.get("toys") and sc.get("toybox") is None:
            return
        box = sc.get("toybox")
        if box is not None:
            C.toybox(cr, float(box), TOY_Y + 20, front=False)
        for name, st in self.toy_states(sc, other, t):
            if st is None:
                continue
            x, y, s, ang, a = st
            if s <= 0.02:
                continue
            cr.push_group()
            C.floor_toy(cr, name, x, y, s * 1.2, ang)
            cr.pop_group_to_source()
            cr.paint_with_alpha(a)
        if box is not None:
            C.toybox(cr, float(box), TOY_Y + 20, front=True)

    # -------------------------------------------------------------- front door
    @staticmethod
    def door_state(sc, other, t):
        """0 = shut, 1 = open. "front_door": true starts shut, "open" starts open."""
        u = 1.0 if sc.get("front_door") == "open" else 0.0
        for e in other:
            if e[1] == "door" and t >= e[0]:
                u = lerp(u, 1.0 if e[2] == "open" else 0.0, ease(seg(t, e[0], e[0] + DOOR_S)))
        return u

    # -------------------------------------------------------------- Christmas tree
    @staticmethod
    def tree_state(sc, other, t):
        """The tree's lights / star / wobble, and each ornament: "tree", "hidden", or the time it fell."""
        tr = sc["tree"]
        st = dict(lights=1.0 if tr.get("lights") else 0.0, star=1.0 if tr.get("star") else 0.0, tilt=0.0,
                  balls=["hidden" if b.get("hidden") else "tree" for b in tr.get("balls", [])])
        for e in other:
            if e[1] != "tree":
                continue
            if e[0] > t:
                break
            if e[2] == "hang":
                st["balls"][e[3]] = "tree"
            elif e[2] == "drop":
                st["balls"][e[3]] = e[0]
            elif e[2] == "take":
                st["balls"][e[3]] = "hidden"
            elif e[2] in ("star", "lights"):
                st[e[2]] = ease(seg(t, e[0], e[0] + 0.3))
            elif e[2] == "shake":
                dur = float(e[3]) if len(e) > 3 else 0.8
                if t < e[0] + dur:
                    st["tilt"] = math.sin((t - e[0]) * 22) * 0.05 * (1 - (t - e[0]) / dur)
        return st

    def draw_tree(self, cr, sc, other, t):
        tr = sc.get("tree")
        if tr is None:
            return
        x, st = float(tr.get("x", 290)), self.tree_state(sc, other, t)
        C.xmas_tree(cr, x, t, st["lights"], st["star"], st["tilt"])
        for b, s in zip(tr.get("balls", []), st["balls"]):
            if s == "hidden":
                continue
            bx, by = float(b["dx"]), float(b["dy"])
            if s == "tree":            # hangs on the tree and wobbles with it
                cr.save()
                cr.translate(x, C.TREE_BASE)
                cr.rotate(st["tilt"])
                C.bauble(cr, bx, by, col=b.get("color", "red"))
                cr.restore()
            else:                      # falls, bounces once, and stays on the floor
                u, v = seg(t, s, s + TREE_DROP), seg(t, s + TREE_DROP, s + TREE_DROP + 0.35)
                y0, y1 = C.TREE_BASE + by, TOY_Y - 56
                C.bauble(cr, x + bx + 60 * (u + v) / 2, lerp(y0, y1, u * u) - math.sin(v * math.pi) * 60,
                         col=b.get("color", "red"))

    def draw_outside(self, cr, sc, other, t):
        """[t, "fx", "outside", "bo", (seconds to arrive), (seconds to stay)]: Bố rides home and waves, seen
        through the sofa window, then is gone (so he can walk in the door)."""
        if sc.get("window") != "sofa":
            return
        for e in other:
            if e[1] == "fx" and e[2] == "outside" and e[0] <= t < outside_end(e):
                dur = float(e[4]) if len(e) > 4 else 2.0
                u = seg(t, e[0], e[0] + dur)
                C.outside_view(cr, sc.get("night", True), u, wave=u >= 1, t=t, wear=O.resolve(
                    sc.get("cast", {}).get("bo", {}).get(
                        "outfit", O.default_for("bo", sc.get("outfit", self.ep.outfit), self.ep.birthday)), "bo"))
                x, y, w, h = C.SOFA_WINDOW   # window bars back on top of the view
                C.line(cr, [(x + w / 2, y), (x + w / 2, y + h)], 10, C.hexc("#8C5A3C"))
                C.rrect(cr, x, y, w, h, 20)
                cr.set_source_rgb(*C.hexc("#8C5A3C"))
                cr.set_line_width(10)
                cr.stroke()
                return

    # -------------------------------------------------------------- pieces
    def background(self, sc):
        win = sc.get("window", "left")
        key = (sc["set"], sc.get("night", True), win)
        if key not in self.bg:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            c = cairo.Context(s)
            night = sc.get("night", True)
            {"living": lambda: C.living_room(c, False, night, win),
             "living_door": lambda: C.living_room(c, True, night, win),
             "bathroom": lambda: C.bathroom(c), "kitchen": lambda: C.kitchen(c, night),
             "dining": lambda: C.kitchen(c, night, table=False),
             "bedroom": lambda: C.bedroom(c, night), "garden": lambda: C.garden(c, night), "que": lambda: C.que(c, night),
             "lop": lambda: F.lop(c, night), "ban_cong": lambda: K.balcony(c, night),
             "tooth": lambda: C.mouth_bg(c)}[sc["set"]]()
            self.bg[key] = s
        return self.bg[key]

    def talk(self, who, t):
        for st, w_, env in self.env:
            if w_ == who and st <= t:
                i = int((t - st) * FPS)
                if i < len(env):
                    return float(env[i])
        return 0.0

    def feeding(self, actors, states, set_name):
        """{feeder: eater} for everyone eating next to someone holding a spoon."""
        out = {}
        for e, se in states.items():
            # the eater may hold a bowl/phone in the other hand and still be fed; holding a spoon = feeds herself
            if not (se["eating"] and se["visible"]) or se["hold"] == "spoon":
                continue
            ex = se["x"]
            best = None
            for f, sf in states.items():
                if f == e or f not in SHOULDER or not sf["visible"] or sf["hold"] != "spoon":
                    continue
                d = abs(sf["x"] - ex)
                if d < 420 and (best is None or d < best[0]):
                    best = (d, f)
            if best:
                out[best[1]] = e
        return out

    def mouth_pos(self, a: Actor, s, set_name):
        x, y, scale = self.pos(a, s, set_name)
        hx, hy = self.head(a, s, set_name)
        return hx, hy + {**dict.fromkeys(KIDS, 52), "noc": 30}.get(a.name, 55) * scale

    def pos(self, a: Actor, s, set_name):
        scale = (BATH_SCALE if set_name == "bathroom" else SCALE)[a.name] * s.get("scale", 1.0)
        if seated(a.name, s, set_name):
            y = SIT_Y[a.name] + s["dy"] - s["jump"]
        else:
            y = FLOOR[set_name] + (0 if set_name == "bathroom" else ACTOR_DY[a.name]) + s["dy"] - s["jump"]
        return s["x"], y, scale

    def arm_base(self, a: Actor, s, set_name):
        """Where the holding arm starts: feet x, y, scale, then the shoulder and arm length in the body's own units."""
        x, y, scale = self.pos(a, s, set_name)
        return (x, y, scale) + ((60, -140, 70, True) if a.name in KIDS else SHOULDER[a.name] + (False,))

    def head(self, a: Actor, s, set_name):
        x, y, scale = self.pos(a, s, set_name)
        hx, hy = x, y - (HEAD[a.name] - s.get("crouch", 0.0)) * scale
        if s.get("lie", 0) != 0:  # lying down: the head swings to the side it falls to
            u, side = abs(s["lie"]), (1 if s["lie"] > 0 else -1)
            hx, hy = lerp(hx, x - side * HEAD[a.name] * scale * 0.95, u), lerp(hy, y - 90 * scale, u)
        return hx, hy

    def placed(self, a, t, set_name):
        """An actor's state with the bed/sofa move applied (for marks, zzz and the camera)."""
        frame = getattr(self, "_frame", None)
        if frame and frame[0] == (t, set_name) and a.name in frame[1]:
            return frame[1][a.name]
        return a.state(t)

    def to_bed(self, states, order, set_name):
        """Move everyone who is in bed (or getting in) onto the bed / sofa. Returns them back-to-front."""
        bed = BEDS.get(set_name)
        who = [n for n in order if states[n].get("bed", 0) > 0]
        if not bed or not who:
            return []
        out = []
        for k, n in enumerate(who):
            st, u = states[n], states[n]["bed"]
            scale = SCALE[n] * st.get("scale", 1.0)
            hx = bed["head_x"] + bed["slot"][0] * k
            by = bed["y"] + bed["slot"][1] * k
            fx = hx + HEAD[n] * scale * 0.95
            st["x"] = lerp(st["x"], fx, u)
            st["dy"] = lerp(st["dy"], by - FLOOR[set_name] - ACTOR_DY[n], u)
            st["lie"] = lerp(st["lie"], 1.0, u)
            st["face"] = 1
            st["by"] = by
            st["pose"] = "stand"
            st["move"] = None
            out.append((k, n))
        return [n for k, n in sorted(out, reverse=True)]

    on_top = []

    @staticmethod
    def hug_partner(n, states):
        """Who n hugs: whoever hugs back first, then the nearest one on the side n looks at. (name, closeness 0-1)"""
        s, best = states[n], None
        for m, o in states.items():
            if m == n or not o["visible"] or s.get("with") not in (None, m):
                continue
            d = abs(o["x"] - s["x"])
            near = (1 - seg(d, HUG_REACH, HUG_REACH + HUG_FADE)) * max(0.0, 1 - 2 * max(abs(o["lie"]), o.get("bed", 0)))
            if near <= 0:
                continue
            score = d + (0 if (o["x"] - s["x"]) * s["face"] >= 0 else 150) - (300 if o["hug"] > 0 else 0)
            if best is None or score < best[0]:
                best = (score, m, near)
        return best and best[1:]

    def hugs(self, states, order, sc):
        """Make every hug real: step in until they touch, a grown-up bends down to a child, and both arms go
        around. Changes x / dy / crouch in `states`; returns ([hug], drawing order)."""
        if sc["set"] in ("dining", "tooth"):
            return [], order
        found = []
        for n in order:
            if states[n]["hug"] > 0 and n not in (sc.get("call") or []):
                p = self.hug_partner(n, states)
                if p and p[0] not in (sc.get("call") or []):
                    found.append(dict(who=n, to=p[0], w=states[n]["hug"] * p[1]))
        moved = {n: 0.0 for n in order}
        for h in found:
            a, b = states[h["who"]], states[h["to"]]
            grown, to_grown = h["who"] in ADULTS, h["to"] in ADULTS
            h["side"] = 1 if b["x"] >= a["x"] else -1
            kid = a if to_grown else b
            h["lift"] = seg(-kid["dy"], 0, 100) if grown != to_grown and not kid.get("on") else 0.0      # 1 = carried
            gap = 200 if grown and to_grown else (165 if grown else 138) if "noc" in (h["who"], h["to"]) else 180
            back = max([o["w"] for o in found if o["who"] == h["to"] and o["to"] == h["who"]], default=0.0)
            step = (abs(b["x"] - a["x"]) - gap) * h["w"] * (1 - 0.5 * back)      # both hug = meet halfway
            moved[h["who"]] = step * h["side"]
            if grown and not to_grown:
                ao_dai = (O.resolve(a.get("outfit"), h["who"]) or {}).get("style") == "aodai"
                a["crouch"] = max(a.get("crouch", 0.0), HUG_CROUCH * (0.9 if ao_dai else 1) * h["w"] * (1 - h["lift"]))
                a["kneel"] = max(a.get("kneel", 0.0), HUG_KNEEL.get(h["to"], 40) * h["w"] * (1 - h["lift"]))
                b["lift"] = max(b.get("lift", 0.0), 60 * h["w"] * h["lift"])     # up on the arm, face next to face
            # they look at each other, not at us
            for n, d in ((h["who"], h["side"]), (h["to"], -h["side"])):
                if h["w"] > abs(states[n].get("turn", 0.0)):
                    states[n]["turn"] = d * h["w"]
        for n in order:
            states[n]["x"] += moved[n]
            states[n]["dy"] += states[n].pop("kneel", 0.0) - states[n].pop("lift", 0.0)
        order = list(order)
        for h in found:       # the smaller one stands in front, right after the bigger one
            rank = {**dict.fromkeys(KIDS, 1), "noc": 2}
            back_, front_ = sorted((h["who"], h["to"]), key=lambda n: (rank.get(n, 0), order.index(n)))
            if order.index(front_) < order.index(back_):
                order.remove(front_)
                order.insert(order.index(back_) + 1, front_)
        return found, order

    def hug_points(self, h, actors, states, set_name):
        """World points of one hug: [(shoulder, hand)] for the arm behind them and the arm in front, and the scale.
        They stand side-on to us, so the front arm starts at the front of the chest, not at the far shoulder, and
        no arm is longer than HUG_ARM times the arm hanging down."""
        a, b = actors[h["who"]], actors[h["to"]]
        x, y, sc = self.pos(a, states[a.name], set_name)
        bx, by, bs = self.pos(b, states[b.name], set_name)
        side, w = h["side"], h["w"]
        kid = a.name in KIDS
        (sx, sy), L = ((60, -140), 70) if kid else (SHOULDER[a.name][:2], SHOULDER[a.name][2])
        sy += states[a.name].get("crouch", 0.0)
        by += states[b.name].get("crouch", 0.0) * bs
        back, front = (x + side * sx * sc, y + sy * sc), (x + side * sx * 0.5 * sc, y + (sy + (60 if b.name == "noc" and not kid else 14)) * sc)
        # where the hand rests: the middle of their back / side, as high as this person can reach
        if h["lift"] > 0.5 and not kid:                       # carried: one arm under her
            goal = (bx + side * 6 * bs, by - 62 * bs)
        elif b.name in ADULTS:
            goal = (bx - side * 6 * bs, by + (-285 if not kid else -205) * bs)
        elif b.name in KIDS:
            goal = (bx + side * 4 * bs, by - 122 * bs)
        else:
            goal = (bx + side * 4 * bs, by - 96 * bs)

        def reach(p, q):
            """The hand on its way from hanging down (w = 0) to q (w = 1), never further than the arm is long."""
            q = C.lerp2((p[0] + side * L * 0.6 * sc, p[1] + L * 0.8 * sc), q, w)
            dx, dy = q[0] - p[0], q[1] - p[1]
            k = min(1.0, L * HUG_ARM * sc / max(1.0, math.hypot(dx, dy)))
            return p[0] + dx * k, p[1] + dy * k
        return (back, reach(back, (goal[0], goal[1] - 20 * bs))), (front, reach(front, goal)), sc

    def draw_hug(self, cr, h, part, actors, states, set_name):
        n = h["who"]
        behind, front, sc = self.hug_points(h, actors, states, set_name)
        col = C.sleeve(n, O.resolve(states[n].get("outfit"), n))
        child = n in KIDS
        if part == "back":         # the arm that goes behind them (its hand is out of sight)
            C.hug_arm(cr, *behind, col, h["side"], sc, 0, hand="", child=child)
            return
        C.hug_arm(cr, *front, col, h["side"], sc, (14 if child else 22) * sc * h["w"], child=child)
        if states[n]["hold"] and states[n]["hold"] != "drum":
            C.item(cr, states[n]["hold"], front[1][0], front[1][1] + 10, 0.0, s=0.8 if child else 1.0)

    def draw_actor(self, cr, a: Actor, s, t, abs_t, set_name, feed=None, fed=False):
        if not s["visible"]:
            return
        x, y, scale = self.pos(a, s, set_name)
        al, ar, ang = POSES.get(s["pose"], POSES["stand"])
        if s["move"] in ("run",):
            al, ar = -1.2, 1.2
        if s["move"] == "tiptoe":
            al, ar = -0.6, 0.5
            y -= abs(math.sin(t * 9)) * 25
        if s["pose"] == "wave":
            ar = 2.5 + math.sin(s.get("wave_t", 0) * 14) * 0.3
        if s.get("reach") is not None:      # a hand on a puzzle piece
            ar = s["reach"]
        hold = s["hold"]
        bite = None
        if s["eating"] and not fed and a.name in KIDS and hold in C.BANANA_LEN:      # finger food, no spoon
            bite = (hold, 0.5 - 0.5 * math.cos(t * EAT_SPEED))
        if s["brushing"]:
            hold = hold or "toothbrush"
            ar, ang = 2.6 + math.sin(t * 20) * 0.25, 0.0
        hold_l = None
        spoon_ang, spoon_s = ang, 1.0
        eat_k = None
        if s["eating"] and not fed and a.name != "noc" and hold in (None, "spoon"):
            # eating alone: the spoon really goes from the bowl into her/his own mouth (in front of the face)
            eat_k = 0.5 - 0.5 * math.cos(t * EAT_SPEED)       # 1 = spoon in the mouth
            hold = None
            if a.name in KIDS:
                hold_l = "bowl"
        elif s["eating"] and not fed and a.name != "noc":
            hold = hold or "spoon"
        if feed is not None:   # aim the spoon at the eater's mouth, in and out ("airplane")
            mx, my = feed
            k = 0.5 + 0.5 * math.sin(t * 5)          # 1 = in the mouth
            face = s["face"]
            mx -= face * (1 - k) * 110
            my += (1 - k) * 40 - 8
            lx, ly = (mx - x) / (scale * face), (my - y) / scale
            sx, sy, L = SHOULDER[a.name]
            dx, dy = lx - sx, ly - sy
            d = math.hypot(dx, dy)
            ar = math.atan2(dx, dy)
            # straight arm toward the mouth; the spoon covers the rest of the way
            hx_, hy_ = sx + math.sin(ar) * L, sy + math.cos(ar) * L + 10
            rx, ry = lx - hx_, ly - hy_
            spoon_ang = math.atan2(rx, -ry)
            spoon_s = max(0.6, min(1.8, math.hypot(rx, ry) / SPOON))
            hold = "spoon"
            # the eater is often drawn after the feeder and would hide the spoon: draw it again on top later
            self.on_top.append((x, y, scale, face, hx_, hy_, spoon_ang, spoon_s, ar))
        C.SPOON_LOG.clear()
        if s["laughing"]:     # eyes shut, big grin, little bounce
            s = dict(s, eyes="closed" if a.name != "noc" else "happy", mood="grin")
            y -= abs(math.sin(t * 13)) * 12 * scale
        mood_draw = "sad" if s["mood"] == "cry" else s["mood"]
        mouth = self.talk(a.name, abs_t)
        if s["eating"] and fed:
            mouth = max(mouth, max(0.0, math.sin(t * 5)) * 0.7)
        elif bite:
            mouth = max(mouth, max(0.0, (bite[1] - 0.4) / 0.6) * 0.7, (1 - bite[1]) * abs(math.sin(t * 14)) * 0.25)
        elif eat_k is not None:   # open as the spoon arrives, chew while it goes back down
            mouth = max(mouth, max(0.0, (eat_k - 0.55) / 0.45) * 0.7, (1 - eat_k) * abs(math.sin(t * 14)) * 0.25)
        elif s["eating"]:
            mouth = max(mouth, abs(math.sin(t * 6)) * 0.6)
        eyes = "sleepy" if s["sleeping"] else s["eyes"]
        common = dict(t=t, mouth_op=mouth)
        common["wear"] = O.resolve(s.get("outfit"), a.name, in_bed=s.get("bed", 0) > 0)
        common["turn"] = s.get("turn", 0.0) * s["face"]
        if a.name != "noc":
            common["hug"], common["crouch"] = s.get("hugging", False), s.get("crouch", 0.0)
            common["cover"] = s["pose"] == "elbow" and not s["move"] and not s["brushing"] and not s["eating"]
            common["call"] = s["pose"] == "call" and hold == "phone" and not s["brushing"] and not s["eating"]
            common["eat"] = eat_k
        if a.name == "bo":
            ey = {"closed": "sleepy", "smug": "happy"}.get(eyes, eyes)
            C.bo(cr, x, y, scale, s["face"], eyes=ey, mood=mood_draw, arm_l=al, arm_r=ar, lie=s["lie"],
                 brush=spoon_ang, hold=hold, sweat=s["sweat"], step=s["step"], item_s=spoon_s, **common)
        elif a.name == "me":
            ey = {"sleepy": "closed", "smug": "open"}.get(eyes, eyes)
            C.me(cr, x, y, scale, s["face"], eyes=ey, mood=mood_draw, arm_l=al, arm_r=ar, brow=s["brow"],
                 brush=spoon_ang, hold=hold, item_s=spoon_s, hips=s["pose"] == "hips" and not s["move"] and not hold,
                 step=s["step"], sweat=s["sweat"], lie=s["lie"], **common)
        elif a.name in GRANDS + F.GROWNUPS:
            ey = {"sleepy": "closed"}.get(eyes, eyes)
            getattr(F if a.name in F.GROWNUPS else C, a.name)(
                cr, x, y, scale, s["face"], eyes=ey, mood=mood_draw, arm_l=al, arm_r=ar, brush=spoon_ang, hold=hold,
                item_s=spoon_s, hips=s["pose"] == "hips" and not s["move"] and not hold, step=s["step"],
                sweat=s["sweat"], lie=s["lie"], **common)
        elif a.name in KIDS:
            common["look"], common["bite"] = F.LOOKS.get(a.name), bite
            ey = {"sleepy": "closed", "smug": "happy"}.get(eyes, eyes)
            C.mia(cr, x, y, scale, s["face"], eyes=ey, mood=mood_draw, arm_l=al, arm_r=ar, brush=ang,
                  hold=None if s["brushing"] or hold == "drum" else hold, head_rot=s["shake"], step=s["step"], teeth=s["teeth"],
                  point=s["point"], lie=s["lie"], sweat=s["sweat"], hold_l=hold_l, brushing=s["brushing"],
                  hips=s["pose"] == "hips" and not s["move"] and not hold and not hold_l, **common)
        else:
            ey = {"sleepy": "happy", "closed": "happy"}.get(eyes, eyes)
            nb = 1.2 + math.sin(t * 22) * 0.22 if s["brushing"] else None
            C.noc(cr, x, y, scale, s["face"], eyes=ey, chin=s["chin"], step=s["step"],
                  brush=nb, hold="toothbrush" if s["brushing"] else hold, crown=s["crown"], point=s["point"],
                  sit=s["sit"], lie=s["lie"], mood=mood_draw,
                  dip=0.85 + 0.15 * math.sin(t * 9) if s["eating"] and not s["move"] else 0.0, **common)
        if a.name in KIDS and hold == "drum":     # the drum sits in front of her tummy, sticks in both hands
            cr.save()
            cr.translate(x, y - 62 * scale)
            cr.scale(1.15 * scale, 1.15 * scale)
            C.drum(cr, 0, 0, math.sin(t * 16) if s["jump"] or mouth > 0.15 else 0.0)
            for sg in (-1, 1):
                C.ell(cr, sg * 54, -94, 17, 17, C.SKIN, 5)
            cr.restore()
        if C.SPOON_LOG and hasattr(self, "spoons"):   # where each spoon ended up, in world coords
            m = cr.get_matrix()
            m.invert()
            self.spoons += [m.transform_point(*p) for p in C.SPOON_LOG]
        hx, hy = self.head(a, s, set_name)
        if s["mood"] == "cry":
            for k in range(3):
                u = ((t * 1.3 + k / 3) % 1)
                for sg in (-1, 1):
                    ex, ey = hx + (sg * 34 + 36 * s.get("turn", 0.0)) * scale, hy + 30 * scale + u * 90
                    cr.move_to(ex, ey)
                    cr.curve_to(ex - 8, ey + 16, ex + 8, ey + 16, ex, ey)
                    C.shape(cr, (0.55, 0.8, 1.0), 3)
            bubbles(cr, t, hx + 30 * s["face"], hy + 20, hash(a.name) % 97, 8)
        if s["sleeping"]:
            self.zzz(cr, t, hx + 60, hy - 60)

    def zzz(self, cr, t, x, y):
        for i in range(3):
            u = ((t * 0.8 + i / 3) % 1)
            center_text(cr, "z", x + u * 60 + i * 10, y - u * 120, 36 + u * 30, (0.4, 0.45, 0.8), outline=(1, 1, 1))

    @staticmethod
    def base_view(set_name, call=False):
        if call:       # closer, and a little to the right: the small picture is at the bottom left
            return 1.45, 490, 1326
        if set_name == "tooth":
            return 1.0, 540, 960
        return BASE_ZOOM, 540, FLOOR[set_name] - (FEET_ON_SCREEN - 960) / BASE_ZOOM

    def camera(self, cr, sc_events, actors, t, set_name, call=False):
        z0, cx0, cy0 = self.base_view(set_name, call)
        z, cx, cy = z0, cx0, cy0
        for e in sc_events:
            if e[1] != "camera":
                continue
            t0, target, zz, dur = e[0], e[3], float(e[4]), float(e[5])
            u = ease(seg(t, t0, t0 + 0.35)) * (1 - ease(seg(t, t0 + dur - 0.35, t0 + dur)))
            if u <= 0:
                continue
            if isinstance(target, list):
                tx, ty = target
            else:
                a = actors[target]
                tx, ty = self.head(a, self.placed(a, t, set_name), set_name)
                ty += 120
            z, cx, cy = lerp(z0, max(zz, z0), u), lerp(cx0, tx, u), lerp(cy0, ty, u)
        cr.translate(540, 960)
        cr.scale(z, z)
        cr.translate(-cx, -cy)

    def draw_call(self, cr, who, actors, states, t, abs_t):
        """A video call ("call": ["mia"]): the scene is what our phone shows; the people holding it are in the
        small picture at the bottom left, with their own faces, clothes and lip sync."""
        px, py, pw, ph = 48, 1130, 280, 370
        sts = [dict(states[n], x=540.0 if len(who) == 1 else 425.0 + 235 * i, visible=True, move=None, lie=0.0, bed=0.0)
               for i, n in enumerate(who)]
        heads = [self.head(actors[n], st, "living")[1] for n, st in zip(who, sts)]
        z = 0.95 if len(who) == 1 else 0.56
        cr.save()
        C.rrect(cr, px, py, pw, ph, 30)
        cr.clip()
        cr.set_source_rgb(*C.hexc("#FBE7D6")); cr.paint()
        cr.translate(px + pw / 2, py + ph * 0.52)
        cr.scale(z, z)
        cr.translate(-540, -(min(heads) + max(heads)) / 2 - 30)
        for n, st in zip(who, sts):
            self.draw_actor(cr, actors[n], st, t, abs_t, "living")
        cr.restore()
        C.rrect(cr, px, py, pw, ph, 30)
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(12); cr.stroke()
        C.ell(cr, 540, 1640, 62, 62, C.hexc("#E8433F"), 0)            # hang-up button
        cr.new_sub_path(); cr.arc(540, 1668, 40, 1.2 * math.pi, 1.8 * math.pi)
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(17); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        C.rrect(cr, 12, 12, W - 24, H - 24, 70)                       # the phone's edge
        cr.set_source_rgb(*C.hexc("#2B2B3A")); cr.set_line_width(26); cr.stroke()

    def fx(self, cr, sc_events, actors, t, set_name, screen=False):
        for e in sc_events:
            if e[1] != "fx" or (e[2] in ("tip", "title")) != screen:
                continue
            t0, kind, args = e[0], e[2], e[3:]
            if kind in ("countdown", "fireworks"):      # drawn behind the people by fireworks.py
                continue
            if kind == "tip":
                dur = float(args[2]) if len(args) > 2 else 4
                if t0 <= t < t0 + dur:
                    a = seg(t, t0, t0 + 0.3) * (1 - seg(t, t0 + dur - 0.3, t0 + dur))
                    cr.push_group()
                    C.rrect(cr, 120, 600, 840, 190, 40)
                    cr.set_source_rgb(*C.hexc("#FFF6D6"))
                    cr.fill_preserve()
                    cr.set_source_rgb(*C.hexc("#F5B83D"))
                    cr.set_line_width(8)
                    cr.stroke()
                    # the box is fixed width: shrink a long line so it stays inside (~40 px margin each side)
                    center_text(cr, args[0], 540, 680, fit_size(cr, args[0], 54, TIP_TEXT_W))
                    if len(args) > 1 and args[1]:
                        center_text(cr, args[1], 540, 755, fit_size(cr, args[1], 46, TIP_TEXT_W),
                                    C.hexc("#E0663A"))
                    cr.pop_group_to_source()
                    cr.paint_with_alpha(a)
                continue
            if kind == "title":
                dur = float(args[1]) if len(args) > 1 else 2
                if t0 <= t < t0 + dur:
                    a = seg(t, t0, t0 + 0.25) * (1 - seg(t, t0 + dur - 0.25, t0 + dur))
                    cr.push_group()
                    for i, ln in enumerate(wrap(cr, args[0], 80, 960)):
                        center_text(cr, ln, 540, 700 + i * 96, 80, C.hexc("#FF5C9A"), outline=(1, 1, 1))
                    cr.pop_group_to_source()
                    cr.paint_with_alpha(a)
                continue
            # actor-anchored effects: [t, "fx", kind, actor, (text), dur]
            who = args[0]
            if who not in actors:
                continue
            ac = actors[who]
            st = self.placed(ac, t, set_name)
            if not st["visible"]:
                continue
            hx, hy = self.head(ac, st, set_name)
            if kind == "mark":
                text, dur = args[1], float(args[2]) if len(args) > 2 else 1.5
                if t0 <= t < t0 + dur:
                    rise = 30 * ease(seg(t, t0, t0 + 0.2))
                    center_text(cr, text, hx + 70, hy - 110 - rise, 96, C.hexc("#E8433F"), outline=(1, 1, 1))
            elif kind == "think":      # what someone wishes for, in a thought bubble beside the head
                dur = float(args[2]) if len(args) > 2 else 2.5
                if t0 <= t < t0 + dur:
                    k = ease(seg(t, t0, t0 + 0.25)) * (1 - ease(seg(t, t0 + dur - 0.2, t0 + dur)))
                    if k > 0.02:
                        side = 1 if hx < 700 else -1
                        cr.save()
                        cr.translate(hx + side * 170, hy - 75)
                        cr.scale(k, k)
                        for dx, dy, r in ((-side * 88, 78, 9), (-side * 74, 58, 14)):
                            C.ell(cr, dx, dy, r, r, (1, 1, 1), 4)
                        C.ell(cr, 0, 0, 84, 74, (1, 1, 1), 5)
                        C.floor_toy(cr, args[1], 0, 46, 0.95)
                        cr.restore()
            elif kind == "steam":      # so angry that steam puffs out on both sides
                dur = float(args[1]) if len(args) > 1 else 1.2
                if t0 <= t < t0 + dur:
                    for sg in (-1, 1):
                        for i in range(3):
                            u = ((t - t0) * 1.6 + i / 3) % 1
                            cr.set_source_rgba(1, 1, 1, 0.9 * (1 - u))
                            cr.arc(hx + sg * (105 + 75 * u), hy - 30 - 45 * u, 12 + 20 * u, 0, 2 * math.pi)
                            cr.fill_preserve()
                            cr.set_source_rgba(0.55, 0.55, 0.62, 0.95 * (1 - u)); cr.set_line_width(5); cr.stroke()
            elif kind == "sparkle":
                dur = float(args[1]) if len(args) > 1 else 1.5
                if t0 <= t < t0 + dur:
                    a = 1 - seg(t, t0 + dur - 0.3, t0 + dur)
                    for i, (dx, dy, r) in enumerate([(0, 60, 50), (-80, 10, 30), (75, 0, 34)]):
                        k = max(0, math.sin((t - t0) * 6 + i))
                        sparkle(cr, hx + dx, hy + dy, r * (0.6 + 0.4 * k), a)
            elif kind == "hearts":
                dur = float(args[1]) if len(args) > 1 else 2
                if t0 <= t < t0 + dur:
                    for i in range(4):
                        u = ((t - t0) * 0.7 + i / 4) % 1
                        heart(cr, hx - 80 + i * 55, hy - 40 - u * 200, 18 + 8 * math.sin(i), 1 - u)
            elif kind == "zzz":
                dur = float(args[1]) if len(args) > 1 else 2
                if t0 <= t < t0 + dur:
                    self.zzz(cr, t, hx + 60, hy - 60)
            elif kind == "bubbles":
                dur = float(args[1]) if len(args) > 1 else 2
                if t0 <= t < t0 + dur:
                    bubbles(cr, t, hx, hy + 20, 5)

    def subtitles(self, cr, t):
        L = self.ep.lines
        for i, (st, sp, vn, en, audio) in enumerate(L):
            end = st + len(audio) / SR + 0.9
            if i + 1 < len(L):
                end = min(end, L[i + 1][0] - 0.08)
            if not (st - 0.05 <= t <= end):
                continue
            a = min(1, seg(t, st - 0.05, st + 0.1)) * (1 - seg(t, end - 0.15, end))
            dog = sp == "noc"
            vl, el = wrap(cr, vn, 58 if not dog else 46, 900), wrap(cr, en, 36, 900, False)
            h = 70 + len(vl) * (72 if not dog else 58) + len(el) * 46 + (76 if dog else 0)
            cr.push_group()
            C.rrect(cr, 60, 250, 960, h, 36)
            cr.set_source_rgba(1, 1, 1, 0.93)
            cr.fill_preserve()
            cr.set_source_rgb(*C.hexc(NAMES[sp][1]))
            cr.set_line_width(6)
            cr.stroke()
            font(cr, 32)
            nm = NAMES[sp][0]
            nw = cr.text_extents(nm).width
            C.rrect(cr, 540 - nw / 2 - 24, 222, nw + 48, 54, 27)
            cr.set_source_rgb(*C.hexc(NAMES[sp][1]))
            cr.fill()
            center_text(cr, nm, 540, 260, 32, (1, 1, 1))
            y = 352
            if dog:   # Nóc only barks: show the bark, then what he means
                center_text(cr, "Gâu! Gâu!" if len(vn.split()) <= 6 else "Gâu! Gâu! Gâu!", 540, y, 62, C.hexc("#A86B3C"))
                y += 76
                for ln in vl:
                    center_text(cr, ln, 540, y - 6, 46, (0.32, 0.27, 0.27))
                    y += 58
            for ln in ([] if dog else vl):
                center_text(cr, ln, 540, y, 58)
                y += 72
            for ln in el:
                center_text(cr, ln, 540, y - 8, 36, (0.4, 0.36, 0.36), bold=False)
                y += 46
            cr.pop_group_to_source()
            cr.paint_with_alpha(a)

    def badge(self, cr):
        name, col = SERIES[self.ep.series]
        font(cr, 34)
        w_ = cr.text_extents(name).width
        C.rrect(cr, 40, 90, w_ + 110, 66, 33)
        cr.set_source_rgb(*C.hexc(col))
        cr.fill()
        C.ell(cr, 78, 123, 18, 18, (1, 1, 1), 0)
        C.ell(cr, 78, 123, 8, 8, C.hexc(col), 0)
        cr.set_source_rgb(1, 1, 1)
        cr.move_to(110, 135)
        cr.show_text(name)
        cr.new_path()

    def iris(self, cr, t, mid):
        a, b = mid - 0.16, mid + 0.16
        if not (a <= t <= b):
            return
        u = seg(t, a, mid) if t < mid else 1 - seg(t, mid, b)
        r = (1 - ease(u)) * 1150
        cr.rectangle(0, 0, W, H)
        cr.arc_negative(540, 960, max(r, 0.1), 2 * math.pi, 0)
        cr.set_source_rgb(0.18, 0.13, 0.13)
        cr.fill()

    def end_card(self, cr, t):
        name, col = SERIES[self.ep.series]
        cr.set_source_rgb(*C.hexc("#FFE3EE" if self.ep.series == "hoc-ngoan" else
                                  "#DDF4F1" if self.ep.series == "funny" else "#FFEBD9"))
        cr.paint()
        cr.set_source_rgba(1, 1, 1, 0.5)
        for i in range(0, W + 120, 120):
            for j in range(0, H + 120, 120):
                cr.arc(i + (j // 120 % 2) * 60, j, 14, 0, 2 * math.pi)
                cr.fill()
        u = t - self.ep.body
        pop = ease(seg(u, 0, 0.4))
        cr.save()
        cr.translate(540, 640)
        cr.scale(0.6 + 0.4 * pop, 0.6 + 0.4 * pop)
        center_text(cr, name, 0, 0, 104, C.hexc(col), outline=(1, 1, 1))
        for i, ln in enumerate(wrap(cr, self.ep.d["title"], 50, 900)):
            center_text(cr, ln, 0, 95 + i * 62, 50)
        cr.restore()
        q = self.ep.d.get("question")
        if q:
            for i, ln in enumerate(wrap(cr, q, 46, 900)):
                center_text(cr, ln, 540, 880 + i * 60, 46, C.hexc(col))
        C.mia(cr, 400, 1500, 1.35, 1, t, 0, mood="grin", teeth=True, eyes="happy", arm_l=-2.4, arm_r=2.4,
              wear=O.resolve(O.default_for("mia", self.ep.outfit, self.ep.birthday), "mia"))
        C.noc(cr, 720, 1530, 1.3, -1, t, 0, eyes="happy", crown=True, chin=0.5,
              wear=O.resolve(O.default_for("noc", self.ep.outfit, self.ep.birthday), "noc"))
        center_text(cr, "Theo dõi page: 7h · 12h · 18h mỗi ngày", 540, 1720, 42)

    # -------------------------------------------------------------- frame
    def frame(self, abs_t):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        cr = cairo.Context(s)
        ep = self.ep
        if abs_t >= ep.body:
            self.end_card(cr, abs_t)
        else:
            si = max(i for i, st in enumerate(ep.starts) if st <= abs_t)
            sc, actors, order, other = self.scenes[si]
            t = abs_t - ep.starts[si]
            states = {n: actors[n].state(t) for n in order}
            in_bed = self.to_bed(states, order, sc["set"])
            hugs, order = self.hugs(states, order, sc)
            for h in hugs:
                states[h["who"]]["hugging"] = True
            puzzle = P.View(sc, other, t, states, lambda n, st: self.arm_base(actors[n], st, sc["set"])) \
                if sc.get("puzzle") else None          # also leans people in and aims their arm at the piece
            self._frame = ((t, sc["set"]), states)
            cr.save()
            self.camera(cr, other, actors, t, sc["set"], bool(sc.get("call")))
            cr.set_source_surface(self.background(sc))
            cr.get_source().set_extend(cairo.EXTEND_PAD)   # the zoom can show a bit past the drawn floor
            cr.paint()
            if sc["set"] == "tooth":
                self.draw_tooth(cr, sc, t)
            if sc["set"] == K.SET:
                K.draw_sky(cr, other, t)
            if sc.get("front_door"):
                F.front_door(cr, sc["set"], self.door_state(sc, other, t), sc.get("night", True))
            if "bike" in sc:
                F.bike(cr, float(sc["bike"]))
            self.draw_tree(cr, sc, other, t)
            self.draw_outside(cr, sc, other, t)
            self.draw_toys(cr, sc, other, t)
            if puzzle:
                puzzle.draw_back(cr, self)
            for n in order:   # fall away from the nearest person
                st = states[n]
                if st["lie"] and n not in in_bed:
                    others = [states[m]["x"] for m in order if m != n and states[m]["visible"]]
                    # room on each side (frame edge counts as a wall)
                    left = min([st["x"] - ox for ox in others if ox < st["x"]] + [st["x"] - SAFE_X[0] + 120])
                    right = min([ox - st["x"] for ox in others if ox >= st["x"]] + [SAFE_X[1] + 120 - st["x"]])
                    if right > left:
                        st["lie"] = -st["lie"]
            feeds = self.feeding(actors, states, sc["set"])
            bed = BEDS.get(sc["set"])
            for n in in_bed:      # sleepers first (back of the bed first), then the blanket over them
                self.draw_actor(cr, actors[n], states[n], t, abs_t, sc["set"])
            if in_bed and bed["blanket"]:
                for n in in_bed:
                    st = states[n]
                    hx, hy = self.head(actors[n], st, sc["set"])
                    C.blanket(cr, hx + 70, C.BED_RIGHT, st["by"] - 75, min(1.0, st["bed"] * 1.6))
            dining = sc["set"] == "dining"
            if dining:          # chair backs behind everyone who is sitting
                for n in order:
                    if seated(n, states[n], "dining"):
                        C.chair_back(cr, states[n]["x"], CHAIR_TOP[n], 190 if n in KIDS else 250)
            front = [n for n in order if dining and n == "noc"]   # Nóc stands in front of the table
            self.on_top, drawn = [], set()
            for n in order:
                if n in in_bed or n in front:
                    continue
                feed = None
                if n in feeds:
                    e = feeds[n]
                    feed = self.mouth_pos(actors[e], states[e], sc["set"])
                for h in hugs:
                    if h["to"] == n:
                        self.draw_hug(cr, h, "back", actors, states, sc["set"])
                cr.save()
                if states[n].get("in_door") and sc.get("front_door"):   # on the other side of the front door
                    F.door_clip(cr, sc["set"], self.door_state(sc, other, t),
                                states[n]["in_door"] == "reach")
                self.draw_actor(cr, actors[n], states[n], t, abs_t, sc["set"], feed=feed,
                                fed=n in feeds.values())
                cr.restore()
                drawn.add(n)
                for h in hugs:       # once both are drawn, the front arm goes around them
                    if n in (h["who"], h["to"]) and {h["who"], h["to"]} <= drawn:
                        self.draw_hug(cr, h, "front", actors, states, sc["set"])
            if puzzle:
                puzzle.draw_front(cr, self)
            for x, y, scale, face, hx_, hy_, sa, ss, ar in self.on_top:   # feeding spoons over the eater's face
                cr.save()
                cr.translate(x, y)
                cr.scale(scale * face, scale)
                C.item(cr, "spoon", hx_, hy_, sa, s=ss)
                C.mitten(cr, hx_, hy_ - 10, ar, thumb=-1)
                cr.restore()
            if sc["set"] == "bathroom":
                C.counter(cr)
            if dining:
                C.dining_table(cr, sc.get("night", True), sc.get("food", "dinner"))
                for n in front:
                    self.draw_actor(cr, actors[n], states[n], t, abs_t, sc["set"])
            if sc["set"] == K.SET:
                K.glow(cr, other, t)
            self.fx(cr, other, actors, t, sc["set"])
            cr.restore()
            if sc.get("call"):
                self.draw_call(cr, sc["call"], actors, states, t, abs_t)
            self.fx(cr, other, actors, t, sc["set"], screen=True)
            self.badge(cr)
            self.subtitles(cr, abs_t)
        for st in ep.starts[1:] + [ep.body]:
            self.iris(cr, abs_t, st)
        # No fade-in at the start: Shorts/Reels show frame 0 as the preview while swiping,
        # so the very first frame must already be the opening scene (a dark fade looked gray there).
        return s

    # -------------------------------------------------------------- audio
    def audio(self, path):
        ep = self.ep
        n = int(ep.length * SR)
        mix = np.zeros(n, np.float32)

        def add(x, at, g=1.0):
            i = int(at * SR)
            if i >= n:
                return
            j = min(n, i + len(x))
            mix[i:j] += x[:j - i] * g

        vmask = np.zeros(n, np.float32)
        for st, who, vn, en, audio in ep.lines + ep.laughs:
            add(audio, st, 0.95)
            i, j = int((st - 0.1) * SR), min(n, int((st + len(audio) / SR + 0.15) * SR))
            vmask[max(0, i):j] = 1
        vmask = np.convolve(vmask, np.ones(4800) / 4800, "same")
        mus = sound.music(ep.length, ep.series)[:n]
        mus *= (0.32 - 0.22 * vmask)
        mus[int(ep.body * SR):] *= 1.4
        mus *= np.clip((ep.length - np.arange(n) / SR) / 1.2, 0, 1)
        mix += mus
        # automatic sound effects
        for si, (sc, actors, order, other) in enumerate(self.scenes):
            base = ep.starts[si]
            for e in sc.get("events", []):
                t0, who, verb = base + e[0], e[1], e[2]
                if who == "sfx":
                    add(sound.SFX[verb](), t0)
                elif who == "tooth" and verb == "brush":
                    add(sound.brush(float(e[3]) if len(e) > 3 else 3), t0, 1.4)
                elif who == "tooth" and verb == "set" and isinstance(e[3], dict):
                    if "germs" in e[3]:
                        for k in range(min(int(e[3]["germs"]), 6)):
                            add(sound.pop(), t0 + 0.18 * k, 0.7)
                    if e[3].get("shine"):
                        add(sound.ting(2600, 1.2), t0)
                        add(sound.ting(3300, 1.0), t0 + 0.15, 0.7)
                    if e[3].get("mood") == "hurt":
                        add(sound.sad(), t0 + 0.2, 0.8)
                elif who == "tree":
                    if verb == "drop":
                        add(sound.pop(), t0 + TREE_DROP, 0.6)
                        add(sound.thud(), t0 + TREE_DROP, 0.6)
                    elif verb in ("hang", "star"):
                        add(sound.ting(2300 if verb == "hang" else 2900, 0.6), t0, 0.7)
                    elif verb == "lights":
                        add(sound.tada(), t0, 0.5)
                    elif verb == "shake":
                        add(sound.jingle(), t0)
                elif who == "door":
                    if verb == "open":
                        add(sound.pop(), t0, 0.6)               # the latch
                    else:
                        add(sound.thud(), t0 + DOOR_S, 0.8)
                elif who == "puzzle":
                    dur = float(e[5]) if len(e) > 5 else P.DUR[verb]
                    if verb == "try":            # knock, knock against the board
                        for u in (0.3, 0.5, 0.7):
                            add(sound.thud(), t0 + dur * u, 0.5)
                    elif verb == "fit":
                        add(sound.pop(), t0 + dur)
                        add(sound.ting(2300, 0.6), t0 + dur, 0.6)
                    elif verb == "throw":
                        add(sound.whoosh(0.4), t0, 0.7)
                        add(sound.thud(), t0 + dur)
                    else:
                        add(sound.pop(), t0 + dur, 0.4)
                elif who == "toys" and verb == "take":
                    add(sound.pop(), t0, 0.5)
                elif who == "toys" and verb == "roll":
                    add(sound.whoosh(0.4), t0, 0.5)
                elif who == "toys":
                    k = len(sc.get("toys", []))
                    idx = e[3] if len(e) > 3 else "all"
                    n_ = k if idx == "all" else (len(idx) if isinstance(idx, list) else 1)
                    gap = float(e[4]) if len(e) > 4 else 0.25
                    for m in range(n_):
                        add(sound.pop(), t0 + m * gap + (TOY_FLY if verb == "tidy" else 0), 0.7)
                elif who == "fx" and verb in ("countdown", "fireworks"):
                    K.add_audio(e, t0, add)
                elif who == "fx" and verb in ("sparkle",):
                    add(sound.ting(2600, 1.2), t0)
                    add(sound.ting(3300, 1.0), t0 + 0.15, 0.7)
                elif who == "fx" and verb in ("tip", "title"):
                    add(sound.pop(), t0)
                elif who == "fx" and verb == "mark":
                    add(sound.ting(900, 0.4), t0, 0.8)
                elif who in ACTORS:
                    if verb in ("walk", "run", "tiptoe", "enter", "exit"):
                        dur = float(e[4])
                        gap = {"run": 0.16, "walk": 0.25, "tiptoe": 0.35, "enter": 0.25, "exit": 0.25}[verb]
                        for k in np.arange(t0, t0 + dur, gap):
                            add(sound.step(0.06, 0.3 if verb != "tiptoe" else 0.2), k)
                        if who == "noc":
                            for k in np.arange(t0, t0 + dur, 0.3):
                                add(sound.jingle(), k)
                    elif verb == "fall":
                        add(sound.thud(), t0 + 0.4)
                    elif verb == "jump":
                        add(sound.boing(0.4), t0, 0.6)
                    elif verb == "brush":
                        add(sound.brush(float(e[3]) if len(e) > 3 else 3), t0)
                    elif verb == "set" and isinstance(e[3], dict) and e[3].get("brow", 0) > 0.5:
                        add(sound.boing(), t0)
                    elif verb == "sleep":
                        add(sound.snore(min(2.0, float(e[3]) if len(e) > 3 else 2)), t0, 0.6)
        for st in ep.starts[1:] + [ep.body]:
            add(sound.whoosh(0.4), st - 0.2, 0.5)
        add(sound.tada(), ep.body + 0.1, 0.6)
        mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((mix * 32767).astype(np.int16).tobytes())

    def hug_look_audit(self):
        """How each hug looks (Liam, 27 Dec 2026: the teacher's arms were too long and both faces looked at us).
        Measured on what is drawn: the visible arm is at most 1.25 times that person's arm, its hand rests on the
        other one, and both heads are turned to each other."""
        out = set()
        for si, (sc, actors, order, other) in enumerate(self.scenes):
            for k in range(int(float(sc["length"]) * 4)):
                states = {n: actors[n].state(k / 4) for n in order}
                if not any(st["hug"] > 0.98 for st in states.values()):
                    continue
                self.to_bed(states, order, sc["set"])
                for h in self.hugs(states, order, sc)[0]:
                    if h["w"] < 0.95:
                        continue
                    a, b = h["who"], h["to"]
                    _, (p, q), s_ = self.hug_points(h, actors, states, sc["set"])
                    arm = math.hypot(q[0] - p[0], q[1] - p[1]) / ((70 if a in KIDS else SHOULDER[a][2]) * s_)
                    where = f"scene {si + 1}: {a} hugs {b}"
                    if arm > 1.25:
                        out.add(f"{where} with an arm {arm:.1f} times its real length")
                    if abs(q[0] - states[b]["x"]) > HALF_W[b] * SCALE[b]:
                        out.add(f"{where}, but the hand does not reach {b}")
                    for n, d in ((a, h["side"]), (b, -h["side"])):
                        if states[n].get("turn", 0.0) * d < 0.9:
                            out.add(f"{where}, but {n} looks away; two people who hug look at each other")
        return sorted(out)

    def first_frame_audit(self):
        """Shorts and Reels show frame 0 while people swipe (Liam, 11 Dec 2026: it looked gray). It must be the
        bright opening scene, not a fade: compare it with the same scene a moment later."""
        def light(t):
            f = self.frame(t)
            return float(np.frombuffer(f.get_data(), np.uint8).reshape(H, W, 4)[::16, ::16, :3].mean())
        a, b = light(0.0), light(0.5)
        return [f"first frame: much darker than the scene after it ({a:.0f} against {b:.0f}); no fade-in at the start"] \
            if a < 0.8 * b else []

    def eating_audit(self, step=0.04):
        """Everyone (not Nóc) who eats must get a spoon into their mouth: their own spoon, or the feeder's.
        Renders the eating moments and measures the closest the spoon bowl comes to the mouth."""
        ep, out = self.ep, []
        for si, sc in enumerate(ep.scenes):
            _, actors, order, _ = self.scenes[si]
            runs = {}   # name -> [start time, closest distance, scale]

            def close(n):
                t0, best, scale = runs.pop(n)
                if best > SPOON_REACH * scale:
                    what = "there is no spoon on screen" if best == math.inf else \
                        f"the spoon never reaches the mouth (closest {best / scale:.0f} px)"
                    out.append(f"scene {si + 1}: {n} eats at {t0:.1f}s but {what}")
            t = 0.0
            while t < float(sc["length"]):
                st = {n: actors[n].state(t) for n in order}
                eaters = [n for n in order if n != "noc" and st[n]["eating"] and st[n]["visible"]]
                if eaters:
                    self.spoons = []
                    self.frame(ep.starts[si] + t)
                    states = self._frame[1]
                    for n in eaters:
                        mx, my = self.mouth_pos(actors[n], states[n], sc["set"])
                        scale = self.pos(actors[n], states[n], sc["set"])[2]
                        d = min([math.hypot(x - mx, y - my) for x, y in self.spoons] + [math.inf])
                        r = runs.setdefault(n, [t, math.inf, scale])
                        r[1] = min(r[1], d)
                for n in [n for n in runs if n not in eaters]:
                    close(n)
                t += step
            for n in list(runs):
                close(n)
        self.__dict__.pop("spoons", None)
        return out

    def thumbnail(self, out_jpg):
        """Cover image = the end card (series name, episode title, question, Mía + Nóc)."""
        out_jpg = Path(out_jpg)
        out_jpg.parent.mkdir(parents=True, exist_ok=True)
        png = out_jpg.with_suffix(".png")
        self.frame(self.ep.body + 1.2).write_to_png(str(png))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(png), "-q:v", "3", str(out_jpg)], check=True)
        png.unlink()
        return out_jpg

    def render(self, out_mp4):
        out_mp4 = Path(out_mp4)
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        wav = out_mp4.with_suffix(".wav")
        self.audio(wav)
        nfr = int(self.ep.length * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                              str(out_mp4)], stdin=subprocess.PIPE)
        for i in range(nfr):
            p.stdin.write(bytes(self.frame(i / FPS).get_data()))
        p.stdin.close()
        p.wait()
        wav.unlink()
        if p.returncode:
            raise RuntimeError("ffmpeg failed")
        return out_mp4
