# Mía và Nóc — auto posting

Posts one finished episode to the **Mía và Nóc** Facebook Page at **07:00, 12:00 and 18:00** (Vietnam time), every day.
Works like Daily English: GitHub Actions does the work, you don't need your computer on.

Two ways to get videos:

1. **Automatic episodes (main way):** each episode is a small script file in [`episodes/`](episodes/README.md).
   Every night the robot draws, voices and renders the next scripts (code-drawn cartoon, Vietnamese AI voices,
   VN + EN subtitles) and books them: **07:00 Mía học ngoan · 12:00 Nhà có Nóc · 18:00 Bố hay Mẹ?**
   A scheduled Claude task writes new scripts when fewer than 2 days are left.
2. **Your own videos:** drop finished videos into the queue (below). They are booked first.

```
You: make episodes  ──▶  drag .mp4 files onto the "queue" Release on GitHub
                                   │
GitHub Actions, every night 00:37 VN (backup 04:19)    .github/workflows/schedule-posts.yml
  └─ autopost.py: takes the next videos (file-name order), uploads them to Facebook as
     *scheduled* Reels for the next free 07:00 / 12:00 / 18:00 slots (3 days ahead),
     deletes them from the Release, records them in state/booked.json
                                   │
Facebook: publishes each Reel on time by itself
```

Because Facebook holds the schedule, a slow or skipped GitHub run is fine: there are always ~3 days already booked.

**First time?** Read [SETUP.md](SETUP.md) (about 20 minutes).

## Daily use

1. Make episodes. Name them so they sort in order: `001_vo-binh.mp4`, `002_mi-dem.mp4`, ...
   (Use 3 digits, so `010` comes after `009`.)
2. Captions (choose one):
   - add `captions/001_vo-binh.txt` in the repo, **or**
   - attach `001_vo-binh.txt` next to the video in the Release, **or**
   - nothing → `captions/default.txt` is used.
3. Add the files, either way:
   - GitHub → **Releases → queue → Edit** → drag the files in → **Save draft**
     (booked at the next nightly run, or right away with **Actions → Schedule posts → Run workflow**), **or**
   - commit them to the `queue/` folder of this repo → a run starts **immediately** and books them.

That's it. Keep at least 6 videos in the queue (2 days). The run page shows a ⚠️ warning when it gets low.

## Check / control

| Want to... | Do this |
|---|---|
| See what will be booked | **Actions → Schedule posts → Run workflow**, tick *dry run* |
| Book right now (don't wait for the night) | **Actions → Schedule posts → Run workflow** |
| See booked posts | `state/booked.json`, or Meta Business Suite → Content → **Scheduled** |
| Change or cancel a booked post | Meta Business Suite → Scheduled. If you delete one, also delete its entry in `state/booked.json` so the slot is filled again |
| Change times / Reel vs video / days ahead | `env:` at the top of `.github/workflows/schedule-posts.yml` |

## Files

| Path | What |
|---|---|
| `autopost.py` | All the logic: free slots, captions, upload to Facebook |
| `.github/workflows/schedule-posts.yml` | The nightly robot + settings |
| `captions/` | `default.txt` + optional `<video-name>.txt` |
| `state/booked.json` | What is already booked (written by the robot) |
| `state/made.json` | Which episode scripts were already made and booked |
| `episodes/` | Episode scripts + the [writing guide](episodes/README.md) |
| `engine/` | Characters, sets, voices, sound, renderer |
| `make_episode.py` | `check` / `preview` / `render` one script |
| `make_and_book.py` | The nightly step: render the next scripts for free slots and book them |

## Run on your own computer (optional)

```bash
pip install -r requirements.txt
cp .env.example .env              # fill in FB_PAGE_ID and FB_PAGE_TOKEN
# put videos in queue/
python autopost.py plan           # preview
python autopost.py schedule       # upload + book
```

## Good to know

- Facebook allows a scheduled time from 10 minutes to 30 days ahead, and 30 Reels per day via the API.
- Reels: vertical 9:16, no length limit on Facebook. YouTube Shorts: up to 3 min. Episode length follows the story, up to 150 s (see the [writing guide](episodes/README.md#how-long-as-long-as-the-story-needs)).
- Each Reel is marked as AI-made (`AI_LABEL`), like Daily English. Meta asks for this on realistic AI content.
