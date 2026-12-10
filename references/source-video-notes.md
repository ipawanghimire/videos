# Reference Study Notes — Goretska AI (`JmR5zS42Bt8`)

- **Title:** *How I Make ANY Style of Viral 3D Shorts with Antigravity for Free (Like Zelva Studios, Rick Clips)*
- **Channel:** Goretska AI
- **URL:** https://www.youtube.com/watch?v=JmR5zS42Bt8
- **Duration:** 22:24 (Uploaded: 2026-11-30)
- **Raw artifacts saved in this folder:**
  - [`source_video_JmR5zS42Bt8.info.json`](./source_video_JmR5zS42Bt8.info.json) — Full YouTube metadata, description, and chapter timestamps
  - [`source_video_JmR5zS42Bt8.en.srt`](./source_video_JmR5zS42Bt8.en.srt) — Timestamped subtitles
  - [`source_video_JmR5zS42Bt8.transcript.txt`](./source_video_JmR5zS42Bt8.transcript.txt) — Clean verbatim transcript
  - [`REAS-prompt.txt`](./REAS-prompt.txt) — Official *"Reverse Engineer Any Style (REAS)"* Google Doc prompt from the video description

---

## The 5 Core Skills Named in the Video (01:34)

1. **`threejs-*`** (`CloudAI-X/threejs-skills`) — Builds modern 3D WebGL/Three.js scenes, cameras, shaders, and lighting.
2. **`watch`** (`bradautomates/claude-video`, `skills/watch`) — Lets the agent watch any video frame-by-frame with transcript.
3. **`rea-video`** (`JuneYaooo/rea-video`) — Reverse-engineers any video shot-by-shot into a structured `VIDEO.md` remake plan.
4. **`shot-director`** (+ `still-to-film`, `AustinZ21/cinematic-skills`) — Real film-director camera language and shot pacing.
5. **`webapp-testing`** (`anthropics/skills`, `skills/webapp-testing`) — Playwright browser verification so the agent checks its own renders.

*(In this workspace, we also installed `remotion-*` official skills, `cartoon-3d-short`, `ai-antigravity-video-skill`, and our custom `video-studio-orchestrator` skill.)*

---

## Core Repeatable Method: REAS (Reverse Engineer Any Style)

Every single one of the 7 viral styles in the video follows the exact same 5-step loop:

1. **Gather 2–5 top reference clips** from the target channel (`yt-dlp` -> `references/clips/`).
2. **Reverse-engineer into a Style MD + Reference Pack** using the REAS prompt ([`REAS-prompt.txt`](./REAS-prompt.txt)) + `watch` + `rea-video`:
   - Study every frame/contact sheet, script structure, pacing, lighting, textures, character design, camera motion, and audio rhythm.
   - Output a detailed `.md` Style Bible (`references/style-bibles/<style>.md`) plus extracted reference frames.
3. **Always build a 8–15 second demo first!**
   - Never start with a full 60s or long-form render. Prompt Antigravity with the style `.md` + reference frames: *"Read this carefully and make a 10–15 second demo in this exact style."*
4. **Run a Critique / Visual QA Pass:**
   - Compare rendered contact sheets / stills against the reference frames.
   - Explicitly inspect for: objects clipping through each other, dead/static characters or hands, lighting mismatch, camera stiffness, background character consistency.
   - Prompt targeted fixes (e.g., *"make the characters move more"*, *"ensure lighting matches the reference"*, *"fix hand animation"*).
5. **Scale up to the full short / documentary** once the 10–15s demo hits 1:1 visual fidelity.

---

## The 7 Viral Styles Covered in the Video

| # | Timestamp | Style / Reference Channel | Visual Formula & Key Techniques |
| :--- | :--- | :--- | :--- |
| 1 | `02:05` | **Rick's Clips** *(3D Stickman)* | Painted/textured 3D environments + flat 2D stickman characters; contact-sheet matching on every frame; brisk physical comedy/story pacing. Reference Shorts from REAS doc: `NpRAk-5VKlo`, `7dGWuCeZ8Ic`. |
| 2 | `05:43` | **Vox / Netflix Documentaries** | Editorial motion graphics, maps/data callouts, layered archival/paper textures, research-driven narration, clean documentary pacing. |
| 3 | `07:58` | **Engineered Within** *(Pixelated 3D Explainers)* | Low-res / retro pixelated 3D explainer visuals synced tightly to an upbeat music beat, fast visual explanations. |
| 4 | `10:01` | **"In This Town"** *(Roblox Story Style)* | Blocky Roblox-inspired characters & worlds with surprisingly realistic lighting, comedic meme scripts; iterate to keep characters lively/moving. |
| 5 | `12:49` | **Zack D. Films** *(Photoreal 3D Shorts)* | Realistic 3D medical/physics/what-if explainers in Three.js **without Blender** — secret tip: fetch **royalty-free HDRIs, PBR textures, and rigged human `.glb` models** instead of modeling humans from scratch! |
| 6 | `16:19` | **Fern** *(Long-Form 3D Documentaries)* | Moody, realistic 3D documentary environments & character actions; use a **critique agent pass** to eliminate object clipping/interpenetration and verify physical plausibility (e.g., hands actually typing on keyboards). |
| 7 | `19:12` | **Zelva Studio** *(Cinematic 2D Story Shorts)* | Hybrid pipeline: gather top 5 reference clips, combine Antigravity 3D/code orchestration with optional external video/image APIs (video demonstrates Kie.ai + Seedance 2.5) — or use our local 100% free `cartoon-3d-short` 2D-in-3D pipeline for zero-cost production! |

---

## Reusable Asset Tips Mentioned in the Video

- **Free HDRIs & PBR Textures:** Poly Haven (`polyhaven.com`), AmbientCG (`ambientcg.com`) — store downloaded assets in `assets/models/` so all projects can reuse them.
- **Free Rigged 3D Characters / GLBs:** Mixamo, Sketchfab CC0, Quaternius, Kenney — store in `assets/models/`.
- **Free Voiceover & Captions:** Use `scripts/tts_generate.py` (`edge-tts` or offline `kokoro`) + `scripts/align_captions.py` (`faster-whisper`) — or optional ElevenLabs if you ever want paid voices.
