# AI 3D Video Studio

An end-to-end, **\$0 local AI video production studio** powered by **Antigravity + Remotion + Three.js + React Three Fiber + Multi-Voice Local TTS + Faster-Whisper + Playwright Visual QA + FFmpeg**.

Fork this repo to go all the way from **reverse-engineering any viral creator's reference style** → **generating 9:16 vertical Shorts** → **producing 8–12+ minute 16:9 multi-voice long-form videos** → **auto-packaging & uploading/scheduling to YouTube Studio** without paying for APIs or render farms.

> Inspired by Goretska AI's workflow: [*How I Make ANY Style of Viral 3D Shorts with Antigravity for Free (Like Zelva Studios, Rick Clips)*](https://www.youtube.com/watch?v=JmR5zS42Bt8).

---

## What You Can Build Out of the Box

| Pipeline | Format | What It Does Automatically |
| :--- | :--- | :--- |
| **1. Clone Any Reference Style** (`clone-style`) | Any style | Downloads 2–5 reference URLs → frame-by-frame & audio breakdown (`VIDEO.md`) → generates a reusable `STYLE_BIBLE.md` + your own one-word trigger keyword |
| **2. Viral 9:16 Shorts** (`ricks-style`, `deep-dive`, `night-file`, etc.) | `1080×1920` or `1440×2560` (2K), 30fps | 5-act viral script → local TTS (~215 WPM) → Whisper word-level sync → synthesized score & SFX (`-14 LUFS`) → deterministic Three.js/Remotion scenes → Visual QA stills → final MP4 |
| **3. 8–12+ Min Long-Form** (`longform:rickstyles`) | `1920×1080` or `2560×1440` (2K), 30fps | Interactive ideation + title/thumbnail hooks → nested open-loop retention script → **multi-voice character cast** → modular chapter-by-chapter 3D renders → per-chapter Visual QA → FFmpeg master stitch + `.srt` + YouTube `chapters.txt` + thumbnail |
| **4. YouTube Packaging & Publishing** (`schedule-short` / `publish-short`) | Shorts & Long-Form | Viral titles, descriptions, clickable chapters, tags, custom thumbnails, Related Video linking, and **2-per-day auto-scheduling** or immediate public upload via logged-in Chrome (no YouTube API key needed) |

---

## Quick Start (Fork & Run Locally in 5 Minutes)

