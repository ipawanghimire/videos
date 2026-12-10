---
name: ricks-style
description: >-
  Turnkey 1:1 Ricks Clips viral 3D/2D Short generator for /Users/pawan/projects/videos. Activate
  immediately whenever the user writes the keyword "ricks-style", "ricks style", "rick style",
  "ricks clips", or asks for a short in the Ricks Clips / Rick-Bean 2D-in-3D style. Handles script,
  free local TTS (~215 WPM), Whisper word sync, synthesized music + SFX (-14 LUFS), reusable
  RickBeanRig + toon-outlined 3D scenes, visual QA still critique, and final MP4 export.
---

# `ricks-style` — Turnkey Ricks Clips 3D Short Pipeline

When triggered by the keyword **`ricks-style`** (e.g., `ricks-style: <topic>` or `ricks-style (60s): <topic>`), execute this complete deterministic pipeline automatically without asking unnecessary setup questions.

## Defaults (Override Only If User Specifies)
- **Length:** `15–20s` demo (~60–70 words, 6–7 beats) if the user says `demo` or `15-20s`; otherwise `55–65s` full Short (~210–235 words, 22–26 beats) if they say `full` / `60s` / don't specify `demo`. *(If ambiguous on a brand-new topic, default to a crisp 18–20s demo first unless they asked for a full short!)*
- **Resolution:** `1080×1920` @ `30fps` (`MainShort`) for fast drafts/demos; `1440×2560` (`MainShort2K`) when the user asks for `2K` / `final` / `master`.
- **Voice:** `edge-tts` (`en-US-AndrewNeural`, `--rate "+10%"`) tightened via FFmpeg to **210–225 WPM** (or `--engine kokoro --voice am_michael` if user asks for offline Kokoro).

## Mandatory References & Starter Template
- **Style Bible:** Read `references/style-bibles/ricks-clips-style-bible.md` for all exact proportions, lighting schemes, expressions, caption specs, and virality rules.
- **Starter Template:** Copy `templates/ricks-clips-starter/` into `projects/<slug>/` (keeping `node_modules` symlinked to `templates/remotion-3d-starter/node_modules`).
  - Reuse `src/components/RickBeanRig.tsx` (100% locked character consistency: cream-ivory oval head `#F6F4EF`, espresso ink `#241C1A`, directional scene lighting, ball hands, expressions including `purple_rage` steam ears & `xray_cyan` brain).
  - Reuse `src/components/PaintedTextures.ts`, `src/components/ToonPrimitives.tsx`, and `src/components/RicksCaptions.tsx` (1–2 word sentence-case white-outlined captions at `bottom: 560px`).

## Exact Execution Steps
1. **Project Setup & Script (`projects/<slug>/script.txt`):**
   - Follow the exact 5-Act Ricks Clips formula:
     1. `0.0s–4.0s` In-media-res absurd physical action + high stakes (ZERO intro / ZERO "Did you know")
     2. `"You see, ..."` conversational bridge + authority/crowd mockery
     3. One-line time-shift pivot (`"Then something weird happens..."` / `"Then one night..."`)
     4. Everyday-analogy visual-metaphor 3D cutaway (X-ray, cross-section, treadmill, depth gauge, etc.)
     5. Mic-drop poetic punchline on the last frame (**ZERO subscribe/like CTA!**)
2. **Audio First (Voice → Whisper → Music/SFX Mix):**
   - Generate voiceover via `.venv/bin/python scripts/tts_generate.py`.
   - Trim silences & pace to **210–225 WPM** (`silenceremove` + `atempo`) into `public/audio/vo_tight.wav`.
   - Extract exact word frame timings via `.venv/bin/python scripts/align_captions.py --fps 30`, then **hand-check & fix any misspelled words** in `src/data/captions.json`.
   - Adapt `make_audio.py` to sync chord progression & diegetic beat SFX to exact Whisper frames and master `public/audio/mix.wav` to **`-14.1 LUFS`**.
3. **Build 3D Toon Scenes (`src/scenes/AllScenes.tsx`):**
   - Lock every shot transition and expression swap to `captions.json` frame indices (~2.3–2.7s per visual beat, smooth 6–9 frame cross-dissolves, continuous gliding camera with ZERO frozen holds).
   - Keep `Frame 0` composed as a scroll-stopping poster.
   - Add at least 1 signature Ricks Clips visual metaphor cutaway + 1 exaggerated comic expression beat.
4. **Mandatory Visual QA Critique Pass:**
   - Run `npm run typecheck`.
   - Render 1 still per shot (`npx remotion still MainShort out/qa_<f>.png --frame=<f>`), combine into a grid, and visually inspect with `read_file`.
   - Fix any cropped props/text, dark metallic materials, sunglasses hiding emotional eyes, z-clipping, or caption overlaps, then re-verify.
5. **Final Render & Export:**
   - Render `out/<slug>.mp4` (`--codec=h264 --pixel-format=yuv420p --crf=17`), copy to `exports/<slug>.mp4`, generate a contact sheet via `scripts/make_contact_sheet.sh`, inspect the final contact sheet, and return clickable file links.
