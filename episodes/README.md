# How to write a Mía và Nóc episode

Every file in this folder (`episodes/<id>.json`) is one episode. The nightly robot turns it into a
video (`make_episode.py`) and books it on Facebook. Files are used in **file-name order**, per series.

Check a script before pushing it:

```bash
python make_episode.py check episodes/<id>.json          # finds mistakes + times every voice line
python make_episode.py preview episodes/<id>.json 2 9 20  # still frames in out/ to look at
```

## The family (never change these)

| Who | id | Personality | Voice |
|---|---|---|---|
| **Bố Ỉn** (Dad, 33) | `bo` | Tired office worker, falls asleep anywhere, pretends to be strict but gives Mía everything | slow, sleepy |
| **Mẹ Heo** (Mom, 31) | `me` | Runs the house, strict about money and rules, loving underneath. Her raised eyebrow stops everyone | normal |
| **Mía** (little girl, 3 — mẫu giáo) | `mia` | Naughty, fast, curious, copies Dad. Two pigtail buns with pink bows, one front tooth, green striped onesie (looks like the page profile picture) | high, cute |
| **Nóc** (brown toy poodle) | `noc` | Tiny but acts like the boss of the house. **Never talks — only barks.** Teddy-bear face, pom-pom ears, red collar + gold bell | barks |

Voices: Microsoft Edge neural voices on GitHub (Mẹ + Mía = HoàiMy, Bố = NamMinh, with different speed
and pitch); offline Piper voices are the backup.

**Nóc only barks.** A `say` line for `noc` becomes 2–3 small barks, and the subtitle shows "Gâu! Gâu!" with
what he means underneath (write that meaning as his line, max ~6 words, e.g. "Để boss cho xem."). Anything
viewers must *hear* — explanations, the lesson — is said by Mẹ, Bố or Mía. Mẹ can narrate a scene she is not
in: put `"me": {"visible": false}` in the cast and give her the `say` lines. Real line lengths differ a little between the two, so the
engine automatically pushes later events back when a line would run into the next one.

## Three series (one per time slot)

| `series` | Time | Shape | End card |
|---|---|---|---|
| `hoc-ngoan` — **Mía học ngoan** | 07:00 | Must **explain why**: (1) Mía refuses / does it wrong → (2) show **what happens if she doesn't** (simple, true cause → effect, e.g. the `tooth` close-up set with germs and a cavity, or an "imagine" scene with `fx title` "Nếu không...", "Vài tuần sau...") → (3) she understands and does it right → (4) a `fx tip` card with the exact habit (how often / how long). One clear, true, safe lesson for small kids (`"lesson"`). Scary is fine only as mild cartoon (no blood, no doctors with needles). | `"question"` for parents, e.g. "Bé nhà bạn có chịu ...?" |
| `funny` — **Nhà có Nóc** | 12:00 | A family mess with a twist. Hook → build → twist → Nóc reacts last (a bark line). | e.g. "Tag bố nhà bạn!" |
| `bo-hay-me` — **Bố hay Mẹ?** | 18:00 | Bố and Mẹ handle the same problem in opposite ways (scene for each), Mía/Nóc react. Don't say who is right. **End on a small surprise**, not on a calm moment (e.g. Mẹ falls asleep reading the story, Nóc keeps the ball). | the vote: "Nhà bạn giống Bố hay giống Mẹ?" |

Rules for every episode: 25–45 s, 2–4 scenes, 5–9 short spoken lines (each under ~10 words), the hook in
the first 2 seconds, no violence or danger copied by kids, captions written **for parents**
(not "made for kids"), always kind at the end. Each new episode must be a new situation.

## File format

```json
{
  "id": "hn02-cam-on",                       // = file name without .json
  "series": "hoc-ngoan",
  "title": "Tập 2: Nói cảm ơn",               // shown on the end card
  "lesson": "Say thank you when you get something",
  "caption": "Facebook caption (Vietnamese, 1-2 lines + question + hashtags)",
  "question": "One line on the end card",
  "scenes": [ { scene }, ... ]
}
```

Scene:

```json
{
  "set": "living",          // living | living_door (with bedroom door) | bathroom | kitchen | bedroom | tooth
  "night": true,            // window shows night (default true)
  "length": 12,             // seconds
  "cast": {                 // who is in the scene + how they start
    "me":  {"x": 250, "face": 1, "pose": "hips"},
    "mia": {"x": 640, "face": -1, "hold": "ball"},
    "bo":  {"x": 1350, "face": -1}            // x 1350 or -250 = off screen, ready to walk in
  },
  "events": [ [time, who, what, ...], ... ]    // time = seconds from the start of the scene
}
```

Screen is 1080 wide: left edge x=0, middle 540, right edge 1080. The camera is zoomed in a little (×1.15) and the
floor is lifted so faces stay above the Facebook caption and buttons, so:

