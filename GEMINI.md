# AI 3D Video Studio — Workspace Rules (`GEMINI.md`)

This repository (`/Users/pawan/projects/videos`) is a **code-driven 3D/2.5D video studio and reference hub** powered by Antigravity, Remotion, Three.js / React Three Fiber, local TTS, Whisper word-level alignment, Playwright visual QA, and FFmpeg.

---

## Quick Style Keywords (One-Word Triggers)

Whenever the user opens a prompt with any keyword below (e.g., `ricks-style: what if gravity stopped for 5 seconds`), **immediately activate the matching skill, style bible, and template** and run the full pipeline automatically:

| Keyword | Skill & Style Bible | Starter Template | Aesthetic |
| :--- | :--- | :--- | :--- |
| **`ricks-style`** *(aliases: `rick`, `ricks`)* | Skill `ricks-style` + `references/style-bibles/ricks-clips-style-bible.md` | `templates/ricks-clips-starter/` | Ricks Clips 1:1 (Rick-Bean 2D chars in toon-outlined 3D worlds, 215 WPM, sentence-case captions, cutaway metaphors) |
| **`longform:rickstyles`** *(aliases: `longform-rickstyles`, `longform ricks`)* | Skill `longform-rickstyles` + `references/style-bibles/ricks-clips-style-bible.md` | `templates/ricks-clips-starter/` (16:9 chapter scaffold) | 8–12+ min 16:9 Ricks Clips long-form documentary: interactive ideation -> high-retention nested-loop script -> modular chapter-by-chapter 3D render -> FFmpeg master stitch + `.srt` + `chapters.txt` + thumbnail |
| **`cartoon-style`** | Skill `cartoon-3d-short` + `references/style-bibles/cartoon-3d-short-style-bible.md` | `templates/cartoon-3d-template/` | Painted 3D town/world + flat 2D bean-head story shorts (no captions, march music) |
| **`deep-dive`** | Skill `ai-antigravity-video-skill` (`styles/deep-dive/`) | `templates/remotion-3d-starter/` | Zack D. Films-like 3D "what happens if" body/science explainers |
| **`night-file`** | Skill `ai-antigravity-video-skill` (`styles/night-file/`) | `templates/remotion-3d-starter/` | Moody 3D unsolved mysteries / true-crime shorts |
| **`paper-atlas`** | Skill `ai-antigravity-video-skill` (`styles/paper-atlas/`) | `templates/remotion-3d-starter/` | Cut-paper 3D history shorts with animated maps |
| **`stick-story`** | Skill `ai-antigravity-video-skill` (`styles/stick-story/`) | `templates/remotion-3d-starter/` | Stick-figure "what would you do if" survival explainers |
| **`inside-out`** | Skill `ai-antigravity-video-skill` (`styles/inside-out/`) | `templates/remotion-3d-starter/` | Flat 2D X-ray anatomical/mechanical explainers |
| **`tall-tale`** | Skill `ai-antigravity-video-skill` (`styles/tall-tale/`) | `templates/remotion-3d-starter/` | Funny true stories with 2D cartoons in sunny 3D world |
| **`clone-style`** + URLs | Skills `watch` + `rea-video` + `references/REAS-prompt.txt` | — | Download 2–5 reference clips, create `VIDEO.md` + new reusable `STYLE_BIBLE.md` + new style keyword |
| **`schedule-short`** *(aliases: `publish-short`, `publish`, `upload-short`, `yt-publish`)* | Skill `publish-short` + `scripts/schedule_shorts.py` + `schedule.json` | — | Analyze video(s)/scripts, craft viral title/description/tags, save `upload.json`, and schedule into next 2/day slot (`10:00` / `19:00`, or batch-schedule a full week) via logged-in Chrome |

**Length & publish shorthand:** append `(20s)` / `(demo)` for a 15–20s test clip, `(60s)` / `(full)` for a full 55–65s Short, `(2K)` for a `1440×2560` master export, or `(now)` / `(public)` / `(unlisted)` / `(private)` / `(draft)` when overriding the default 2/day schedule.

