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
- **Act it, don't retell it (Liam, 27 Dec: hn29 is about Bơ, bm27 about Su and Tin at school, and none of them was ever
  on screen).** The thing the story is about happens in front of the viewer: in its real place, with everyone who is in it.
  - Before writing, say the main event in one line, then fill `"story"`: `event`, `event_scene` (1, 2…) and `event_who`.
    Write that scene first. At home, the characters may refer to it in one line; they never explain a scene we did not see.
  - A friend who is named has a face: Bơ (`be_bo`, next door), Su (`su`) and Tin (`tin`) from class, cô giáo (`co`).
    A school story has a scene in `lop`. A new place or person: draw it first (`engine/friends.py`), or choose another story.
  - The other child acts and answers too (asks, gets sad, walks off, comes back), so the viewer sees the feeling before
    a parent names it. The ending goes back to the same place: Mía uses the lesson with the friend, not in a rehearsal.
  - No narrator: whoever explains is in the picture.
  - When children leave someone out: the teacher notices and comforts, and names the rule ("Lớp mình ai cũng được chơi");
    the child who excludes is never "bad" (NAEYC, relational aggression in preschool).
- **Research is listed.** Every new episode has `"research": [links]`, 2+ pages you really opened, 1+ Vietnamese when there is one.
- **Read first, decide after (Liam, 27 Dec: "research carefully from many sources, then decide").** The way of handling it
  that a story teaches is never your own idea. Read several sources about that exact step, compare the ways, and take the one
  most of them recommend for age 3. Write it in `"method"`; when sources disagree or only cover older children, say so to Liam.
- Story banks 1 and 2 are used up. Write new stories: Topic test first, then the Meaning test.
- Ban for now: Bố sleeping/snoring as the joke, "Năm phút nữa", Nóc saying "boss", "Cách của Bố / Cách của Mẹ" title cards in every bo-hay-me.
- Bố hay Mẹ?: both ways work a bit and both cost something; end on the cost or a shared moment, never a winner.
- **Voice call = phone at the ear** (pose `call`); pose `hold` only for video calls, photos, games, watching (Liam, 25 Dec).
- **A hug touches** (pose `hug`): bodies together, arms around, heads turned to each other (not to us), a grown-up bends down to the child. Give both people the pose when both hug. Never use `hug` for hiding or as a general gesture (Liam, 26 Dec).
- **Bố hay Mẹ? still answers Mía (Liam, 15 Dec: bm18 "Nhường hay chơi thiệt" explanation not reasonable).**
  "No winner" is about Bố vs Mẹ, never about the child. Even when the parents disagree:
  - the reason is said **to Mía**, tied to her own life ("Ở lớp chơi banh, bạn có nhường con hông?"), not only
    adult-to-adult ("Lâu lâu phải thua chứ anh" is a parent opinion, not a reason she can use);
  - the answer replies to her exact words (she says "Mẹ ăn gian!" → "Mẹ hông ăn gian. Mẹ ném thiệt đó con.");
  - never end on the adults not knowing ("Em cũng hông biết") or a gag that skips the lesson; `audit` now flags
    an adult "hông biết" in the last 4 lines;
  - the ending shows Mía using it (`mia_uses_line`), ideally the one repeatable line.
  - When there is a real middle way that parenting sources agree on, show it; the open question for viewers stays
    in the caption.
- **Winning and losing — "Chơi là có thắng, có thua" (Liam, 15 Dec; read before any game / competition story).**
  What the sources agree on (Triple P "good sport"; Unimelb Pursuit "It's OK for kids to lose"; Psychology Today
  "Winning and losing"; VnExpress "Dạy con chấp nhận thất bại"; Raising Children Network "fair play"):
  - Letting a 3-year-old win *sometimes* is fine; letting her win *every time* makes losing to friends much harder later.
  - Kids learn to lose from watching adults lose well, not from lectures: the adult loses for real and says it
    ("Bố thua rồi, hơi buồn. Mía ném hay quá! Chơi lại nha!").
  - Name the feeling, allow it, limit the behaviour: "Thua thì buồn, Mẹ biết" — but no throwing, no "ăn gian!".
  - Praise effort and near misses ("Suýt vô rồi!"), not only wins; level the game fairly (stand closer) instead of
    faking a miss.
  - The reason a 3-year-old feels: "Mía thắng hoài thì bạn thua hoài. Bạn có vui hông?" (empathy for the loser).
  - Already told in bm18 (posted, not rewritten): a new game story needs a different situation AND a different
    shape (see STORIES.tsv).
