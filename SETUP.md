# Setup (one time, ~20 min)

**Keys go only into GitHub Secrets — never into files or chats.**

## 1. Facebook Page token for the Mía và Nóc page

You can reuse the same Meta app you made for Daily English.

1. Open **Graph API Explorer**: <https://developers.facebook.com/tools/explorer/>
   - Select your app → **User or Page → Get Page Access Token**.
   - Permissions: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`.
   - In the pop-up, choose the **Mía và Nóc** page (you can keep Daily English ticked too).
2. Make it **long-lived**:
   - **Access Token Debugger** (<https://developers.facebook.com/tools/debug/accesstoken/>) → paste the *user* token → **Extend Access Token**.
   - Back in Graph API Explorer, use that long-lived user token and call `me/accounts`.
   - Copy the Mía và Nóc page's `id` and `access_token`. This page token does not expire
     (until you change your Facebook password or remove the app).

## 2. Add the secrets

GitHub → this repo → **Settings → Secrets and variables → Actions → New repository secret**

| Secret | Value |
|---|---|
| `FB_PAGE_ID` | the Mía và Nóc page `id` |
| `FB_PAGE_TOKEN` | the Mía và Nóc page `access_token` |

(`GITHUB_TOKEN` is given to the workflow automatically — nothing to add.)

## 2b. YouTube (@MiaVaNoc) — optional, Facebook works without it

Every made episode is also uploaded to <https://www.youtube.com/@MiaVaNoc> as a Short. It is uploaded
*private* and YouTube makes it public at the same 07:00 / 12:00 / 18:00 slot as Facebook.
Episodes already booked on Facebook are uploaded too (2 per run, soonest first).

1. Use the same Google Cloud OAuth **Desktop app** client JSON as Daily English
   (Google Cloud console → APIs & Services → Credentials → download it again if you lost it).
2. On your computer, in this repo:
   ```bash
   pip install google-auth-oauthlib
   python get_youtube_token.py ~/Downloads/client_secret_xxx.json
   ```
   Sign in and pick the **Mía và Nóc** channel (not Daily English).
3. Add the three printed values as secrets: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
4. Verify the channel by phone at <https://www.youtube.com/verify> so custom covers work.

Settings in `.github/workflows/schedule-posts.yml`:
- `YT_MADE_FOR_KIDS` — `"false"` (default): a family cartoon for parents. `"true"` marks videos as made
  for kids: YouTube then turns off comments, subscriber notifications and personalised ads, and shows them
  much less in the Shorts feed. Each run also updates older uploads to match this setting.
- Videos longer than 3 minutes are uploaded as normal videos (no `#shorts` tag); shorter ones as Shorts.
- The run summary shows 🔒 when uploads are still private after their publish time (locked by YouTube).
- `YT_BACKFILL` — how many older episodes to upload per run. YouTube's free quota is about 6 uploads a day.

Note: if Daily English's Google project is not audited yet, YouTube may keep API uploads **private**.
Then publish them by hand in YouTube Studio, or send Google's *YouTube API Services – Audit and Quota Extension Form*.

## 3. Add videos to the queue

The draft release `queue` already exists: **Releases → queue → Edit** →
drag in your first videos (and optional `.txt` captions) → **Save draft**.

(If it is ever deleted: **Releases → Draft a new release**, tag `queue`, title `queue`, save as draft.)

## 4. Test

1. **Actions → Schedule posts → Run workflow** with *dry run* ticked → the run page shows the plan.
2. Run again with *dry run* off and *limit* = `1`.
3. Check **Meta Business Suite → Content → Scheduled**: the video should be there with the right time.

From now on it runs by itself every night.
