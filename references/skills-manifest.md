# Installed Workspace Skills Manifest

All skills below are installed locally in [`.agents/skills/`](../.agents/skills/) and are **automatically discovered by Antigravity** whenever working inside `/Users/pawan/projects/videos`.

---

## Installed Skill Inventory (33 Skills)

| Category | Skill Name(s) | Upstream Source | Purpose |
| :--- | :--- | :--- | :--- |
| **Orchestration** | `video-studio-orchestrator` | Local custom skill | End-to-end 7-stage pipeline tying REAS, TTS, Whisper, Three.js, Remotion, QA & FFmpeg together |
| **Ricks Clips Style** | `ricks-style` | Local custom skill | Turnkey 1:1 Ricks Clips viral 3D/2D Short generator (`RickBeanRig`, ~215 WPM, sentence-case captions) |
| **YouTube Publishing** | `publish-short` | Local custom skill | Analyze finished video/script, craft viral title/description/tags, save `upload.json`, and publish publicly via logged-in Chrome |
| **Video Ingestion & QA** | `watch` | [`bradautomates/claude-video`](https://github.com/bradautomates/claude-video) (`skills/watch`) | Download videos, extract frames via FFmpeg, transcribe & inspect frame-by-frame |
| **Style Forensics** | `rea-video` | [`JuneYaooo/rea-video`](https://github.com/JuneYaooo/rea-video) (`skills/rea-video` + Python CLI in `.venv`) | Shot-by-shot reverse engineering into structured `VIDEO.md` remake blueprints |
| **Cinematography** | `shot-director`, `still-to-film` | [`AustinZ21/cinematic-skills`](https://github.com/AustinZ21/cinematic-skills) | 22 camera moves, lens/framing language, beat-grid animatics, 2.5D depth parallax |
| **Visual QA** | `webapp-testing` | [`anthropics/skills`](https://github.com/anthropics/skills) (`skills/webapp-testing`) | Playwright browser automation to inspect rendered scenes, console errors & screenshots |
| **3D Graphics (13 skills)** | `threejs-animation`, `threejs-asset-pipeline`, `threejs-fundamentals`, `threejs-geometry`, `threejs-interaction`, `threejs-lighting`, `threejs-loaders`, `threejs-materials`, `threejs-performance`, `threejs-postprocessing`, `threejs-react-three-fiber`, `threejs-shaders`, `threejs-textures` | [`CloudAI-X/threejs-skills`](https://github.com/CloudAI-X/threejs-skills) | Modern Three.js (r186), React Three Fiber, PBR materials, HDRI lighting, shaders, postprocessing & glTF asset pipelines |
| **Programmatic Video (10 skills)** | `remotion-best-practices`, `remotion-captions`, `remotion-create`, `remotion-docs`, `remotion-elements`, `remotion-maps`, `remotion-markup`, `remotion-multimedia`, `remotion-render`, `remotion-studio` | [`remotion-dev/skills`](https://github.com/remotion-dev/skills) | Official Remotion best practices: deterministic `useCurrentFrame()`, kinetic captions, maps, audio mixing, Studio preview & rendering |
| **2D-in-3D Cartoon Shorts** | `cartoon-3d-short` | [`mromidev/claude-animated-shorts`](https://github.com/mromidev/claude-animated-shorts) | Complete painted-3D + 2D-character vertical story short pipeline, style bible & working template (`templates/cartoon-3d-template/`) |
| **Faceless Shorts Styles** | `ai-antigravity-video-skill` | [`monu564100/ai-antigravity-video-skill`](https://github.com/monu564100/ai-antigravity-video-skill) | 6 ready-to-use faceless short styles (`deep-dive`, `inside-out`, `night-file`, `paper-atlas`, `stick-story`, `tall-tale`) |

---

## Pre-Loaded Style Bibles (`references/style-bibles/`)

- [`cartoon-3d-short-style-bible.md`](./style-bibles/cartoon-3d-short-style-bible.md) — Painted 3D world + flat 2D bean-head cartoon character bible (from `mromidev/claude-animated-shorts`)
- [`faceless-styles/`](./style-bibles/faceless-styles/) — 6 style blueprints (`deep-dive`, `inside-out`, `night-file`, `paper-atlas`, `stick-story`, `tall-tale`) from `monu564100/ai-antigravity-video-skill`
- [`REAS-prompt.txt`](./REAS-prompt.txt) — Goretska AI's official Reverse Engineer Any Style prompt for generating new style bibles from any YouTube/TikTok/Reels link

---

## Updating Upstream Skills Later

Re-clone any upstream repository to `/tmp/video-skills-src/` and copy its `skills/` subdirectory into `.agents/skills/`:

```bash
git clone --depth 1 https://github.com/CloudAI-X/threejs-skills.git /tmp/threejs-skills
cp -R /tmp/threejs-skills/skills/* /Users/pawan/projects/videos/.agents/skills/
```
