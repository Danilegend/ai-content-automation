# ai-content-automation
Automated AI content generation and multi-platform publishing


## LinkedIn token expiry (60 days) and refresh tokens

LinkedIn access tokens last 60 days. Programmatic refresh tokens
(365 days) are only issued to approved Marketing Developer Platform
partners.

- When you save a new `LINKEDIN_ACCESS_TOKEN` secret, also save
  `LINKEDIN_TOKEN_EXPIRES_AT` (YYYY-MM-DD, 60 days later). A weekly
  workflow opens a reminder issue about 10 days before expiry.
- If LinkedIn approves the app for refresh tokens, also save
  `LINKEDIN_REFRESH_TOKEN`, `LINKEDIN_CLIENT_ID` and
  `LINKEDIN_CLIENT_SECRET`. The publisher then exchanges the refresh
  token for a fresh access token automatically.