---

## Workspace Layout

- `.agents/skills/` — Auto-discovered workspace skills (Three.js, Remotion, Watch, REA Video, Cinematic Director, Webapp Testing, Cartoon 3D Short, and `video-studio-orchestrator`).
- `references/` — Study notes (`source-video-notes.md`), installed skill inventory (`skills-manifest.md`), downloaded reference clips (`clips/`), shot-by-shot reverse-engineering reports (`breakdowns/`), and reusable style bibles (`style-bibles/`).
- `templates/` — Reusable starter projects (`remotion-3d-starter/`, `cartoon-3d-template/`). Never edit templates for a one-off video; copy a template into `projects/<slug>/` first.
- `scripts/` — Shared Python/shell studio tools run via the workspace `.venv`:
  - `.venv/bin/python scripts/tts_generate.py` — Generate voiceovers locally (`edge-tts` or offline `kokoro`).
  - `.venv/bin/python scripts/align_captions.py` — Extract word-level timestamps (`faster-whisper`) to JSON.
  - `scripts/make_contact_sheet.sh` — Generate FFmpeg frame contact sheets for visual QA.
  - `.venv/bin/python scripts/upload_youtube_short.py` — Upload/schedule finished Shorts in YouTube Studio via logged-in Chrome (no API needed).
  - `.venv/bin/python scripts/schedule_shorts.py` — 2-videos/day scheduler & weekend batch uploader tracked in `schedule.json`.
- `assets/` — Shared fonts, SFX, music, and 3D `.glb`/`.gltf` models.
- `projects/<slug>/` — One self-contained folder per video (brief, script, audio, Remotion/Three.js source, intermediate renders).
- `exports/` — Final approved MP4 renders ready to upload.

---

## Core Production Rules

1. **Always Follow the Skill Chain:**
   - **Analyze a reference video:** Activate `watch` and/or `rea-video` to produce a structured `VIDEO.md` in `references/breakdowns/` and a reusable `STYLE_BIBLE.md` in `references/style-bibles/`.
   - **Plan shots & camera language:** Activate `cinematic-*` skills before coding scenes.
   - **Write 3D scenes & compositions:** Activate `threejs-*` and `remotion-*` skills so every animation is deterministic and driven by `useCurrentFrame()` (never `Math.random()`, `Date.now()`, or `requestAnimationFrame` physics).
   - **Cartoon 2D-in-3D vertical story shorts:** Activate `cartoon-3d-short` when targeting painted 3D worlds + flat 2D characters (Zelva Studios / bean-head style).
   - **Visual QA before final export:** Activate `webapp-testing` (Playwright) and/or `scripts/make_contact_sheet.sh` to inspect key stills and fix framing, contrast, clipping, or caption overlap before rendering the full MP4.
   - **End-to-end orchestration:** Activate `video-studio-orchestrator` when asked to create a new video from scratch or clone a reference style.

2. **Deterministic Frame-Accurate Rendering:**
   - Default vertical Shorts spec: `1080×1920` (1080p) for drafts/fast iteration, `1440×2560` (2K) for final master exports, `30fps` (or `60fps` for ultra-smooth kinetic motion), H.264 + AAC (`yuv420p`) for universal YouTube/TikTok/Reels compatibility.
   - All Three.js animations, camera splines, lighting transitions, and particle motion inside Remotion MUST be pure functions of `frame / fps` (seeded PRNG if randomness is needed).
   - Keep safe margins for Shorts/Reels/TikTok UI overlays: top `>= 160px`, bottom `>= 360px`, right `>= 140px` (at 1080×1920 scale).

3. **Audio & Caption Sync:**
   - Generate voiceover first so audio duration drives scene lengths — never guess scene timings before audio exists.
   - Always generate word-level timestamps JSON via `scripts/align_captions.py` before placing kinetic captions or beat-synced camera cuts.

4. **Use the Workspace `.venv`:**
   - Never rely on macOS's system Python 3.9. Always invoke `.venv/bin/python` (Python 3.12) for TTS, Whisper, Playwright, and helper scripts.
