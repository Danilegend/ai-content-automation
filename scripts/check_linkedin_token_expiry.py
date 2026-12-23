#!/usr/bin/env python3
"""Warn before the LinkedIn access token expires (60-day lifetime).

Set LINKEDIN_TOKEN_EXPIRES_AT (YYYY-MM-DD) as a repo secret/variable
when you save a new token. This script exits 0 while >10 days remain,
and opens/updates a GitHub issue when expiry is near or the date is
missing. It never prints token values.
"""
import datetime
import json
import os
import sys
import urllib.request

WARN_DAYS = 10
TITLE = "LinkedIn access token expires soon"


def open_issue(body):
    token = os.getenv("GITHUB_TOKEN", "")
    repo = os.getenv("GITHUB_REPOSITORY", "")
    if not (token and repo):
        print(body)
        return
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
    }
    # Avoid duplicates: check open issues with our title.
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/issues?state=open&per_page=50",
        headers=headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            issues = json.loads(resp.read().decode())
        if any(i.get("title") == TITLE for i in issues):
            print("Expiry issue already open; not creating a duplicate.")
            return
        data = json.dumps({"title": TITLE, "body": body}).encode()
        req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/issues",
            data=data, headers=headers, method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"Opened expiry reminder issue: {resp.status}")
    except Exception as exc:
        print(f"Could not open GitHub issue ({type(exc).__name__}).")
        print(body)


def main():
    raw = os.getenv("LINKEDIN_TOKEN_EXPIRES_AT", "").strip()
    today = datetime.date.today()
    if not raw:
        open_issue(
            "LINKEDIN_TOKEN_EXPIRES_AT is not set, so token expiry "
            "cannot be tracked. When you save a new LinkedIn access "
            "token (60-day lifetime), also save its expiry date "
            "(YYYY-MM-DD) as the LINKEDIN_TOKEN_EXPIRES_AT secret."
        )
        return 0
    try:
        expires = datetime.date.fromisoformat(raw[:10])
    except ValueError:
        print(f"LINKEDIN_TOKEN_EXPIRES_AT is not a valid date: {raw!r}")
        return 1
    days = (expires - today).days
    print(f"LinkedIn token expires {expires.isoformat()} ({days} days left).")
    if days <= WARN_DAYS:
        open_issue(
            f"The LinkedIn access token expires on {expires.isoformat()} "
            f"({days} days left). Renew it in the LinkedIn Developer "
            "Portal OAuth Token Generator, update the "
            "LINKEDIN_ACCESS_TOKEN secret, and set "
            "LINKEDIN_TOKEN_EXPIRES_AT to the new expiry date "
            "(60 days from renewal). If LinkedIn has approved this app "
            "for programmatic refresh tokens, also save "
            "LINKEDIN_REFRESH_TOKEN, LINKEDIN_CLIENT_ID and "
            "LINKEDIN_CLIENT_SECRET; the publisher will then refresh "
            "automatically."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
