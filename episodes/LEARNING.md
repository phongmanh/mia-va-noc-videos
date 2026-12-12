# Mía và Nóc — what we've learned (the writer's notebook)

The nightly script writer reads this file **first**, follows "Current rules", and adds to it every night.
Keep it short: merge old log entries into rules instead of letting the log grow forever.

## Realism scorecard (score every new script before pushing; rewrite anything under 14/18)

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
- Story source for now: episodes/STORY_BANK_2.md (10 stories). Use them before inventing new ones; mark used ones below.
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

## Story Bank 2 progress
- [ ] R1 Bí mật của Bố (funny)
- [ ] R2 Sáng thứ Hai, Mía tự làm hết (funny)
- [ ] R3 Mía kể chuyện nhà ở lớp (funny)
- [ ] R4 Bà Nội nói… (funny)
- [ ] R5 Mía khóc lúc năm giờ chiều (bo-hay-me)
- [ ] R6 Ăn cơm với điện thoại (bo-hay-me)
- [ ] R7 Mía nói "Mía ghét Mẹ" (bo-hay-me)
- [ ] R8 Mẹ sẽ về (hoc-ngoan)
- [ ] R9 Tự bưng chén cơm (hoc-ngoan)
- [ ] R10 Ai làm rớt? (hoc-ngoan)

## What viewers like (from state/stats.json)
Not enough data yet. Compare episodes only at a similar age (e.g. 48 h after posting), and per series.
Look at plays, average watch time ÷ length (did people finish it?), likes and comments per 100 plays.

## Nightly log (newest first; one short entry per night)
- 2026-12-04 — Notebook started. Old episodes scored: best fn06, fn11, bm07, bm10, bm12, hn07; weakest fn01–fn03, fn07, bm01–bm05, hn01, hn02, hn04, hn06 (see STORY_BANK_2.md Part 1).
