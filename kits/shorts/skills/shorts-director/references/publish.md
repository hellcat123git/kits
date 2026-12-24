# Publish: titles, thumbnails, disclosure, policy, upload

## Title, description, thumbnail
- Title ≤ 100 characters (aim for ≤ 60 so it isn't cut); the hook's question or claim, concrete, no clickbait the video
  doesn't pay off. Description: 1-2 lines + sources for factual claims + credits (`assets/CREDITS.md`).
- Shorts use a frame from the video as the thumbnail: make frame 0 or the hook frame strong (that's the hook rule anyway).
  For long-form, render a thumbnail from the same art sheet (`hyperframes snapshot` of a thumbnail composition).

## AI disclosure (YouTube "altered or synthetic content")
Required when the video shows realistic people saying or doing things they didn't, real places or events altered, or
realistic scenes that didn't happen. Not required for clearly animated/stylised content, AI-assisted scripts, or synthetic
voice narration of your own script (check current YouTube help: rules change). Set `"synthetic": true` in publish.json
when in doubt; it maps to `status.containsSyntheticMedia`.

## Monetisation policy (YPP)
- **Inauthentic / mass-produced content isn't monetisable**: templated videos with only small changes, mass uploads,
  slideshows with the same narration pattern. Three storylines per brief and a different world per video exist for this.
- Reused content (others' clips) needs real commentary or transformation; this kit doesn't use others' footage.
- Content ID: a Short over 1 minute with a claim gets blocked. Use only music you have rights to.
- Thresholds change (2027-02-01: new applicants need 1,000 subscribers + 8,000 watch hours/365 days or 20 M Shorts views/90 days,
  per search snippets: check YouTube's own page). Shorts revenue is small per view; long-form earns more.

## Upload (`scripts/upload.py`)
1. Google Cloud Console → new project → enable "YouTube Data API v3" → OAuth consent screen (External, testing, add
   yourself as a test user) → Credentials → OAuth client ID → Desktop app → download JSON to
   `.shorts-secrets/client_secret.json` (gitignored; never commit it).
2. `python3 $S/upload.py shorts/<slug>` prints the exact request (dry run). After the human approves:
   `--yes`. First run opens a browser sign-in; the refresh token is stored in `.shorts-secrets/token.json` (chmod 600).
   In "testing" mode Google expires it after 7 days.
3. Default `privacy: private`. Use `publish_at` (ISO time, UTC) to schedule; the human checks the private video on their
   phone first. One upload costs 1 quota unit from a 100/day upload bucket (Nov 2026; verify in the API docs).
4. Never wire upload into an unattended loop. Claude's consumer terms restrict automated access to the subscription;
   keep every run started by the human.