- **Angry because it won't work (Liam, 27 Dec; read before any "can't do it" story).** Sources in hn35 `"research"`:
  - Order: name the feeling, stay close and wait, then one small step. Explaining comes after calm (Raising Children, VnExpress).
  - A break, then back to the task (Zero to Three: a hug, then return; Sesame: walk away and try later). Calming things lower
    anger, things that get the body going mostly don't (154 studies, mostly not about small children). No source says "shake it off"
    is the way for a task that won't work. Raising Children: don't push "take deep breaths" in the middle of the anger.
  - Don't take over: 4–5-year-olds gave up sooner after an adult finished the puzzle for them (Leonard 2021). No "Dễ ợt mà!".
  - "Chưa được", not "dở" (Sesame: "not yet"). Praise the trying. Finishing tomorrow is fine.
  - Told in hn35 (puzzle). Near it: hn21 (say it, don't hit) and hn33 (ask in words): pick another problem next time.
- **Someone at the door (27 Dec; read before any door / stranger story).** Sources in hn38 `"research"`:
  - Age 2–4: one rule for everyone, no judging who is safe: don't open, get Mom or Dad; opening is a grown-up's job (Home Safe
    Education; Everymum: visiting family and deliveries too; UPO: people can pose as delivery men).
  - A face or a name she knows is still someone we don't know well (Kidpower). Calm voice, no "stranger danger", the visitor is kind.
  - Told in hn08 (a knock, unknown voice) and hn38 (delivery man she sees every day, Mẹ had sent her to the door): not a third time.
- **Nóc and food (27 Dec; read before any story where Nóc eats, begs or steals food).** Sources in hn37 `"research"`:
  - A child never takes food back from the dog and never teaches him to "share": she leaves him alone and calls a grown-up
    (Raising Children, RCH, KidsHealth). Even a small, kind dog may guard food. Don't show a child reaching for it as cute or right.
  - Keep the dog away from children's meals and snacks; a grown-up feeds him. Don't punish a growl (ASPCA): it is a warning.
  - Food on screen must be safe for him: plain banana, apple without seeds, carrot are fine; grapes, raisins and chocolate are not (AKC, hn28).
  - Told in hn37 (leave him alone while he eats). Near it: hn18 (sleeping dog), hn28 (no candy), bm29 (gentle hugs).
- **Holidays (Liam, 23 Dec: "know the Vietnamese festivals and write stories for that time").** Before choosing
  ideas, look at the calendar below. Any holiday in the next 5–21 days gets a story in the series that fits
  (Tết dọn nhà / lì xì / chúc Tết, Trung thu lồng đèn, 1/6 Thiếu nhi, 8/3 & 20/10 tặng Mẹ, Vu Lan, khai giảng…).
  Give it `"post_on": "YYYY-MM-DD"` (Vietnam date): the booking robot holds it until that day and posts it
  in its series' slot on that day, ahead of the queue. Write it at least 4 days early (posts are booked 3 days
  ahead). Held episodes don't count toward the "4 waiting" of a series. Everything said must still be on screen
  (no peach blossom, lantern or envelope props yet: say what the engine can show, or let the title card carry it).
  **Dress for the day (Liam, 24 Dec: "consider change the characters' clothes to match").** Every holiday episode sets
  `"outfit"` (`tet`, `nam-moi`, `noel`, `trung-thu`, `quoc-khanh`, `vu-lan`, `khai-giang`,
  `valentine`, `phu-nu`, `nha-giao`, `sinh-nhat`; table in README "Holiday
  clothes"). Everyday clothes for scenes of sleeping, bathing, cooking or cleaning, and for the days before the holiday.
  **Research the day deeply before writing (Liam, 24 Dec: "MUST deeply investigate to write good story").** On top of the
  parenting sources for the lesson, read at least 3 sources about the day itself (2+ Vietnamese) and answer in your notes:
  (1) what is remembered or celebrated, and since when; (2) what do families and preschools really do that day;
  (3) what does a 3-year-old see and misunderstand (that is the story's want); (4) what must stay respectful. If a
  source and your memory disagree, trust the source; never state a fact you did not read. List the sources in the
  commit. A story that would work on any other day fails: the day must cause the plot.
  **1 January is not Tết (Liam, 28 Dec).** Vietnam's main New Year is the lunar one (Tết ta). 1 January is Tết Dương lịch: one
  day off by law, fireworks at midnight in the big cities, no lì xì, no áo dài, no "mùng 1" (that means the lunar date). A
  1 January story says "1 tháng 1" / "Tết Dương lịch" and that Tết ta is still to come.
  Calendar to end 2027 (lunar days worked out for UTC+7): 1 Jan Tết Dương lịch · 30 Jan ông Công ông Táo ·
  5 Feb giao thừa · 6 Feb mùng 1 Tết · 20 Feb rằm tháng Giêng · 8 Mar · 16 Apr giỗ Tổ · 30 Apr–1 May ·
  14 Feb Valentine · 1 Jun Thiếu nhi · 9 Jun Đoan Ngọ · 28 Jun Gia đình VN · 27 Jul Thương binh Liệt sĩ · 16 Aug Vu Lan · 2 Sep · ~5 Sep khai giảng ·
  15 Sep Trung thu · 20 Oct · 20 Nov · 22 Dec Quân đội NDVN · 24–25 Dec Noel.
- **Research notes: 27/7 and 22/12 (24 Dec; read before writing either story, then research further).**
  - *27/7 Thương binh Liệt sĩ:* first held 27/7/1947 in Đại Từ, Thái Nguyên, for wounded soldiers; "Thương binh, Liệt sĩ"
    since 1955 (Nhân Dân). People bring incense, flowers and candles to martyrs' cemeteries (Báo Lào Cai); young people cook
    a "bữa cơm tri ân" for a veteran's family, and one veteran said what he valued most was their affection (Tiền Phong).
  - *22/12 Quân đội Nhân dân:* 34 fighters under Võ Nguyên Giáp in a Cao Bằng forest, 22/12/1944 (Hà Tĩnh portal); also
    Ngày hội Quốc phòng toàn dân since 1989 (Báo Đầu tư). Preschools visit soldiers: they watch drills, carry relief
    goods to a pretend flood zone, make cơm nắm and muối đậu (Nhân Dân). Veterans in uniform and medals tell short
    stories, "Grandparents tell, grandchildren listen" (Báo Gia Lai).
  - *For age 3:* gratitude and helping, not war. Link it to someone she knows ("like grandpa, who was in the Army") and
    to other helpers (Zero to Three); no history lesson, no violent pictures, "we remember with love" (Aussie Childcare
    Network). So: no shooting games, no enemies, no wounds shown; 27/7 has a quiet ending and no gag on the soldiers.
  - A grown-up holds the lit `candle`; Mía brings the flower.
- **Never repeat a story (Liam, 15 Dec).** Before writing, read `episodes/STORIES.tsv` (every episode's topic and
  plot shape, up to 15 Dec) and the `"story"` block of every later episode, pick a topic nobody has told, and give
  your script `"story": {"topic", "shape"}`. `audit` refuses a repeated topic, and
  the same shape in the same series within 10 episodes (fn13/fn15/fn21 were all "Mía leaks a secret"; fn14/16/17/23
  were all "Mía copies an adult's words and it backfires"). Changing the situation is not enough; change the engine.
- **Funny episodes need atmosphere (Liam, 15 Dec: "tạo nó có không khí hơn").** fn01–fn08 were acted (10–38 moves a
  minute); fn17–fn23 had become talks with people standing still for 17–24 s. For `funny`, `audit` now asks for:
  no stretch over 10 s without a movement, gesture, sound, effect or camera move; at least 8 movements a minute;
  2+ sound effects; at least one real laugh. Good sources of life: Nóc acting like a real poodle (runs circles,
  rolls over, hides, steals food, barks at the door), the garden, someone walking in, a chase, a physical callback.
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
  `adult_owns_line` (adult, required when `adult_caused` is true), `mia_uses_line` (Mía, after the answer:
  she uses what she learned, since 15 Dec), `parent_takeaway`, optional `bad_behavior`.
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
  (6) in "Bố hay Mẹ?", is each way tested fairly, and is the reason said TO Mía? (7) where does Mía use it?
  (8) is this story or its plot shape already in STORIES.tsv? (9) funny: would it still be fun with the sound off?
  (10) with the sound off, can you see what happened, where, and to whom? Also compare the `lesson` field with the script: every claim in
  it must be shown.
- **Audit step for meaning:** after the picture check, read the script as a parent and answer: (1) what does Mía learn, (2) is the reason said on screen in words a 3-year-old gets, (3) does the parent's answer handle Mía's objection, (4) would a Vietnamese parent agree it's true and kind? Any "no" → rewrite before pushing.

## Lessons from Liam (every lesson sweeps backwards)
Standing rule (Liam, 12 Dec): "always learn and mature" — every mistake he points out becomes a rule here and a check, in every series.
When Liam points out a mistake: (1) write what slipped and WHY (which check was missing), (2) add a rule above and a
check to `audit` or the second-reader list, (3) run it on EVERY unposted episode, booked ones too, and fix or remake
what fails (`state/remake.txt`; set the old YouTube copies to Private by hand), (4) add a row here.

| Date | What Liam saw | Why it slipped | New rule / check | Episodes swept |
|---|---|---|---|---|
| 30 Dec | bm32 (posted): pauses for no reason, up to 20 s with nobody talking | scene lengths and start times are guesses; the engine only moved lines that were too long, never closed the holes. The 28 Dec fix cut empty scene ends, but only for scripts still waiting: bm32 had been rendered on 27 Dec and nobody listed the videos already booked. `audit` measured quiet time only for `funny`, and only from the script | the engine closes pauses over 0.8 s where nothing happens (`close_gaps`); `audit` check `silence` (over 3 s without voice, sound or real movement) in every series, on the real voice lengths; `RULES` date in the engine: the robot lists booked videos made before the newest rule. Rule: a sweep covers the **rendered, booked videos** too, not only the scripts | 31 Dec: all 19 booked or waiting episodes pass; bm36 (one more line, its title stays after 15 s) and bm39 (one jump) were touched. fn34, bm34, fn35, hn33 were rendered before 28 Dec and went out with the long pauses |
| 30 Dec | bm32 (posted): "nói to vậy" is said like English "too" | the phonemizer reads word by word and looks a lone "to" up as English; also no, bay, leo, bin, may, ban, lung, y, e, a, an, im. `audit` reads the text, never how it sounds | `voice.phonemize` asks for the Vietnamese reading, `READ_AS` for the few left (alô, pin, noel, hihi); `audit` check `voice` | every line of every episode: no word left; booked bm33, fn36, hn34 say "to" and need a remake |
| 28 Dec | bm33 (not posted): Mẹ stands still for a long time; the countdown and the fireworks are only talked about | scene lengths were guessed and nothing cut the empty end (Mẹ alone for 8 s after all ran out); no scene could show fireworks | Set `ban_cong` + fx `countdown` / `fireworks`; the engine ends a scene 1.5 s after the last action (`trim_tails`); `audit` notes anyone still for over 10 s. Rule: the moment the story is about is on screen, and everyone in the picture has something to do | bm33 rebuilt; empty ends are cut in 10 waiting episodes (bm35, bm36, bm38, fn36, fn37, fn38, hn34, hn36, hn37 and bm33) |
| 28 Dec | bm33 (not posted): 1 January called "mùng 1" and "năm mới thiệt", nothing about Tết ta or the one day off | the calendar listed the date but not what kind of day it is; `audit` only looked at the clothes | Rule "1 January is not Tết"; `audit` check `new year` on 1 Jan episodes | bm33 fixed; no other episode talks about the new year |
| 27 Dec | hn35 (not posted): "Why shake?" Mía calms down by shaking like Nóc | the writer read sources for the problem, not for the answer, and filled the gap with its own idea; `audit` only counted links | `"method"` block: what is taught needs 2+ different sites that recommend it; `audit` check `method` | hn35 rewritten (put it down, a break with a hug, try again); bm37 lists 6 pages, starts at bm38 |
| 27 Dec | hn29 (posted): Mía shows off to Bơ, who is never seen; bm27: a school story only talked about at home. Also: "make rules for all the shortcomings, checked when creating" | the engine had no other children and no classroom, so writers kept friends "off screen"; `audit` checked things, never people | Bơ, Su, Tin, cô giáo + set `lop`; `audit`: retold, opening, narrator, tip length, first frame, research; notes: same skeleton, holiday with no story. All rules and their checks: the table below | all unposted + booked: only bm27 failed (rewritten with 2 classroom scenes); posted ones (hn29, fn15…) left as they are |
| 26 Dec | Hugs: arms straight out to the sides, a step apart, nobody touches | pose `hug` was only two arm angles; `audit` never looked at contact between two people | Engine draws a real hug (step in, arms around, bend down, carry); `audit` hug check: nobody hugs the air, a line about "ôm" needs a hug. Rule: when two people touch in the story, look at the frame and check they really touch. 27 Dec: Liam saw both faces still looking at us, so the heads now turn to each other (`turn_face`). Again on 27 Dec (bm27, teacher and Tin): a half turn still looks at us and the arm was 1.5 times too long, so heads now turn fully to the side, the grown-up kneels, arms are capped. Rule: check where people look, and look at a frame close up before showing it | 33 hug scenes in 25 episodes looked at; posted and booked ones (up to bm32, 30 Dec) left as they are; every episode made later gets the new hug |
| 25 Dec | bm28 (posted): Bố and Mẹ talk on the phone but hold it out in front, not at the ear | the engine had one phone pose (arm out); `audit` only checked that a phone was on screen, not how it was used | Voice call = pose `call` (phone at the ear); video call, photo, game = pose `hold`. `audit` phone check. Rule: a thing must be **used** the way people really use it, not only be on screen | every episode: fn32 (booked 28 Dec) fixed; posted fn09, fn14, fn15, fn17, bm28 also fail, left as they are |
| 24 Dec | Holiday episodes: everyone still in everyday clothes (Noel bm26b) | characters had one fixed set of clothes; the holiday rule only covered the story | `engine/outfits.py` + `"outfit"`; `audit` outfit check on dress-up days | bm33 (1 Jan) dressed; bm26b already posted, left as is |
| 21 Dec | hn23 (posted): Mía "leo lên coi" but floats in mid-air in front of the sofa; window far away; nothing outside; "ghế sát cửa sổ" not true on screen | engine had no climb, only `dy`; `audit` checked things (ball, candy) but not actions (leo) or places (cửa sổ) | Climbing and looking out must be real: `climb` verb, `"window": "sofa"`, `fx outside`; `audit` climb check (nobody floats, "leo/trèo" needs a climb, "sát cửa sổ" needs the sofa window, "thấy Bố" at the window needs someone outside, nobody in two places). Rule: every action a line names (leo, ngồi, nằm, chạy…) must be done on screen, on a real thing | all unposted + booked episodes: only hn23 fails (posted 21 Dec, left as is, Liam) |
| 15 Dec | Fun episodes feel flat; same stories again | no check for liveliness; no list of told stories, writer only compared the last 3 tags | `lively` check for funny; `STORIES.tsv` + `story` check (topic once, shape not within 10) | fn21 (3rd leaked secret) and fn23 (4th copied words) removed before posting; fn22 livened up; new fn24 "Nóc ơi, ngồi!"; posted/booked ones left (fn18, fn19 fail lively, already made) |
| 15 Dec | bm18 "Mía muốn luôn thắng": explanation not reasonable (posted) | why was said Mẹ→Bố, not to Mía; answer "Thua thì chơi lại" ignored her "Mẹ ăn gian!"; ending "Em cũng hông biết" + Nóc gag; "no winner" rule read as "no answer" | bo-hay-me still answers Mía; `mia_uses_line` required by `audit`; `audit` flags an adult "hông biết" in the last 4 lines; win/lose research notes | bm18 left as posted (Liam: don't rewrite public episodes); bm20 already made, left as is (no remakes, Liam 16 Dec); all unmade have `mia_uses_line` |
| 12 Dec | fn15, fn21: Mía leaks a family secret, nobody says why it matters | `audit` only checked pictures; the writer graded its own script; new rules didn't look back | Meaning test → `meaning` block checked by `audit`; second reader; fair tests; adult fixes it on screen | fn15, fn21 fixed; sweep fixed hn17, fn17 (remade), bm20, bm21, hn20, fn18, fn20; all 21 unposted now have a `meaning` block |
| 12 Dec | Spoon never reached Mía's mouth | eating drew a spoon beside the head | `audit` eating check | all eating scenes |
| 11 Dec | Tip-card text ran past the yellow box | box is fixed width; nobody measured long lines | engine shrinks lines wider than 760 px; still keep tip lines short (~26 chars) and look at the tip frame in the audit picture | hn16, hn17, hn18 shortened; posted hn03/06/10/12/13 left as is (Liam) |
| 11 Dec | Explanations felt unreal | narrator lectures, instant obedience | parent in the moment, real reason, Mía pushes back | — |

## Every shortcoming and its check (Liam, 27 Dec: "rules for all the shortcomings, checked when creating")
**BLOCK** = `audit` fails and the robot will not book it. **NOTE** = `audit` prints it, you decide. **READ** = only the second reader
can judge it. When Liam points out something new, add a line here and, if a script can see it, a check in `audit`.

| What went wrong | Rule | Check |
|---|---|---|
| Friends and places only talked about (27 Dec) | act the main event, with everyone in it | BLOCK `retold` |
| Hugs that don't touch; arms too long; faces looking at us (26–27 Dec) | pose `hug`, near each other; the engine makes the grown-up kneel, turns both heads to the side and keeps arms at their real length | BLOCK `hug`, `hug_look` (measured on the drawing); READ the frame, close up |
| Phone held out during a voice call (25 Dec) | pose `call` | BLOCK `phone` |
| Everyday clothes on a holiday (24 Dec) | `outfit` | BLOCK `outfit` |
| 1 January told like the lunar Tết (28 Dec) | "1 tháng 1", Tết ta still to come | BLOCK `new year` |
| People standing still; empty end of a scene (28 Dec) | everyone on screen has a gesture, a look, a step or a line | the engine cuts the empty end; NOTE over 10 s |
| Pauses for no reason (30 Dec) | no hole over 0.8 s; a quiet moment needs an action you can see | the engine closes holes; BLOCK `silence` over 3 s |
| Vietnamese words said like English ("to" = "too") (30 Dec) | the voice reads every word as Vietnamese | BLOCK `voice`; READ: listen once with the real voice |
| A fix that never reaches videos already booked (30 Dec) | sweep the booked videos too, bump `RULES` | the robot lists them after each run |
| No story for a coming holiday (23 Dec) | `post_on`, written 4+ days early | NOTE |
| What the story teaches was made up, not researched (27 Dec) | `method` with 2+ sites that recommend it; compare first, decide after | BLOCK `method` (from bm38, hn35); READ: do the pages really say it? |
| Story written without research (24 Dec) | `research` links | BLOCK (from bm37, fn37, hn35) |
| Climbing in the air, far window (21 Dec) | `climb`, `"window": "sofa"` | BLOCK `climb` |
| Same story again (15 Dec) | new topic and shape; not the same places in the same order | BLOCK `story`; NOTE skeleton |
| Flat funny episodes (15 Dec) | movement, sounds, a laugh | BLOCK `lively` |
| No reason given, or not to Mía; ends on "hông biết" (12 and 15 Dec) | `meaning` block | BLOCK `meaning`; READ: is the reason true, does it answer her? |
| Spoon beside the mouth (12 Dec) | the spoon reaches the mouth | BLOCK `eating` |
| Lecture by an invisible narrator (11 Dec) | the speaker is on screen | BLOCK `narrator` |
| Slow start, title card first (11 Dec) | close-up, words at once, action by 10 s, no title before 15 s | BLOCK `opening` |
| Tip text too long for its box (11 Dec) | ~26 letters a line | BLOCK `tip` |
| Gray picture while swiping (11 Dec) | first frame = the bright scene | BLOCK `first frame` |
| Talking about things nobody sees | the thing is on screen | BLOCK, the word list in `audit` |
| A covered sneeze that isn't one; sleeping standing up | pose `elbow`; bed or sofa | BLOCK |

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
