# How to write a Mía và Nóc episode

Every file in this folder (`episodes/<id>.json`) is one episode. The nightly robot turns it into a
video (`make_episode.py`) and books it on Facebook. Files are used in **file-name order**, per series.

Check a script before pushing it:

```bash
python make_episode.py check episodes/<id>.json          # finds mistakes + times every voice line
python make_episode.py preview episodes/<id>.json 2 9 20  # still frames in out/ to look at
python make_episode.py audit episodes/<id>.json          # story vs screen (see below)
```

### Story audit (required before an episode is posted)

**What the characters say must match what viewers see.** If a line or title talks about toys on the floor,
a ball, a phone, dishes, the bedroom…, that thing must be on screen in that scene: held by someone, on the
floor (`"toys"`), or the set itself. Bad example: "Ai dọn đồ chơi?" with an empty floor; Bố tripping on a
ball that isn't there; a tip card with numbers for the wrong age (Mía is 3).

1. `audit` checks the words automatically. The robot **will not book** an episode with an audit finding.
   If a finding is fine on purpose (the ball is lost, the candy was already eaten), say why in the episode:
   `"audit_ok": {"ball": "the ball is lost: not seeing it is the story"}` (key = the label in the finding).
   A holiday story can carry `"post_on": "2027-02-06"`: it is held until that Vietnam date and posted first in
   its series' slot that day (see LEARNING.md "Holidays").
2. `audit` also saves `out/<id>_audit.png`: one frame for every spoken line and title, with the line under it.
   **Look at every frame** and ask: does the picture show what this line says? Is the right person doing it?
   Is a fact on a tip card true for a 3-year-old? Fix anything that doesn't match, then audit again.
3. **Meaning counts too, not only pictures.** `audit` can't judge this, so you must: if Mía does something that
   isn't okay (leaks a secret, lies, hits, says a bad word…), the episode must say **why it matters** to Mía, in the
   moment, in words a 3-year-old gets, and answer her objection — in every series, funny ones too. See
   "Meaning test" in `LEARNING.md`. Since 12 Dec every script must carry a `"meaning"` block that quotes its own
   lines (the reason, Mía's push-back, the parent's answer, the adult owning their part when an adult caused it,
   and since 15 Dec `mia_uses_line`: Mía using the lesson herself after the answer).
   `audit` checks those quotes are really in the script, said by the right person, in the right order; a missing or
   wrong block **blocks booking**. Then a second reader checks that the reason is true (see `LEARNING.md`).
3b. **New story, lively telling.** Read `episodes/STORIES.tsv` and the `"story"` of every episode first, then give
   yours `"story": {"topic": "<the parent's worry>", "shape": "<the plot/joke engine>"}`. `audit` refuses a topic
   that was already told and a plot shape reused in the same series within 10 episodes.
   Funny episodes are also checked for life (moves, sounds, a laugh, no 10 s of standing still); see `LEARNING.md`.
3c. **Act it, don't retell it.** `"story"` also needs `"event"` (the thing that happens, one line), `"event_scene"` (the number of
   the scene that acts it) and `"event_who"` (everyone in it, e.g. `["mia", "su", "tin"]`). `audit` fails when a friend or the
   school is talked about but never on screen. New episodes also list `"research": ["https://…", "https://…"]`.
   Teaching and Bố hay Mẹ? episodes also give `"method": {"what", "line", "why", "sources"}`: the way of handling it that the
   story teaches, the spoken line that teaches it, why it works, and 2+ of those pages (different sites) that recommend it.
   Every rule and the check that covers it: `LEARNING.md`, "Every shortcoming and its check".
4. **Actions count too, not only things.** If the story teaches an action (cover a sneeze, wash hands,
   brush teeth), the "right way" moment must show that action for real. Never swap in a pose that only
   looks close (`cheek` is not a cover). The audit checks sneezes and coughs: after a line or tip teaches
   "khuỷu tay" / "che miệng", every "Hắt xì!" / "Xì!" / "Khụ!" needs pose `elbow` set before the line.
   If the engine can't draw an action, add the drawing to the engine first, or rewrite the beat.

