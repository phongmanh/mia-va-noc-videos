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

## 3. Let the workflow write

**Settings → Actions → General → Workflow permissions → Read and write permissions → Save.**

## 4. Create the queue

**Releases → Draft a new release**
- Tag: `queue` (type it, then *Create new tag*)
- Title: `queue`
- Drag in your first videos (and optional `.txt` captions)
- **Save draft** (a draft is fine, nobody else sees it)

## 5. Test

1. **Actions → Schedule posts → Run workflow** with *dry run* ticked → the run page shows the plan.
2. Run again with *dry run* off and *limit* = `1`.
3. Check **Meta Business Suite → Content → Scheduled**: the video should be there with the right time.

From now on it runs by itself every night.