- **Stand people between x=170 and x=910** (outside that the frame cuts them). Off screen = below -100 or above 1180.
- **Keep people ~220 px apart** (Mía's buns and Nóc's ears are wide). With 3 people: e.g. 230 / 470 / 720.
- **Falling / lying down** needs ~500 px of free floor on one side (the body falls toward the side with more room).
  A lying person's `x` is where their feet are.
- **Feeding**: give the feeder `"hold": "spoon"` and stand them **within ~250 px** of the eater, then `[t, "mia", "eat", 3]`:
  the spoon goes into the eater's mouth by itself. Someone eating alone gets a spoon + bowl.
- `check` warns about all of these. Fix every warning before pushing.
In `bathroom` everyone stands behind the sink counter (only the top half shows) — use `mia` and `noc` there.

### Start state / `set` values

`x`, `face` (1 = looks right, -1 = left), `pose` (`stand`, `hold`, `raise`, `armsup`, `shrug`, `hips`,
`wave`, `hug`, `cheek` = hand on cheek (toothache)), `hold` (`toothbrush`, `toothbrush_blue`, `bowl`, `spoon`, `phone`, `book`, `ball`, `candy`,
`remote`, `flower`, or `null`), `eyes` (`open`, `happy`, `shock`, `sleepy`, `smug`, `closed`),
`mood` (`smile`, `grin`, `sad`, `flat`, `cry` = tears), `brow` (Mẹ only, 0–1: the raised eyebrow), `sweat` (true/false),
`crown` (Nóc), `chin` (Nóc 0–1, proud), `mood: sad` also works for Nóc (frown), `teeth` (show teeth with `grin`), `visible`, `dy` (move up/down px),
`sit` (Nóc).

### Events

| Event | Meaning |
|---|---|
| `[t, "mia", "say", "Vietnamese", "English"]` | Speak. Subtitles + lip sync are automatic. Optional 6th item = how the voice should read it (e.g. `"bót"` for "boss"). Leave ~0.3 s between lines; if a line runs long, later events move back automatically. |
| `[t, "bo", "walk", x, seconds]` | Walk to x. Also `"run"`, `"tiptoe"` (sneaky). Turns to face the way they go. Footsteps automatic. |
| `[t, "noc", "enter", x, seconds]` / `"exit"` | Walk in (becomes visible) / walk out (hidden at the end). |
| `[t, "mia", "set", {"eyes": "happy", "mood": "grin"}]` | Change any start-state value. |
| `[t, "mia", "face", -1]` | Turn around. |
| `[t, "mia", "shake", 0.6]` | Shake head "no". |
| `[t, "noc", "jump", 0.5]` | Happy hop. |
| `[t, "bo", "fall"]` / `"getup"` | Flop on the floor (tired / shocked) / get back up. |
| `[t, "mia", "brush", 4]` | Brush teeth for 4 s (toothbrush + bubbles + sound). |
| `[t, "mia", "eat", 3]` | Eat with a spoon for 3 s. |
| `[t, "bo", "sleep", 3]` | Fall asleep standing (zzz + snore). |
| `[t, "mia", "point", 2]` | Point forward for 2 s (Mía, Nóc). |
| `[t, "me", "wave", 1.5]` | Wave. |
| `[t, "mia", "hide"]` / `"show"` | Disappear / appear. |
| `[t, "camera", "zoom", "me", 1.7, 2]` | Zoom on Mẹ's face ×1.7 for 2 s (use for reactions). |
| `[t, "fx", "mark", "bo", "!", 1.2]` | Big "!", "?", "!?" over someone's head. |
| `[t, "fx", "sparkle", "mia", 1.5]` | Sparkles + "ting" (clean teeth, good job). |
| `[t, "fx", "hearts", "mia", 2]` / `"zzz"` / `"bubbles"` | Floating hearts / zzz / bubbles. |
| `[t, "fx", "tip", "Line 1", "line 2", 4]` | The lesson card at the bottom (Mía học ngoan). |
| `[t, "fx", "title", "Bố làm thế này...", 2]` | Big text in the middle (e.g. before each side in Bố hay Mẹ?). |
| `[t, "tooth", "set", {"mood": "worried", "germs": 6, "food": true, "cavity": 1, "shine": false}]` | Only in the `tooth` set (inside the mouth): a big tooth with a face. `mood` happy / worried / hurt, `germs` 0–10 green germs (pop in), `food` leftover bits, `cavity` 0–1 black hole (grows), `shine` sparkles. Put a hidden actor in the cast (`{"noc": {"visible": false}}`) to narrate. |
| `[t, "tooth", "brush", 2.5]` | A giant toothbrush sweeps the germs away. |
| `[t, "sfx", "boing"]` | Sound: `ting`, `boing`, `whoosh`, `thud`, `pop`, `jingle`, `snore`, `sad`, `tada`, `ding`. |

Scene changes (circle wipe), background music, end card and the series badge are added automatically.
See `hn01b-vi-sao-danh-rang.json` for a full Mía học ngoan example (with the tooth close-up).