## The family (never change these)

| Who | id | Personality | Voice |
|---|---|---|---|
| **Bố Ỉn** (Dad, 33) | `bo` | Tired office worker, falls asleep anywhere, pretends to be strict but gives Mía everything | slow, sleepy |
| **Mẹ Heo** (Mom, 31) | `me` | Runs the house, strict about money and rules, loving underneath. Her raised eyebrow stops everyone | normal |
| **Mía** (little girl, 3 — mẫu giáo) | `mia` | Naughty, fast, curious, copies Dad. Two pigtail buns with pink bows, one front tooth, green striped onesie (looks like the page profile picture) | high, cute |
| **Nóc** (brown toy poodle) | `noc` | Tiny but acts like the boss of the house. **Never talks — only barks.** Teddy-bear face, pom-pom ears, red collar + gold bell | barks |
| **Bà Ngoại** (Mẹ's mother, ~65) | `ba` | Southern grandma ("hông", "nè"). Teaches Mía manners ("Nói trống không là hư nha!") but calls Ông short and plain herself. Warm, a little bossy. Grey bun with a hairpin, plum áo bà ba with little flowers, jade bracelet | Mỹ Yến, slow, older |
| **Ông Ngoại** (Mẹ's father, ~68) | `ong` | Easy-going Southern grandpa ("tui", "hả"), a bit afraid of Bà, spoils Mía. Bald top, white side hair, bushy white brows + moustache, cream áo bà ba, khăn rằn scarf | Đức Duy, slow, low |
| **Bà Nội** (Bố's mother) | `ba_noi` | Lives in the countryside. Spoils Mía ("Cháu Bà mà!"), tells on Bố's childhood. Short grey curls, round gold glasses, teal áo bà ba with white dots | Mai Loan, slow, older |
| **Ông Nội** (Bố's father) | `ong_noi` | Lives in the countryside with Bà Nội. Bố's spiky hair gone white, square glasses, little white beard, striped pyjama shirt | Đức An, slow, low |
| **Bơ** (girl next door, 3) | `be_bo` | Mía's neighbour and playmate. Short bob, avocado clip, yellow T-shirt with an avocado | Diễm Trinh, higher |
| **Su** (classmate, girl) | `su` | Bossy when she wants Mía for herself, sorry fast. Two long plaits, lilac dress | Ngọc Huyền, higher |
| **Tin** (classmate, boy) | `tin` | Gentle, loves his ball. Spiky hair, blue T-shirt with a star | Mai Linh, much higher |
| **Cô giáo** (Mía's teacher) | `co` | Kind, notices who is alone. Ponytail, blue blouse, sunflower apron | Diễm Trinh |
| **Chú giao hàng** (delivery man) | `shipper` | Kind and polite, always sends Mía back to Mẹ. A stranger, never a villain. Orange helmet and jacket | Thành Đạt |

The children use Mía's body, so every pose, prop, hug and move works for them. Their voices are a first pick, not yet approved.

Voices: Kokoro-Vietnamese on GitHub (Mẹ = Mai Linh, Bố = Mạnh Dũng, Mía = Thục Trinh, Bà = Mỹ Yến,
Ông = Đức Duy); Edge neural voices and offline Piper voices are the backups.
Bà and Ông live in their own house: use the `living` / `kitchen` sets with a `"Nhà Bà Ngoại"` title, and
don't put them in every episode — they are guests, not the main family.

**Holiday clothes.** On a holiday the family dresses for it. Put `"outfit": "tet"` at the top of the episode; the end
card wears it too. The drawings are in `engine/outfits.py` (people without an entry keep their everyday clothes):

| `outfit` | When | Who wears what |
|---|---|---|
| `tet` | giao thừa, mùng 1–3 Tết | everyone in áo dài; the men and Nóc in khăn đóng, the women and Mía in mấn |
| `nam-moi` | 1 Jan | party clothes, party hats and bow ties |
| `noel` | 24–25 Dec | red / green sweaters, scarves, Santa hats |
| `trung-thu` | rằm tháng Tám | Mía: yellow áo dài + thỏ ngọc ears; Nóc: đầu lân; adults as usual |
| `quoc-khanh` | 30 Apr, 2 Sep | red shirt with the yellow star; Nóc a bandana |
| `vu-lan` | rằm tháng Bảy | everyday clothes + a rose: red (Bố, Mẹ, Mía), white (all four grandparents: their parents have passed away) |
| `khai-giang` | ~5 Sep | only Mía: white shirt, red skirt |
| `valentine` | 14 Feb | Bố and Mẹ match in pink and red; hearts for Mía and Nóc |
| `phu-nu` | 8 Mar, 20 Oct | the women and Mía in áo dài; the men in a neat shirt |
| `nha-giao` | 20 Nov | Mía: light blue áo dài for class |
| `tri-an` | 27 Jul | quiet clothes: white shirts, dark tops; Ông Nội in his uniform with medals. No jokes with the clothes |
| `bo-doi` | 22 Dec | Ông Nội in uniform, medals and mũ cối; Mía and Nóc as little soldiers in mũ tai bèo |
| `sinh-nhat` | a birthday | party hats; add `"birthday": "mia"` (who it is) and that person gets party clothes + a crown |

Change it for one scene (`"outfit"` in the scene), one person (in the cast), or in the middle of a scene
(`[t, "mia", "set", {"outfit": "tet"}]`, e.g. trying on the new áo dài). `null` = everyday clothes. **Clothes must fit
the moment:** sleeping, bathing, cooking and cleaning are done in everyday clothes (Mía's onesie is her pyjamas), so set
`null` there. Hats come off in bed by themselves. `audit` fails an episode whose `post_on` is one of these days if
nobody wears that day's outfit; other holidays (ông Công ông Táo, giỗ Tổ…) are normal-clothes days. Family birthdays
are kept in the project notes, not here (this repo is public).

**Nóc only barks.** A `say` line for `noc` becomes 2–3 small barks, and the subtitle shows "Gâu! Gâu!" with
what he means underneath (write that meaning as his line, max ~6 words, e.g. "Để boss cho xem."). Anything
viewers must *hear* — explanations, the lesson — is said by Mẹ, Bố or Mía. Mẹ can narrate a scene she is not
in: put `"me": {"visible": false}` in the cast and give her the `say` lines. Real line lengths differ a little between the two, so the
engine automatically pushes later events back when a line would run into the next one.

## Three series (one per time slot)

The series only say **what kind of story** goes in each slot. They are not a formula: don't give every
episode the same shape, the same number of scenes, or the same kind of ending.

| `series` | Time | What it's about | End card |
|---|---|---|---|
| `hoc-ngoan` — **Mía học ngoan** | 07:00 | Mía learns one small, true, safe thing, and the viewer understands **why** (what happens if not, shown simply and truly). Scary only as mild cartoon (no blood, no needles). Put the exact habit (how often / how long) in a `fx tip` card somewhere it fits. `"lesson"` = the lesson in English. | `"question"` for parents, e.g. "Bé nhà bạn có chịu ...?" |
| `funny` — **Nhà có Nóc** | 12:00 | A funny family moment from real life. | e.g. "Tag bố nhà bạn!" |
| `bo-hay-me` — **Bố hay Mẹ?** | 18:00 | Bố and Mẹ see or handle the same thing differently. Never say who is right. | the vote: "Nhà bạn giống Bố hay giống Mẹ?" |

Rules for every episode: catch attention in the first seconds, no violence or danger copied by kids, captions
written **for parents** (not "made for kids"), always kind at the end. Each new episode must be a new situation.

## How long: as long as the story needs

There is **no target length**. Let the story decide: a quick funny moment can be 30 s; a story with a change
of heart or a lesson can be 1–2 minutes. Mix them, so the page doesn't feel like the same video every day.

- Only hard limit: **150 s** (`check` gives an ERROR above it; YouTube only keeps videos up to 3 minutes as Shorts).
- Never stretch: no slow pauses, filler lines or repeated jokes to make it longer. If a moment has nothing new,
  cut it. Never squeeze: if a story needs a "why" or a warm ending to mean something, give it the time.
- Lines stay short (under ~12 words, they are subtitles). A longer story has more lines and events, not longer sentences.

Things that often make a story feel real and worth watching (use what fits, never all of them every time):
- a real reason behind what a character does (tired, hungry, scared, copying a grown-up, wanting to help);
- showing what happens instead of only saying it;
- a parent who isn't perfect either;
- a warm moment, a surprise, a callback to the start, or a quiet ending — pick what suits *this* story.
  Nóc doesn't have to have the last line every time, and not every episode needs title cards or a twist.

`fn06-mia-lam-me.json`, `bm07-mia-bi-te.json` and `hn07-do-nong.json` are longer examples of the file format
and timing — **not templates to copy**. Vary the shape.

## File format

```json
{
  "id": "hn02-cam-on",                       // = file name without .json
  "series": "hoc-ngoan",
  "title": "Tập 2: Nói cảm ơn",               // shown on the end card
  "lesson": "Say thank you when you get something",
  "caption": "Facebook caption (Vietnamese, 1-2 lines + question + hashtags)",
  "question": "One line on the end card",
  "outfit": "tet",                            // optional: holiday clothes, see "Holiday clothes" above
  "scenes": [ { scene }, ... ]
}
```

Scene:

```json
{
  "set": "living",          // living | living_door (with bedroom door) | bathroom | kitchen | dining | bedroom | garden | que | lop | tooth
  "night": true,            // window shows night (default true)
  "window": "sofa",         // living / living_door only: the window sits right behind the sofa (for climbing
                            // up to look out, or "the sofa is by the window"); default "left" (far wall)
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
  the spoon goes into the eater's mouth by itself (drawn over the eater's face). The eater may hold a bowl or phone
  in the other hand. Someone eating alone (holding nothing, or a spoon) scoops from the bowl/plate into their own
  mouth. Someone holding something else (phone, bowl…) with no feeder next to them can't eat: `audit` reports
  "the spoon never reaches the mouth" / "no spoon on screen" — give them a feeder or take the thing away.
- `check` warns about all of these. Fix every warning before pushing.
### The right place for what happens

**Put every moment in the place it would really happen**, with the things it needs. Viewers notice when it's wrong.

**Always give a moment enough things to look real (Liam's rule).** Before writing a scene, ask: what would
really be there? Eating together → people sitting at a table on chairs with food (`dining`); brushing → sink +
toothbrush; a messy room → toys on the floor; a gift → the gift in someone's hands. If the engine can't draw
something the moment needs, **don't write the scene without it**: add the drawing to the engine first (and
check it with `preview`), or change the moment to one the engine can show. Standing people "eating" in front
of an empty table is a mistake.

| What happens | Set |
|---|---|
| Sleeping, bedtime, waking up, a bedtime story, scared at night | `bedroom` (there is a bed). Bố's nap can be on the sofa in `living`. |
| Playing outside, ball games, watering flowers, running around, a neighbour at the gate | `garden` (house front, fence, tree, flowers, grass; `"night"` works too) |
| A meal at the table (family dinner, eating together) | `dining`: everyone sits on a chair behind the dinner table (rice pot, fish, nước mắm, vegetables on it). Nóc stands on the floor in front of the table. People who walk in or out walk standing, then sit when they stop. Keep people ~220 px apart, between x=170 and 910. |
| At school: playing with classmates, the teacher, drop-off and pick-up | `lop` (Lớp Mầm: blackboard, shelf, foam tiles, door on the right) |
| At Ông Bà Nội's home in the countryside | `que` (tiled house, rice field, coconut tree, brick yard) |
| New Year countdown, fireworks, looking over the city | `ban_cong` (balcony at night: city roofs, a tower with a big screen, railing) |
| Cooking, hot things, feeding Mía with a spoon | `kitchen` |
| Brushing teeth, washing hands, bath | `bathroom` |
| Playing with toys, TV, the phone, someone at the door | `living` / `living_door` |

- A `sleep` of 2.5 s or more must be in the `bedroom` or `living` (the audit reports it anywhere else).
- Someone lying in bed awake: `"inbed": true` in the cast. Get out with `[t, "mia", "set", {"inbed": false}]` (or in
  with `true`); it is animated. Two people can be in the bed at once.
- In the bedroom the bed covers x ≈ 150–790. While someone is in bed, keep standing people at x ≥ 820 (or briefly
  in front of the foot of the bed) so they don't hide the sleeper's face. On the sofa (x ≈ 500–1020) do the same:
  stand at x ≤ 350.

### Video call (someone far away)

`"call": ["mia"]` in a scene turns the whole screen into the phone: the scene shows the people far away, and the
people at our end (one or two, `["mia", "noc"]`) are in a small picture at the bottom left. Put them in the cast with
`"visible": false`; they still talk (lip sync), change `eyes` / `mood` / `pose` and wear their outfit. Stand two people
at x 430 and 720, one at 560. Cut back to the `living` set to show our family holding the phone.

```json
{ "set": "que", "night": false, "length": 12, "call": ["mia"],
  "cast": { "ba_noi": {"x": 440}, "ong_noi": {"x": 700, "face": -1}, "mia": {"visible": false, "eyes": "happy"} }, "events": [] }
```

### Toys on the floor (+ toy box)

If the story is about toys or a messy room, **show the mess**: give the scene a `"toys"` list. They sit on the floor
behind people's feet. Optional `"toybox": x` draws a toy box (put it in a gap, ~200 px wide).

```json
"toybox": 720,
"toys": [ {"item": "blocks", "x": 350}, {"item": "car", "x": 170, "tilt": -8},
          {"item": "teddy", "x": 560, "hidden": true} ]      // hidden = not on the floor yet
```

Toys: `ball`, `book`, `blocks`, `car`, `teddy`, `duck` (+ `candy`, `remote`, `flower`, `phone`). Toy numbers start at 0.
Events: `[t, "toys", "tidy", 1]` the toy hops into the toy box (or pops away if there is none);
`[t, "toys", "mess", [2, 3, 4], 0.15]` toys pop back onto the floor (list = one after another, 0.15 s apart).
`"all"` instead of a number = every toy. Pop sounds are automatic. Have someone walk to a toy just before it is tidied.

### The front door and a delivery

`"front_door": true` (or `"open"`) in `living` or `garden` draws the house's front door on the right; `[t, "door", "open"]` /
`"close"` moves it. In `living`, someone on the doorstep starts with
`{"x": 835, "face": -1, "dy": -315, "in_door": "reach"}`: only the open part of the doorway shows them, and their arm comes into the
room. To send Mía out: run to x 850, open, `set {"in_door": true, "dy": -300}`, run to 620, `hide`. `"bike": 230` in `garden` parks the
delivery scooter. Things: `parcel` (hold or floor). Doorbell: `[t, "sfx", "ding"]`.

### Finger food and Nóc's bowl

`hold` `banana` (peel still on), `banana_half` (a piece, no peel) or `banana_peel` (only the peel): a child holding a banana and
told to `eat` bites it, no spoon needed. `"food": "fruit"` in a `dining` scene puts a banana plate on the table instead of dinner.
Floor toy `dog_bowl` = Nóc's own bowl; put it ~135 px in front of him and `[t, "noc", "eat", 5]` bends his head down to it.
Keep children 400 px away while he eats. `sfx growl` = his low warning.

### A jigsaw puzzle (something hard to finish)

`"puzzle"` in a scene stands a big wooden jigsaw on the floor. The loose piece is really in Mía's hand: it bumps against
the board, gets turned, thrown, put down, and drops into its place. Pictures: `noc` (2 x 2), `family` (3 x 2, Bố's head is place 0).

```json
"puzzle": {"x": 680, "picture": "noc", "cols": 2, "rows": 2, "cell": 140,
           "pieces": [{"k": 0, "at": "mia", "ang": 180}]}      // only the loose pieces; ang 0 = the right way up
```

Stand Mía ~250 px left of it, a grown-up ~225 px right. Events (last value = seconds, sounds are automatic):
`[t, "puzzle", "try", 0, "mia", 1.6]` it does not go in and comes back to her hand; `"turn", 0, 90` turn it (degrees);
`"fit", 0, "mia"` it goes in (`check` fails if it is still turned the wrong way); `"take", 0, "bo"` take it from the board,
the floor or a hand; `"throw", 0, x` / `"down", 0, x` throw it / put it down calmly. More: `engine/puzzle.py`.

In `bathroom` everyone stands behind the sink counter (only the top half shows) — use `mia` and `noc` there.

### Start state / `set` values

`x`, `face` (1 = looks right, -1 = left), `pose` (`stand`, `hold`, `raise`, `armsup`, `shrug`, `hips`,
`wave`, `hug` = a real hug: the engine steps them in to the nearest person within 330 px (whoever hugs back first, then the
side they look at), wraps both arms around, turns both heads toward each other, and a grown-up bends down to a child; both with `hug` = they meet halfway. Nobody
near = arms open ("come here"). Add `"with": "mia"` to choose who. Only for real hugs and carrying (child with `"dy": -120`), `cheek` = hand on cheek (toothache) — **never** a stand-in for covering the mouth,
`elbow` = sneeze/cough into the elbow, right sleeve over nose and mouth (all people, not Nóc),
`call` = voice call, phone pressed to the ear; needs `"hold": "phone"` (all people, not Nóc). Keep pose `hold` for video
calls, photos, games and watching), `hold` (`toothbrush`, `toothbrush_blue`, `bowl`, `spoon`, `phone`, `book`, `ball`, `candy`,
`remote`, `flower`, `candle` (memorial candle), `car`, `duck`, `bauble`, `drum`, `parcel`, or `null`), `eyes` (`open`, `happy`, `shock`, `sleepy`, `smug`, `closed`),
`mood` (`smile`, `grin`, `sad`, `flat`, `cry` = tears, `angry` = brows down and red cheeks, children only), `brow` (Mẹ only, 0–1: the raised eyebrow), `sweat` (true/false),
`crown` (Nóc), `chin` (Nóc 0–1, proud), `mood: sad` also works for Nóc (frown), `teeth` (show teeth with `grin`), `visible`, `dy` (move up/down px),
`sit` (Nóc), `outfit` (holiday clothes, or `null`).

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
| `[t, "ba", "laugh", 1.5]` | Laugh: eyes shut, big grin, little bounce, and their own laugh voice (Bố "Ha ha ha!", Mía "Hí hí hí!", Ông "Hà hà hà!", Bà "Hì hì hì!"; Mẹ and Nóc laugh silently). Optional 5th item = other laugh words, e.g. `[t, "ong", "laugh", 1.5, "Khà khà khà!"]`. No subtitle. Use it for real laughs, not after every line. |
| `[t, "bo", "fall"]` / `"getup"` | Flop on the floor (tired / shocked) / get back up. |
| `[t, "mia", "brush", 4]` | Brush teeth for 4 s (toothbrush + bubbles + sound). |
| `[t, "mia", "eat", 3]` | Eat with a spoon for 3 s. |
| `[t, "bo", "sleep", 3]` | Sleep (zzz + snore). 2.5 s or more: in the `bedroom` they get into the bed under the blanket, in the `living` room they lie on the sofa, and they get up again when it ends. Shorter: nodding off where they stand. |
| `[t, "mia", "point", 2]` | Point forward for 2 s (Mía, Nóc). |
| `[t, "me", "wave", 1.5]` | Wave. |
| `[t, "mia", "hide"]` / `"show"` | Disappear / appear. |
| `[t, "camera", "zoom", "me", 1.7, 2]` | Zoom on Mẹ's face ×1.7 for 2 s (use for reactions). |
| `[t, "mia", "climb", "sofa", 0.8]` | Really climb up and stand on the sofa seat (living / living_door), with a hop. `"down"` climbs back down; a `fall` from the sofa drops to the floor first. Never fake climbing with `"dy"`: `audit` fails anyone up in the air with nothing under them (a child is fine only if an adult right next to them has pose `hug` or `armsup` = lifting). |
| `[t, "fx", "outside", "bo", 1.5, 3]` | Bố rides home on his motorbike and waves, seen through the sofa window (needs `"window": "sofa"`): arrives in 1.5 s, stays 3 s, then is gone. End it before Bố walks in, or he is in two places. A line like "Thấy Bố chưa?" / "Bố về rồi!" next to the sofa window needs this. |
| `[t, "fx", "mark", "bo", "!", 1.2]` | Big "!", "?", "!?" over someone's head. |
| `[t, "fx", "sparkle", "mia", 1.5]` | Sparkles + "ting" (clean teeth, good job). |
| `[t, "fx", "hearts", "mia", 2]` / `"zzz"` / `"bubbles"` | Floating hearts / zzz / bubbles. |
| `[t, "fx", "steam", "mia", 1.5]` | Steam puffs: very angry (use with mood `angry`). |
| `[t, "fx", "tip", "Line 1", "line 2", 4]` | The lesson card at the bottom (Mía học ngoan). |
| `[t, "fx", "title", "Bố làm thế này...", 2]` | Big text in the middle (e.g. before each side in Bố hay Mẹ?). |
| `[t, "tooth", "set", {"mood": "worried", "germs": 6, "food": true, "cavity": 1, "shine": false}]` | Only in the `tooth` set (inside the mouth): a big tooth with a face. `mood` happy / worried / hurt, `germs` 0–10 green germs (pop in), `food` leftover bits, `cavity` 0–1 black hole (grows), `shine` sparkles. Put a hidden actor in the cast (`{"noc": {"visible": false}}`) to narrate. |
| `[t, "tooth", "brush", 2.5]` | A giant toothbrush sweeps the germs away. |
| `[t, "toys", "tidy", 0]` / `"mess"` | Put a floor toy away / drop it back (see *Toys on the floor*). |
| `[t, "fx", "countdown", 10]` | Only in `ban_cong`: the tower's big screen shows this number until the next one. One event per number, each at the same time as the line that says it. `0` = the new year (then the text to show, e.g. `"2027"`; a clock like `"0:15"` shows later that time has passed). |
| `[t, "fx", "fireworks", 13]` | Only in `ban_cong`: fireworks for 13 s, with their bangs. Keep a few seconds without lines so the whole sky is seen. |
| `[t, "sfx", "boing"]` | Sound: `ting`, `boing`, `whoosh`, `thud`, `pop`, `jingle`, `snore`, `sad`, `tada`, `cheer` (people in the street), `ding`, `growl`. |

Scene changes (circle wipe), background music, end card and the series badge are added automatically.
See `hn01b-vi-sao-danh-rang.json` for a full Mía học ngoan example (with the tooth close-up).
