---
name: video-studio-orchestrator
description: >-
  End-to-end production runbook for creating viral 3D/2.5D animated shorts and explainers in this
  workspace (/Users/pawan/projects/videos). Use this skill whenever the user asks to make a new
  video/short from scratch, clone a viral creator's style (like Zelva Studios, Rick Clips, Zack D.
  Films, or Vox explainers), or run the full reference -> script -> TTS -> Whisper -> Three.js +
  Remotion -> Visual QA -> MP4 export pipeline.
---

# Video Studio Orchestrator

Follow this deterministic 7-stage production pipeline for every video created in `/Users/pawan/projects/videos`.

---

## Stage 1 — Reference Capture & Style Reverse-Engineering (When Cloning a Style)

If the user supplies a reference video URL or local clip:

1. Download or place the clip under `references/clips/<creator-slug>.mp4` using `yt-dlp`:
   ```bash
   yt-dlp -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" -o "references/clips/<slug>.%(ext)s" "<URL>"
   ```
2. Activate the **`watch`** skill (to extract keyframes + transcript) and **`rea-video`** skill (to reverse-engineer shot-by-shot).
3. Save the shot breakdown to `references/breakdowns/<slug>.VIDEO.md`.
4. Distill reusable visual rules (color palette, lighting rig, camera focal lengths, character geometry/shader rules, typography, cut cadence, SFX density) into `references/style-bibles/<style-slug>.md`.

If an existing style bible in `references/style-bibles/` already matches the user's request, load it directly and skip to Stage 2.

---

## Stage 2 — Project Initialization & Script

1. Create a new project folder by copying `templates/remotion-3d-starter/` (or `templates/cartoon-3d-template/` for 2D-in-3D cartoon stories) to `projects/<slug>/`.
2. Fill out `projects/<slug>/brief.md` with:
   - Target format (`1080x1920` draft / `1440x2560` 2K final, `30fps`)
   - High-retention 45–65s script (`projects/<slug>/script.txt`) featuring:
     - **0–2.5s Hook:** Immediate visual intrigue + bold opening statement/question
     - **Beat escalation every 2–4s:** Visual change, camera move, cutaway, or prop reveal
     - **Payoff / Loop:** Memorable closing line that seamlessly loops back to frame 0

---

## Stage 3 — Free Local Voiceover & Word-Level Alignment (Audio First!)

Always generate audio **before** coding scene timings so real audio duration governs exact frame counts:

1. Generate voiceover (fast default `edge-tts`, or `--engine kokoro` for 100% offline neural voice):
   ```bash
   .venv/bin/python scripts/tts_generate.py \
     --engine edge \
     --voice en-US-AndrewNeural \
     --file projects/<slug>/script.txt \
     --out projects/<slug>/public/audio/vo.mp3
   ```
   *(For Kokoro offline TTS: `--engine kokoro --voice am_michael --out projects/<slug>/public/audio/vo.wav`)*
2. Extract word-level timestamps & frame indices:
   ```bash
   .venv/bin/python scripts/align_captions.py \
     --audio projects/<slug>/public/audio/vo.mp3 \
     --out projects/<slug>/src/data/captions.json \
     --fps 30
   ```
3. Read `totalFrames` and `segments` from `captions.json` to lock exact composition duration and scene cut frames.

---

## Stage 4 — Cinematography & Shot Direction

1. Activate **`cinematic-*`** skills to convert the beat sheet + `captions.json` timestamps into a concrete shot plan (`projects/<slug>/src/data/storyboard.ts`):
   - Exact `startFrame` / `endFrame` per shot
   - Camera lens FOV, start/end position, lookAt target, easing curve
   - Lighting key/fill/rim setup, fog/background palette, hero 3D props/characters
   - Caption emphasis keywords & SFX trigger frames

---

## Stage 5 — 3D Scene & Composition Implementation

1. Activate **`threejs-*`** and **`remotion-*`** skills (plus **`cartoon-3d-short`** if building a 2D-in-3D cartoon story).
2. Implement scenes in `projects/<slug>/src/` following strict determinism rules:
   - Drive ALL animations from `useCurrentFrame()` and `fps` via `interpolate()` / `spring()`.
   - Never use `Math.random()`, `Date.now()`, or `useFrame((state, delta) => ...)` time accumulation.
   - Keep kinetic captions and focal subjects inside vertical Shorts safe zones (top >= 160px, bottom >= 360px, right >= 140px at 1080×1920).
   - Mix VO (`1.0`), background music (`0.12–0.18`), and beat SFX (`0.35–0.55`) using Remotion `<Audio>`.

---

## Stage 6 — Automated Visual QA Gate (Mandatory Before Full Export)

1. Render 4–6 key still frames across the hook, middle beats, and climax:
   ```bash
   cd projects/<slug>
   npx remotion still MainShort out/qa_frame_015.png --frame=15
   npx remotion still MainShort out/qa_frame_300.png --frame=300
   ```
2. Inspect rendered stills directly with `read_file` (multimodal vision) and/or run **`webapp-testing`** (Playwright) against Remotion Studio to verify:
   - Zero console/WebGL errors or missing textures
   - Readable typography, strong contrast, no clipping or off-screen subjects
   - Visual fidelity matches the chosen `STYLE_BIBLE.md`
3. Fix any visual defects and re-check stills before proceeding.

---

## Stage 7 — Final Render & Export

1. Render draft (1080p) or master (2K `1440×2560`) MP4:
   ```bash
   cd projects/<slug>
   npx remotion render MainShort out/<slug>.mp4 --codec=h264 --pixel-format=yuv420p
   ```
2. Generate a visual QA contact sheet of the rendered MP4 and inspect it:
   ```bash
   ./scripts/make_contact_sheet.sh projects/<slug>/out/<slug>.mp4 projects/<slug>/out/qa_sheet.png
   ```
3. Copy the approved master video to `exports/<slug>.mp4` and report duration, resolution, file size, and clickable file paths to the user.
