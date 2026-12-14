# Mía và Nóc — what we've learned (the writer's notebook)

The nightly script writer reads this file **first**, follows "Current rules", and adds to it every night.
Keep it short: merge old log entries into rules instead of letting the log grow forever.

## Realism scorecard (score every new script before pushing; rewrite anything under 14/18)

The scorecard never overrides meaning: a script that fails the `meaning` check in `audit` (below) is not pushed, whatever its score.

| # | Check | 0 | 1 | 2 |
|---|---|---|---|---|
| 1 | **Mía's want** — she wants something specific | none | vague | clear in the first 5 s |
| 2 | **Real cause** — tired, hungry, wants to do it herself, copying, scared | "just naughty" | hinted | shown on screen |
| 3 | **Builds up** — 3 steps that get bigger | 1 beat | 2 | 3 |
| 4 | **Mía sounds 3** — funny from copying, literal logic, time mix-ups, see-through lies, self-talk; no adult wit | adult jokes | mixed | all real |
| 5 | **Change is earned** — Mía pushes back and ends "a bit better", not perfect | instant obey | one push | real struggle |
| 6 | **Parents are real** — both a little right and a little wrong; Bố's flaw is not sleep | cartoon | one-sided | both human |
| 7 | **Nóc is a dog** — acts (begs, steals food, licks, hides, sulks), no catchphrase | talks/teaches | "boss" line | only dog actions |
| 8 | **Hook** — first 3 s is an action or odd picture, no title card repeating the line | title card | line | action |
| 9 | **Real Vietnamese life** — real time of day + a real VN detail (mẫu giáo, ông bà, quỹ đen, đếm tới ba…) | none | one | both |

## Current rules (update these when the log proves something)
- Story banks 1 and 2 are used up. Write new stories: Topic test first, then the Meaning test.
- Ban for now: Bố sleeping/snoring as the joke, "Năm phút nữa", Nóc saying "boss", "Cách của Bố / Cách của Mẹ" title cards in every bo-hay-me.
- Bố hay Mẹ?: both ways work a bit and both cost something; end on the cost or a shared moment, never a winner.
- Teaching: consequence happens the same day and is small; no "vài tuần sau".
- **First 10 seconds (YouTube Studio, 11 Dec 2026: 63% swipe at the start, every hit loses 25–35% between 3 s and 10 s):**
  - Start with `[0.0, "camera", "zoom", "<who>", 1.5–1.6, ~2]` on the face that matters (Mía, or the person/dog the problem is about).
  - Real words in the first 0.5 s, best from Mía. Never open with a sound alone ("Hắt… hắt…", knocks with no line).
  - Seconds 3–10 = an action: Mía acts on her want and it starts to go wrong (runs, grabs, hides, spills). Not an adult asking a question.
  - No full-screen `fx title` before 15 s. A time jump is said in a line ("Một tiếng rồi đó Mía!") or is a plain cut.
- **Explanations must be realistic and reasonable (Liam, 11 Dec)**, not shorter but truer:
  - Said by a parent to Mía in the moment, the way a real Vietnamese parent talks to a 3-year-old. No invisible narrator lecturing viewers, no "Vì sao…?" card with Mẹ talking to the camera.
  - The reason is true and makes sense to a 3-year-old: link it to something she has felt ("Con đang ngủ, ai la lớn bên tai, con sao?") or to the consequence she just saw on screen (lost book, Bố tripping, choking).
  - Mía pushes back with kid logic, and the parent's answer handles that objection ("Nóc hông cắn! Nóc thương Mía!" → "Thương mà. Lúc sợ, Nóc hông kịp nghĩ.").
  - A parent admits their own part when it's true ("Tại Mẹ rượt con chạy. Mẹ cũng sai."). Facts on tip cards must be correct for age 3.
  - Length = whatever the reason needs; cut only repeats.
- **Eating = spoon in the mouth (Liam, 12 Dec).** Every `eat` must show the spoon reaching the eater's mouth. The engine
  does it by itself, and `audit` renders every eating moment and fails if no spoon gets within ~40 px of the mouth.
  Before 12 Dec, eating alone only waved a spoon beside the head and a feeder's spoon was hidden behind Mía's face.
