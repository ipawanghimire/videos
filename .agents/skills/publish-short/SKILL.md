---
name: publish-short
description: >-
  Turnkey YouTube Shorts viral packaging & public browser uploader for /Users/pawan/projects/videos.
  Activate immediately whenever the user writes the keyword "publish-short", "publish",
  "upload-short", or "yt-publish", or asks to analyze a finished video, craft viral title/description/tags,
  and publish it to YouTube Shorts via the logged-in Chrome browser (no API needed).
---

# `publish-short` — Turnkey Analyze, Package & Publish YouTube Short Pipeline

When triggered by the keyword **`publish-short`** (e.g., `publish-short: plants-come-to-life`, `publish-short: latest`, `publish-short: exports/my-video.mp4`, or `publish-short: wake-up-rich-demo (unlisted)`), execute this complete pipeline automatically without asking unnecessary setup questions.

## Defaults (Override Only If User Specifies)
- **Target Channel:** `https://studio.youtube.com/channel/UCtT6FYsh76L-BdkaN_i4z5g`
- **Visibility:** `public` (override to `unlisted`, `private`, or `draft` if the user appends `(unlisted)`, `(private)`, or `(draft)`).
- **Audience (`made_for_kids`):** `false` (keeps comments enabled; only set `true` if explicitly requested or purely preschool content).
- **Browser Auth:** Logged-in persistent Chrome profile at `.youtube-browser-profile/` via `scripts/upload_youtube_short.py`.

## Exact Execution Steps

1. **Locate Video & Gather Story Context:**
   - Resolve the target `.mp4`:
     - If user passes `latest` (or no name), pick the most recently modified `.mp4` in `exports/`.
     - If user passes a `<slug>`, look for `exports/<slug>.mp4` first, then `projects/<slug>/out/<slug>.mp4`.
     - If user passes a direct file path, use it directly.
   - Read all available context for that video:
     - `projects/<slug>/script.txt` (primary source for hook, jokes, twist, and facts)
     - `projects/<slug>/src/data/captions.json` or project brief/README if `script.txt` is absent
     - If it is a standalone `.mp4` with no script file, transcribe it quickly with `.venv/bin/python scripts/align_captions.py` or inspect a contact sheet (`./scripts/make_contact_sheet.sh`) so every metadata detail accurately reflects the video.
   - Verify via `ffprobe` (built into `upload_youtube_short.py`) that the video meets YouTube Shorts specs (vertical `9:16` or square `1:1`, duration `<= 180s`). Warn before publishing if it is landscape or over 180s.

2. **Craft High-CTR Viral Packaging & SEO Metadata:**
   - **Title (`40–65 chars` sweet spot, strict max `100 chars`):**
     - Front-load the curiosity gap, absurd premise, or emotional hook so mobile Shorts feeds never truncate the punchline.
     - Add 1–2 expressive emojis that fit the tone + `#Shorts`.
     - Match the actual payoff of the video (high retention beats misleading clickbait).
   - **Description (3 short blocks, max `5000 chars`):**
     - **Hook (1–2 lines):** Punchy summary teasing the twist/payoff with natural search keywords.
     - **Comment Bait (1 line):** A fun, specific question tied to the video's premise to spark comments and replay loops.
     - **Hashtags (1 line):** 4–5 focused hashtags (`#shorts` + 3–4 niche/topic tags; never stuff >5 hashtags).
   - **Tags (12–18 tags, `< 450 chars` total so it stays under YouTube's 500-char cap):**
     - Combine exact title phrase, broad discovery terms (`youtube shorts`, `shorts`, `what if`, `3d animation`, `animated shorts`), and specific story/science/topic keywords.
   - **Audience check:** Confirm `made_for_kids: false` unless the video is specifically made for kids.

3. **Save Project Upload Metadata (`upload.json`):**
   - Write the complete JSON payload to `projects/<slug>/upload.json` (or `exports/<slug>.upload.json` for standalone videos):
     ```json
     {
       "channel_url": "https://studio.youtube.com/channel/UCtT6FYsh76L-BdkaN_i4z5g",
       "video": "exports/<slug>.mp4",
       "title": "...",
       "description": "...",
       "tags": ["..."],
       "visibility": "public",
       "made_for_kids": false
     }
     ```

4. **Publish via Logged-In Chrome (`scripts/upload_youtube_short.py`):**
   - Run:
     ```bash
     .venv/bin/python scripts/upload_youtube_short.py --meta projects/<slug>/upload.json
     ```
   - Try sandboxed first per workspace rules; if Chrome/network is blocked by the sandbox (`net::ERR_NAME_NOT_RESOLVED`), re-run with `BypassSandbox: true`.
   - If YouTube redirects to Google Sign-In (expired session), stop and instruct the user to refresh login once via:
     ```bash
     .venv/bin/python scripts/upload_youtube_short.py --login
     ```
   - If a selector ever fails, inspect `exports/.upload_debug.png` with `read_file`, patch `scripts/upload_youtube_short.py`, and re-run.

5. **Deliver Final Report:**
   - Return:
     - Clickable live YouTube Shorts URL (`https://youtube.com/shorts/<id>`)
     - Target channel link & visibility status
     - Final title, description, tags, and `ffprobe` video specs
     - Clickable link to the saved `upload.json`
