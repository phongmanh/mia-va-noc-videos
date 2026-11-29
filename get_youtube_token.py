"""Run this ONCE on your own computer to connect the Mía và Nóc YouTube channel.

  pip install google-auth-oauthlib
  python get_youtube_token.py path/to/client_secret.json

You can use the same client_secret JSON (Google Cloud OAuth "Desktop app" client) as Daily English.
A browser window opens: sign in with phongmanhvn@gmail.com and pick the **Mía và Nóc** channel
(not Daily English, not your personal channel). It prints three values: add them in GitHub →
mia-va-noc-videos → Settings → Secrets and variables → Actions. Never commit them.
"""
import json
import sys

from google_auth_oauthlib.flow import InstalledAppFlow

if len(sys.argv) != 2:
    sys.exit(__doc__)
# "youtube" (not only youtube.upload): the bot also needs to delete a video when an episode is remade.
flow = InstalledAppFlow.from_client_secrets_file(sys.argv[1], scopes=["https://www.googleapis.com/auth/youtube"])
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
cs = json.load(open(sys.argv[1]))
cs = cs.get("installed") or cs.get("web")
print("\nAdd these three GitHub Secrets to phongmanh/mia-va-noc-videos:\n")
print("YT_CLIENT_ID     =", cs["client_id"])
print("YT_CLIENT_SECRET =", cs["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