### 1. Prerequisites
- **macOS / Linux** (Apple Silicon Mac recommended for ~60 fps WebGL renders)
- **Node.js 20+** and **npm**
- **Python 3.12** (recommended via [`uv`](https://docs.astral.sh/uv/))
- **FFmpeg** and **yt-dlp**
- **Google Chrome** (only required if you want automated YouTube Studio uploads)
- **[Google Antigravity](https://antigravity.google/)** (auto-discovers all skills in `.agents/skills/` and rules in `GEMINI.md`)

### 2. Clone Your Fork & Install Dependencies

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

# 1. System media tools (macOS via Homebrew)
brew install ffmpeg yt-dlp uv

# 2. Create Python 3.12 studio environment (.venv/)
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python \
  edge-tts kokoro-onnx faster-whisper soundfile numpy pillow \
  playwright opencv-python-headless pyyaml

# Install Playwright browser binaries (used for Visual QA & YouTube Studio)
.venv/bin/playwright install chromium

# 3. Install shared Remotion + Three.js dependencies ONCE
cd templates/remotion-3d-starter
npm install
cd ../..

# Link starter templates to the shared node_modules (keeps disk usage tiny)
ln -sfn "$(pwd)/templates/remotion-3d-starter/node_modules" templates/ricks-clips-starter/node_modules
ln -sfn "$(pwd)/templates/remotion-3d-starter/node_modules" templates/cartoon-3d-template/node_modules
```

### 3. Open the Repo in Antigravity
Open the repository root folder in Antigravity. It automatically loads:
- **`GEMINI.md`** — global studio rules, one-word triggers, and deterministic rendering gates
- **`.agents/skills/`** — all specialized skills (`watch`, `rea-video`, `ricks-style`, `longform-rickstyles`, `cartoon-3d-short`, `ai-antigravity-video-skill`, `threejs-*`, `remotion-*`, `shot-director`, `publish-short`, `video-studio-orchestrator`)

---

## End-to-End Workflows (Copy-Paste Prompts)

Open a fresh chat in the repo and start your prompt with any keyword below:

### Stage 1 — Clone Any Creator's Reference Style
Feed 2–5 reference videos (YouTube Shorts, TikTok, Reels, or long-form clips) to extract their visual language, pacing, camera moves, captions, and sound design into a reusable style bible:

```text
clone-style:
https://www.youtube.com/shorts/EXAMPLE_1
https://www.youtube.com/shorts/EXAMPLE_2
https://www.youtube.com/shorts/EXAMPLE_3
```

**Outputs:**
- Shot-by-shot reverse-engineering report in `references/breakdowns/<creator>-VIDEO.md`
- Reusable style bible in `references/style-bibles/<creator>-style-bible.md`
- Ready-to-use keyword & template scaffold so you can generate unlimited originals in that exact style

---

### Stage 2 — Generate Vertical 9:16 Shorts (15–65s)

```text
ricks-style: what if gravity stopped for 5 seconds (20s)
ricks-style: why medieval castles had spiral stairs (60s)
ricks-style: the man who sold the Eiffel Tower twice (60s) (2K)
cartoon-style: the bridge that collapsed from marching soldiers (60s)
deep-dive: what happens if you never sleep (60s)
night-file: the ghost ship found floating with zero crew (60s)
paper-atlas: how one map mistake started a war (60s)
stick-story: what would you do if your parachute failed (60s)
inside-out: what happens inside your body when you drink energy drinks (60s)
tall-tale: the zoo parking attendant who vanished with millions (60s)
```

**Length & quality flags:**
- `(20s)` / `(demo)` — fast 15–20s proof-of-concept clip
- `(60s)` / `(full)` — full 55–65s vertical Short
- `(2K)` — `1440×2560` master export (default is `1080×1920`)

---

### Stage 3 — Generate 8–12+ Min Long-Form 16:9 Videos (Multi-Voice + Chapters)

Unlike Shorts, `longform:rickstyles` uses a **3-Gate Documentary Workflow** so you co-design the hooks, casting, and retention structure before burning render time:

```text
longform:rickstyles what if One Piece happened in real life?
Here's my idea: willpower = Haki, so real-world moguls & icons become the Emperors and Warlords,
follow the real timeline, use different voices per character, and leave a cliffhanger for Part 2.
```

**What happens automatically:**
1. **Gate 1 — Ideation & Retention Architecture:** Elevates your raw idea with 3 high-CTR Title/Thumbnail concepts, a `0:00–0:45` Golden Minute opener, character visual mashups, multi-voice casting (`edge-tts` supports 30+ neural voices across accents/pitches at \$0), and a 5–7 nested open-loop chapter map.
2. **Gate 2 — Full Word-for-Word Script Approval:** Writes `projects/<slug>/script_full.md` (`1,500–2,200+ words` at `180–195 WPM`) + per-chapter dialogue files `chapters/ch01.txt`..`ch0N.txt`.
3. **Gate 3 — Modular Chapter Production & Master Stitch:**
   - Generates per-character multi-voice audio + distinct chapter soundtracks & SFX mastered to `-14.0 LUFS`
   - Aligns every spoken word with `faster-whisper`
   - Builds modular 16:9 Remotion chapters (`Chapter01`..`Chapter0N` — keeps GPU memory low and lets you re-render any single chapter in ~35s!)
   - Runs mandatory Visual QA contact grids across every chapter + generates a 16:9 Thumbnail
   - Stitches all chapters via FFmpeg into `exports/<slug>-part1.mp4` alongside:
     - `exports/<slug>-chapters.txt` (clickable `00:00` YouTube chapters)
     - `exports/<slug>.srt` (full synced subtitle track)
     - `exports/<slug>-thumbnail.png` (or generated HQ thumbnail)
     - Individual chapter MP4s ready to spin off into 9:16 vertical Shorts teasers

---

### Stage 4 — Package, Schedule & Upload to YouTube Studio (No API Needed)

Sign in once with your own Google/YouTube account (stored locally in `.youtube-browser-profile/`, which is gitignored):

```bash
.venv/bin/python scripts/upload_youtube_short.py --login
```

Then publish or schedule straight from chat or the terminal:

```text
schedule-short: my-video-slug          # schedules into next open 2/day slot (10:00 / 19:00)
schedule-short: all                    # batch-schedules every ready export across upcoming days
publish-short: my-video-slug (public)  # immediate public upload
```

Or run the uploader scripts directly:

```bash
# Immediate public long-form upload with custom thumbnail, chapters, description & tags
.venv/bin/python scripts/upload_youtube_short.py \
  --meta projects/<slug>/upload.json \
  --channel-url "https://studio.youtube.com/channel/<YOUR_CHANNEL_ID>" \
  --visibility public

# Update/set a custom thumbnail on an already-uploaded video
.venv/bin/python scripts/set_youtube_thumbnail.py <VIDEO_ID> exports/<thumbnail>.jpg

# Inspect or batch-schedule your 2/day Shorts queue
.venv/bin/python scripts/schedule_shorts.py status
.venv/bin/python scripts/schedule_shorts.py batch --all-ready --dry-run
.venv/bin/python scripts/schedule_shorts.py batch --all-ready
```

> **YouTube Feature Eligibility Note:** Custom thumbnails require YouTube **Intermediate features** (phone verification), and clickable `Related video` links on Shorts require **Advanced features** (6-second video check / ID / channel history) in **YouTube Studio → Settings → Channel → Feature eligibility**.

---

## Complete Keyword Cheat Sheet

| Keyword | Format | Style & Workflow |
| :--- | :---: | :--- |
| `clone-style` | Ref → Style | Reverse-engineer 2–5 reference URLs into a new `STYLE_BIBLE.md` + keyword |
| `ricks-style` | 9:16 Short | Ricks Clips 1:1 (2D Rick-Bean characters in toon-outlined 3D worlds, 215 WPM, sentence-case captions, cutaway metaphors) |
| `longform:rickstyles` | 16:9 (8–12m+) | Long-form Ricks Clips documentary: ideation → high-retention script → multi-voice chapters → FFmpeg stitch + `.srt` + `chapters.txt` + thumbnail |
| `cartoon-style` | 9:16 Short | Painted 3D town/world + flat 2D bean-head story shorts (captionless, march music) |
| `deep-dive` | 9:16 Short | Zack D. Films-like 3D "what happens if" science & body explainers |
| `night-file` | 9:16 Short | Moody 3D unsolved mysteries & true-crime shorts |
| `paper-atlas` | 9:16 Short | Cut-paper 3D history shorts with animated maps |
| `stick-story` | 9:16 Short | Stick-figure "what would you do if" survival explainers |
| `inside-out` | 9:16 Short | Flat 2D X-ray anatomical & mechanical explainers |
| `tall-tale` | 9:16 Short | Funny true stories with 2D cartoons in sunny 3D worlds |
| `schedule-short` / `publish-short` | YouTube | Craft viral metadata (`upload.json`) + upload/schedule via logged-in Chrome |

---

## Shared Studio CLI Tools (`scripts/`)

```bash
# 1. Local TTS (edge-tts = fast multi-voice default; --engine kokoro = 100% offline neural TTS)
.venv/bin/python scripts/tts_generate.py --text "Your line here" --voice en-US-AndrewNeural --out vo.mp3
.venv/bin/python scripts/tts_generate.py --engine kokoro --voice am_michael --file script.txt --out vo.wav

# 2. Word-level caption alignment via faster-whisper (outputs Remotion frame indices)
.venv/bin/python scripts/align_captions.py --audio vo.wav --out captions.json --fps 30

# 3. Generate an FFmpeg visual QA contact sheet from any rendered MP4
./scripts/make_contact_sheet.sh exports/my-video.mp4 out/qa_sheet.jpg 4 4

# 4. Upload video (Shorts or 16:9 Long-Form) with optional custom thumbnail & Related Video
.venv/bin/python scripts/upload_youtube_short.py --meta projects/<slug>/upload.json --visibility public
```

---

## Repository Structure

```text
.
├── GEMINI.md                     # Studio-wide rules, trigger keywords & deterministic QA gates
├── .agents/skills/               # Auto-discovered Antigravity skills
│   ├── ricks-style/              # 9:16 Ricks Clips Shorts pipeline
│   ├── longform-rickstyles/      # 8–12+ min 16:9 multi-voice long-form pipeline + retention guide
│   ├── cartoon-3d-short/         # Captionless 2D-in-3D painted story shorts
│   ├── ai-antigravity-video-skill/ # 6 faceless short styles (deep-dive, night-file, paper-atlas, etc.)
│   ├── publish-short/            # Viral packaging & 2/day YouTube Studio scheduler
│   ├── watch/ & rea-video/       # Reference video downloader & shot-by-shot reverse engineering
│   ├── shot-director/            # Film camera language & shot planning
│   ├── threejs-*/ & remotion-*/  # Three.js & Remotion engineering skills
│   └── video-studio-orchestrator/# Master end-to-end production runbook
├── references/
│   ├── style-bibles/             # Reusable visual & pacing bibles (ricks-clips, cartoon-3d, faceless)
│   ├── breakdowns/               # Reverse-engineered VIDEO.md shot analyses
│   └── skills-manifest.md        # Upstream skill sources & update commands
├── templates/
│   ├── remotion-3d-starter/      # Base Remotion + Three.js project (holds shared node_modules)
│   ├── ricks-clips-starter/      # Reusable RickBeanRig, ToonPrimitives, PaintedTextures, RicksCaptions
│   └── cartoon-3d-template/      # Painted 3D cartoon short starter
├── scripts/                      # Shared Python/Bash studio utilities (TTS, Whisper, QA, YouTube uploader)
├── assets/                       # Shared fonts, SFX, music & 3D .glb/.gltf models
├── projects/                     # (gitignored) Self-contained folders per video project
└── exports/                      # (gitignored) Final approved MP4s, thumbnails, .srt & chapters
```

---

## Customizing Your Fork

1. **Set Your Own Default YouTube Channel:** Update the default `Target Channel` URL in `.agents/skills/publish-short/SKILL.md` (or pass `--channel-url` to `scripts/upload_youtube_short.py`).
2. **Add Real Music & Foley SFX:** Drop royalty-free background tracks into `assets/music/` and sound effects into `assets/sfx/` so your Shorts and long-form mixes layer real audio under narration.
3. **Never Commit Secrets or Browser Sessions:** `.gitignore` already excludes `.youtube-browser-profile/`, `.env`, `projects/`, `exports/`, and large `.mp4`/`.wav`/model files so your fork stays lightweight and safe.
