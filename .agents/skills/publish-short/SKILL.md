---
name: publish-short
description: >-
  Turnkey YouTube Shorts viral packaging & 2-videos/day scheduled browser uploader for
  /Users/pawan/projects/videos. Activate immediately whenever the user writes "schedule-short",
  "publish-short", "publish", "upload-short", or "yt-publish", or asks to analyze finished video(s),
  craft viral title/description/tags, and schedule (default: next open 2/day slot tracked in
  schedule.json) or publish them to YouTube Shorts via logged-in Chrome (no API needed).
---

# `publish-short` / `schedule-short` — Viral Packaging & 2-Per-Day Scheduled Uploader

When triggered by **`schedule-short`** or **`publish-short`** (e.g., `schedule-short: wake-up-rich-demo`, `schedule-short: all`, `schedule-short: latest`, or `publish-short: my-vid (now)`), execute this complete pipeline automatically without asking unnecessary setup questions.

## Defaults (Override Only If User Specifies)
- **Target Channel:** `https://studio.youtube.com/channel/UCtT6FYsh76L-BdkaN_i4z5g`
- **Publish Mode:** **`schedule`** (default) — assigns the next open slot from `schedule.json` (**2 videos/day: `10:00` Morning & `19:00` Evening**).
  - If today's Slot 1 (`10:00`) is already taken or past, the next video automatically lands in today's Slot 2 (`19:00` Evening), then tomorrow `10:00`, tomorrow `19:00`, etc.
  - Override to immediate publish only if the user appends `(now)` / `(public)`, or `(unlisted)` / `(private)` / `(draft)`.
- **Audience (`made_for_kids`):** `false` (keeps comments enabled; only set `true` if explicitly requested or purely preschool content).
- **Browser Auth:** Logged-in persistent Chrome profile at `.youtube-browser-profile/` via `scripts/schedule_shorts.py` + `scripts/upload_youtube_short.py`.

## Exact Execution Steps

1. **Locate Video(s) & Gather Story Context:**
   - **Single video:** Resolve `<slug>` (`exports/<slug>.mp4` or `projects/<slug>/out/<slug>.mp4`), an explicit `.mp4` path, or `latest` (newest `.mp4` in `exports/`).
   - **Weekend batch (`all` / `batch` / multiple slugs):** Find all unscheduled `.mp4` exports / projects not yet tracked in `schedule.json`.
   - For each video, read `projects/<slug>/script.txt` (or `src/data/captions.json` / transcribe with `scripts/align_captions.py` if standalone) so metadata is 100% grounded in the video.

2. **Craft High-CTR Viral Packaging & Save `upload.json`:**
   - **Title (`40–65 chars` sweet spot, strict max `100 chars`):** Curiosity gap / absurd premise + 1–2 emojis + `#Shorts`.
   - **Description (3 short blocks):**
     1. 1–2 line punchy hook with natural search keywords.
     2. 1 line comment-bait question tied to the story.
     3. 4–5 focused hashtags (`#shorts` + 3–4 topic tags).
   - **Tags (12–18 tags, `< 450 chars` total):** Exact title phrase + broad discovery + topic keywords.
   - Save to `projects/<slug>/upload.json` (or `exports/<slug>.upload.json` if standalone).

3. **Schedule into Next 2/Day Slot(s) & Track in `schedule.json`:**
   - **Single video (default scheduled):**
     ```bash
     .venv/bin/python scripts/schedule_shorts.py add --slug <slug>
     ```
   - **Batch schedule (weekend queue — uploads all in one Chrome session, persisting `schedule.json` after each video):**
     ```bash
     .venv/bin/python scripts/schedule_shorts.py batch --all-ready
     # Optional: --start-date YYYY-MM-DD  or  --dry-run
     ```
   - **Immediate publish (only if user explicitly wrote `(now)`, `(public)`, `(unlisted)`, `(private)`, or `(draft)`):**
     ```bash
     .venv/bin/python scripts/upload_youtube_short.py --meta projects/<slug>/upload.json --visibility <mode>
     ```
   - Try sandboxed first per workspace rules; if Chrome/network is blocked by the sandbox (`net::ERR_NAME_NOT_RESOLVED`), re-run with `BypassSandbox: true`.
   - If YouTube redirects to Google Sign-In, ask the user to run `.venv/bin/python scripts/upload_youtube_short.py --login`.

4. **Deliver Final Schedule Report:**
   - Show each scheduled video's **date, day, time slot**, **title**, **clickable YouTube Shorts URL**, and updated `schedule.json` status (plus next open slot).
