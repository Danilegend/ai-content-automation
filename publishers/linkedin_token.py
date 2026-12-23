"""LinkedIn access-token helper with optional programmatic refresh.

LinkedIn access tokens last 60 days. Programmatic refresh tokens
(365 days) are only issued to approved Marketing Developer Platform
partners. If LINKEDIN_REFRESH_TOKEN + LINKEDIN_CLIENT_ID +
LINKEDIN_CLIENT_SECRET are set, this helper exchanges the refresh
token for a fresh access token. Otherwise it returns the saved
LINKEDIN_ACCESS_TOKEN unchanged. Secrets are never printed.
"""
import os
import urllib.parse
import urllib.request
import json

TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"


def _refresh_access_token():
    refresh = os.getenv("LINKEDIN_REFRESH_TOKEN", "").strip()
    client_id = os.getenv("LINKEDIN_CLIENT_ID", "").strip()
    client_secret = os.getenv("LINKEDIN_CLIENT_SECRET", "").strip()
    if not (refresh and client_id and client_secret):
        return None
    data = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "refresh_token": refresh,
        "client_id": client_id,
        "client_secret": client_secret,
    }).encode()
    req = urllib.request.Request(
        TOKEN_URL, data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = json.loads(resp.read().decode())
    except Exception as exc:  # keep secret values out of logs
        print(f"LinkedIn refresh failed ({type(exc).__name__}); "
              "falling back to LINKEDIN_ACCESS_TOKEN.")
        return None
    token = payload.get("access_token")
    if token:
        print("LinkedIn access token refreshed via refresh token.")
    return token


def get_linkedin_access_token():
    return _refresh_access_token() or os.getenv("LINKEDIN_ACCESS_TOKEN", "").strip()
