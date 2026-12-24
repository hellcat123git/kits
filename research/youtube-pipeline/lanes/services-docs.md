# Lane: services-docs        Run: 2026-12-24   Calls used: ~28 searches/fetches (6 exa incl. 1 rate-limited, 20 web search, 2 failed page fetches); over the ~16 budget

**Access note:** direct page reads of support.google.com and developers.google.com failed (ENOTFOUND: outside the session's allowed domains). No further fetches were tried. NOTHING here is a full page read; every item is [snippet]. "exa" = verbatim page highlights (stronger); "ws" = web-search tool summary (weaker). Allow those two hosts in network settings to verify.

## Questions
- Q1 Shorts specs — answered (resolution only from secondary)
- Q2 YPP — answered; large change on 2027-02-01
- Q3 Data API upload — answered; earlier private-lock rule reversed
- Q4 AI disclosure / inauthentic content — answered (no full policy text)
- Q5 Kaggle — answered for quota (secondary) and terms
- Q6 AIKosh — partly
- Q7 Stock APIs — answered
- Q8 Claude Pro — answered; scripted-use position is grey

## Queries run
- exa: three-minute Shorts; YPP eligibility; Shorts monetization; API quota; unverified private -> useful; OAuth 7 days -> rate-limited
- ws: OAuth expiry; inauthentic content; AI disclosure; unverified restriction 2026; YPP 2027; API status fields; encoding/Shorts; Kaggle quota; Kaggle terms; AIKosh; Pexels/Pixabay (x2); Claude limits; consumer terms; legal-and-compliance; 45%/India; YPP countries; NASA/Commons; API revision history

## Findings
### 1. Shorts and long-form specs
- Square or vertical video up to 3 minutes uploaded on/after 2024-10-15 is classified as a Short (Official Artist Channels: from 2025-12-08) [SD1, exa]
- A Short over 1 minute with any active Content ID claim is blocked globally, not monetized; no channel strike. Most Shorts-library songs usable up to 90 s in a 3-min Short [SD1, exa]
- Long-form recommended: MP4 (moov atom first), H.264 High Profile, progressive, 4:2:0, BT.709 SDR, upload at recorded frame rate [SD12, ws]
- Shorts 1080x1920 9:16: third-party guides only; no official Shorts resolution seen [SD12, ws]. Bitrate table UNVERIFIED.

### 2. YouTube Partner Program
- Current: 1,000 subs + 4,000 qualified watch hours/12 months, OR 1,000 subs + 10M qualified Shorts views/90 days. Shorts-feed watch hours do not count toward the 4,000. Manual review; needs AdSense, 2-step verification, no active strikes [SD2, exa]
- **From 2027-02-01 new applicants need 1,000 subs + 8,000 watch hours/365 days OR 20M Shorts views/90 days.** Existing members unaffected. Accept updated terms by 2027-01-31 [SD3, exa; SD4, ws]
- Fan-funding tier: 500 subs + 3,000 watch hours/year or 3M Shorts views/90 days, reported unchanged [SD4, SD13 en-IN, ws]. The 3-uploads-in-90-days condition: UNVERIFIED.
- From 2027-02-01 Shorts ad + Premium revenue in a given month also requires 10M qualified Shorts views in the trailing 90 days (window ends 15th of prior month), including for existing partners [SD5, exa]
- Shorts pool: Shorts-feed ad revenue pooled monthly; with 1 music track half of that view revenue goes to music, 2 tracks two thirds; Creator Pool split by share of engaged views per country [SD5, exa]; creator keeps 45% of allocation [SD13, ws]
- India is on the current YPP country list [SD14, ws]

### 3. Data API v3 upload
- videos.insert now has its own bucket: 1 unit per call, default 100 uploads/day and 100/min per project; search.list also 100/day; other endpoints share 10,000 units/day. The old 1,600-unit cost is obsolete. videos.update costs 50 [SD6, exa, page updated 2026-12-03]
- **Unverified API projects are no longer locked to private.** Revision-history entry 2026-11-02 reverses the 2020-07-28 rule [SD7, ws over developers.google.com]; upload guide (updated 2026-11-23): "Videos uploaded from unverified API projects aren't restricted to private viewing mode. You don't need an API Compliance Audit to upload public or unlisted videos." [SD8, exa]
- Audit is still needed for more than default quota [SD9, ws]. Upload scope is "sensitive", so OAuth app verification is a separate thing [secondary, SD10]
- Omitted privacyStatus defaults to public (some accounts may force private): set it explicitly and read it back [SD8a exa videos.insert]
- OAuth: External app in "Testing" status gets refresh tokens that expire in 7 days; "In production" removes that limit (unused tokens lapse after ~6 months) [SD11, ws]
- status fields include publishAt, selfDeclaredMadeForKids, madeForKids, containsSyntheticMedia [SD15, ws]. publishAt requires privacyStatus=private: UNVERIFIED (not seen in this run)

### 4. AI disclosure and inauthentic content
- Disclosure required for realistic altered/synthetic content: real person appearing to say/do something, altered footage of real event/place, realistic scene that did not occur, synthetic music as main focus. Not required: unrealistic content, minor/aesthetic edits, AI-written scripts, thumbnails. Disclosure alone does not limit reach or earnings; repeated non-disclosure can mean forced labels, removal or YPP suspension [SD16, ws]
- July 2025: "repetitious content" renamed "inauthentic content" (mass-produced/repetitive); AI channels stay eligible; interchangeable, templated videos without original insight are not monetizable [SD17, SD18, ws; paraphrase, not verbatim policy]
- Spam policy example of mass production: same background music and repetitive AI imagery across many videos, each reading an AI script [SD19, ws]
- No source says AI voice is banned (forum posts only) [SD19]

### 5. Kaggle
- About 30 GPU-hours/week; session cap reported 12 h, another source says 9 h for GPU; idle interactive sessions consume quota; T4 x2 (2x16 GB) for phone-verified accounts; internet is a notebook toggle [SD20, ws, third-party]. Official numbers UNVERIFIED: check the account quota page.
- **Terms of Use (effective 2025-06-22): "You will only use the Services for your own internal, personal, non-commercial use."** [SD21, ws over kaggle.com/terms]. Using Kaggle GPU to make assets for a monetized channel appears to conflict with this.

### 6. AIKosh
- Notebook tiers listed: CPU (no approval), Basic GPU 4 h on A100 slice (auto-approved), Advanced GPU 22 h (approval, priority queue); runs on C-DAC Airawat pilot; limits can change without notice [SD22, ws]. Whether hours are per session/week: UNVERIFIED.
- IndiaAI Compute portal is separate, aimed at startups, academia, students, government; login via DigiLocker/Parichay/ePramaan [SD23, ws, mostly third-party]
- Individual eligibility for AIKosh notebooks and commercial-use terms: UNKNOWN.

### 7. Stock media
- Pexels API: 200 requests/hour, 20,000/month default; limit increases possibly paused. License: free commercial use, attribution not required by licence (API guidelines ask for credit: UNVERIFIED here), no resale as-is, no implied endorsement [SD24, SD25, ws]
- Pixabay API: 100 requests/60 s, cache results 24 h. Content License: commercial use, no attribution, no standalone redistribution; care with trademarks/people; some music is Content ID registered, keep proof [SD26, ws]
- Wikimedia Commons: per-file licence; many need attribution, some share-alike; verify each [SD27, ws]
- NASA: media generally not copyrighted in US; no implied endorsement; insignia/logo protected; identifiable people need permission for commercial use [SD28, ws]

### 8. Claude Pro
- Pro has a 5-hour session limit and a weekly limit, shared between claude.ai and Claude Code; Claude Code is included [SD29, ws]; optional paid usage credits can be left off
- Claude Code legal page: advertised limits assume "ordinary, individual usage" of Claude Code and Agent SDK; subscription OAuth is for subscribers, not for serving others [SD30, ws]
- Consumer Terms bar automated/non-human access except via API key or where Anthropic explicitly permits [SD31, ws]. Official Claude Code is Anthropic's own tool; unattended scheduled runs on a subscription are not clearly settled by anything found. Third-party harnesses were cut off from subscription limits [SD31, secondary]

## Counter-evidence / problems found
- The brief's assumptions of 1,600 quota units and private lock for unverified projects are out of date (SD6-SD8). Some blogs still state the old rule.
- A reference snippet returned by one search still states the private restriction [SD15]; treat as stale but test with one upload.
- YPP bar doubles in about 5 weeks from run date; a new channel will realistically face the 2027 thresholds.
- Kaggle non-commercial clause undercuts the plan to use Kaggle GPU.

## Gaps and suggested depth checks
- Allow support.google.com and developers.google.com, then read: 12843009, 1311392, revision_history, videos resource.
- Read kaggle.com/terms section verbatim; AIKosh terms of use; anthropic.com consumer terms and code.claude.com legal page.
- Verify publishAt behaviour with one test upload.

## Sources
- SD1 https://support.google.com/youtube/answer/15424877 — docs — 2026-12-24 — search-snippet
- SD2 https://support.google.com/youtube/answer/72851 — docs — 2026-12-24 — search-snippet
- SD3 https://support.google.com/youtube/answer/12843009 — docs — 2026-12-24 — search-snippet
- SD4 https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/ — blog — 2026-12-24 — search-snippet
- SD5 https://support.google.com/youtube/answer/12504220 — docs — 2026-12-24 — search-snippet
- SD6 https://developers.google.com/youtube/data/determine_quota_cost — docs — 2026-12-24 — search-snippet
- SD7 https://developers.google.com/youtube/data/revision_history — docs — 2026-12-24 — search-snippet
- SD8 https://developers.google.com/youtube/data/guides/uploading_a_video — docs — 2026-12-24 — search-snippet
- SD8a https://developers.google.com/youtube/data/reference/rest/v3/videos/insert — docs — 2026-12-24 — search-snippet
- SD9 https://developers.google.com/youtube/data/guides/quota_and_compliance_audits — docs — 2026-12-24 — search-snippet
- SD10 https://www.shipcontent.com/blog/youtube-api-uploads-no-longer-forced-private — blog — 2026-12-24 — search-snippet
- SD11 https://support.google.com/cloud/answer/15549945 — docs — 2026-12-24 — search-snippet
- SD12 https://support.google.com/youtube/answer/1722171 — docs — 2026-12-24 — search-snippet
- SD13 https://support.google.com/youtube/answer/12504220?hl=en-IN — docs — 2026-12-24 — search-snippet
- SD14 https://support.google.com/youtube/answer/13429240?hl=en-IN — docs — 2026-12-24 — search-snippet
- SD15 https://developers.google.com/youtube/data/reference/rest/v3/videos — docs — 2026-12-24 — search-snippet
- SD16 https://support.google.com/youtube/answer/14328491 — docs — 2026-12-24 — search-snippet
- SD17 https://support.google.com/youtube/answer/1311392 — docs — 2026-12-24 — search-snippet
- SD18 https://support.google.com/youtube/blog/356734251 — blog — 2026-12-24 — search-snippet
- SD19 https://support.google.com/youtube/answer/2801973 — docs — 2026-12-24 — search-snippet
- SD20 https://aiagentskit.com/blog/google-colab-vs-kaggle-notebooks-free-gpu/ — blog — 2026-12-24 — search-snippet
- SD21 https://www.kaggle.com/terms — docs — 2026-12-24 — search-snippet
- SD22 https://aikosh.indiaai.gov.in/home/notebook — docs — 2026-12-24 — search-snippet
- SD23 https://indiaai.s3.ap-south-1.amazonaws.com/docs/end-user-policy-for-indiaai-compute-portal.pdf — docs — 2026-12-24 — search-snippet
- SD24 https://www.pexels.com/api/ — docs — 2026-12-24 — search-snippet
- SD25 https://www.pexels.com/license/ — docs — 2026-12-24 — search-snippet
- SD26 https://pixabay.com/api/docs/ — docs — 2026-12-24 — search-snippet
- SD27 https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia — docs — 2026-12-24 — search-snippet
- SD28 https://www.nasa.gov/nasa-brand-center/images-and-media/ — docs — 2026-12-24 — search-snippet
- SD29 https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan — docs — 2026-12-24 — search-snippet
- SD30 https://code.claude.com/docs/en/legal-and-compliance — docs — 2026-12-24 — search-snippet
- SD31 https://www.anthropic.com/legal/consumer-terms — docs — 2026-12-24 — search-snippet