- **Topic test:** write one line "What is a mom of a 3-year-old worried about here?" before the script. Health, safety, separation, school mornings broke out (800–950 views); cute moments with nothing at risk got 1–5.
- **Meaning test — every series, funny too (Liam, 12 Dec: fn15/fn21 had Mía leak family secrets and nobody said why it matters):**
  - Before writing, fill in two lines: *"Mía does ___ because ___ (her real 3-year-old reason)"* and *"A parent watching learns ___"*. No second line → no episode.
  - If Mía does something that isn't okay (leaks a secret, lies, hits, grabs, says a bad word), the story must answer **why it matters** on screen, in the same episode: a parent says it to Mía in the moment, short and true, linked to something she has felt herself ("Hồi con tè dầm, Mẹ có kể cả lớp hông?") or to a cost she can see (Bố embarrassed, Nóc hiding).
  - Mía pushes back with her real reason ("Mà vui mà! Cả lớp cười!"); the answer handles that reason instead of just "Hông được!". A shouted "No!" is never the ending of a lesson.
  - The adult who caused it owns their part (Bố asked her to hide something → "Bố sai."). Don't make Mía the only one who learns.
  - Teach the true rule, not a vague one. Example: secrets → "quà bất ngờ thì giữ, chuyện giấu Bố Mẹ thì nói" (surprises vs secrets, the standard child-safety rule); family stories → "chuyện làm người nhà mắc cỡ thì giữ trong nhà; chuyện vui thì kể".
  - The joke can stay, but it comes after the meaning lands (a callback that shows she understood a little, not perfectly).
  - What makes short family stories land (Bluey creator Joe Brumm; research notes in the project docs): one clear want, a real cost, an emotional turn the viewer feels, and an ending that links back to the start. Cut anything that doesn't serve the meaning.
- **The `meaning` block (since 12 Dec, checked by `audit`, blocks booking).** Every script carries
  `"tags"` and a `"meaning"` block that quotes its own spoken lines: `worry`, `mia_does`, `why_line` (adult),
  `pushback_line` (Mía), `answer_line` (adult, after the push-back), `adult_caused` (true/false),
  `adult_owns_line` (adult, required when `adult_caused` is true), `parent_takeaway`, optional `bad_behavior`.
  `audit` fails if a quote isn't really in the script, is said by the wrong person, the answer comes before the
  push-back, an adult says "đừng nói Mẹ" while `adult_caused` is false, or Mía repeats a bad word more than twice.
  It can't judge if the reason is TRUE: that's the second reader's job.
- **Show the fix more than the mistake** (Cingel et al. 2019: kids copy bad behaviour that fills the screen when the
  fix is short). The bad thing (bad word, hitting, a lie) appears once or twice; the fix gets at least as much time.
- **One repeatable line per lesson** (Daniel Tiger strategy songs). A short phrase Mía says when she learns it and
  again when she uses it ("Giận thì nói: Mía giận rồi!"). Put it in the caption so parents can use it at home.
- **The adult who starts it fixes it on screen, in every series.** A lie on the phone, a hidden snack, a phone at
  dinner, a laugh at a bad word: the adult says "Mẹ sai" / "Bố cười là Bố sai" or visibly changes what they do.
- **Fair tests in "Bố hay Mẹ?".** Both ways are tried in the same kind of situation with the same kind of person
  (never test one way on Nóc: a dog can't understand "trả Mía"). Role-play (Bố plays the friend) is fine.
- **Safety lines never imply a 3-year-old can judge danger.** Mía stops and calls; the adult checks the street,
  the stove, the stranger. No "nhìn trái, nhìn phải" from Mía.
- **Freshness.** Give each script 2–3 `tags` (secret, candy, phone, bo-sleepy…). `audit` prints a NOTE when a nearby
  episode (number within 3, any series) shares a tag. Don't use the same scene shape 3 times in a row in a series.
- **Stakes in 10 seconds.** The parent's worry is visible by second 10, even if the full reason lands later.
- **Second reader (before pushing).** After writing, read each script again *cold*, as a Vietnamese mom of a
  3-year-old, and quote the line that answers each question; any "no" → rewrite:
  (1) what does Mía learn, and is it the true rule for age 3 (check a parenting source: Raising Children Network,
  AAP HealthyChildren)? (2) where is the reason said, would Mía get it? (3) does the answer handle Mía's own
  objection? (4) if an adult caused it, where do they own it? (5) is the bad behaviour shown more than the fix?
  (6) in "Bố hay Mẹ?", is each way tested fairly? Also compare the `lesson` field with the script: every claim in
  it must be shown.
- **Audit step for meaning:** after the picture check, read the script as a parent and answer: (1) what does Mía learn, (2) is the reason said on screen in words a 3-year-old gets, (3) does the parent's answer handle Mía's objection, (4) would a Vietnamese parent agree it's true and kind? Any "no" → rewrite before pushing.

## Lessons from Liam (every lesson sweeps backwards)
Standing rule (Liam, 12 Dec): "always learn and mature" — every mistake he points out becomes a rule here and a check, in every series.
When Liam points out a mistake: (1) write what slipped and WHY (which check was missing), (2) add a rule above and a
check to `audit` or the second-reader list, (3) run it on EVERY unposted episode, booked ones too, and fix or remake
what fails (`state/remake.txt`; set the old YouTube copies to Private by hand), (4) add a row here.

| Date | What Liam saw | Why it slipped | New rule / check | Episodes swept |
|---|---|---|---|---|
| 12 Dec | fn15, fn21: Mía leaks a family secret, nobody says why it matters | `audit` only checked pictures; the writer graded its own script; new rules didn't look back | Meaning test → `meaning` block checked by `audit`; second reader; fair tests; adult fixes it on screen | fn15, fn21 fixed; sweep fixed hn17, fn17 (remade), bm20, bm21, hn20, fn18, fn20; all 21 unposted now have a `meaning` block |
| 12 Dec | Spoon never reached Mía's mouth | eating drew a spoon beside the head | `audit` eating check | all eating scenes |
| 11 Dec | Tip-card text ran past the yellow box | box is fixed width; nobody measured long lines | engine shrinks lines wider than 760 px; still keep tip lines short (~26 chars) and look at the tip frame in the audit picture | hn16, hn17, hn18 shortened; posted hn03/06/10/12/13 left as is (Liam) |
| 11 Dec | Explanations felt unreal | narrator lectures, instant obedience | parent in the moment, real reason, Mía pushes back | — |

## Story Bank 2 progress
- [x] R1 Bí mật của Bố (funny)
- [x] R2 Sáng thứ Hai, Mía tự làm hết (funny)
- [x] R3 Mía kể chuyện nhà ở lớp (funny)
- [x] R4 Bà Nội nói… (funny)
- [x] R5 Mía khóc lúc năm giờ chiều (bo-hay-me)
- [x] R6 Ăn cơm với điện thoại (bo-hay-me)
- [x] R7 Mía nói "Mía ghét Mẹ" (bo-hay-me)
- [x] R8 Mẹ sẽ về (hoc-ngoan)
- [x] R9 Tự bưng chén cơm (hoc-ngoan)
- [x] R10 Ai làm rớt? (hoc-ngoan)

## What viewers like (from state/stats.json)
Not enough data yet. Compare episodes only at a similar age (e.g. 48 h after posting), and per series.
Look at plays, average watch time ÷ length (did people finish it?), likes and comments per 100 plays.

## Nightly log (newest first; one short entry per night)
- 2026-12-13 — fn22 Mía đau bụng (fake-sick, Bố owns the late night), hn22 Thuốc hông phải kẹo (medicine looks like candy, Bố owns leaving it out). Both carry a meaning block; second reader passed.
- 2026-12-14 — hn23 Hông leo ghế (climbs sofa to see Bố, falls; "Muốn coi thì gọi Mẹ bế"; Mẹ owns the sofa by the window), fn23 Mía bận lắm (copies Bố's "bận"; Bố puts phone away), bm23 Bố bế hay tự đi (carry: back hurts + every day; flower game: half an hour late). Audit fixes: tip line said "giường" with no bed, Mẹ/Nóc overlap, Nóc picking a ball with no toybox → starts holding it, "cơm nguội" line with no food.
- 2026-12-04 — Notebook started. Old episodes scored: best fn06, fn11, bm07, bm10, bm12, hn07; weakest fn01–fn03, fn07, bm01–bm05, hn01, hn02, hn04, hn06 (see STORY_BANK_2.md Part 1).
