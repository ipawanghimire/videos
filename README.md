# AI 3D Video Studio (`/Users/pawan/projects/videos`)

Your all-in-one local **Antigravity + Remotion + Three.js** workspace for reverse-engineering and producing viral 3D/2.5D YouTube Shorts, Reels, TikToks, and explainers completely for free on your Mac.

Inspired by Goretska AI's workflow: [*How I Make ANY Style of Viral 3D Shorts with Antigravity for Free (Like Zelva Studios, Rick Clips)*](https://www.youtube.com/watch?v=JmR5zS42Bt8).

---

## One-Word Style Keywords (Just Type & Go in Any New Chat!)

Open a fresh chat in `/Users/pawan/projects/videos` and start your message with any keyword:

```text
ricks-style: what if gravity stopped for 5 seconds (20s)
ricks-style: why medieval castles had spiral stairs (60s)
deep-dive: what happens if you never sleep (20s)
night-file: the ship found floating with zero crew (60s)
paper-atlas: how one map mistake started a war (60s)
clone-style: <paste 2-5 YouTube Shorts / TikTok / Reels URLs>
schedule-short: wake-up-rich-demo
schedule-short: all
publish-short: plants-come-to-life (now)
```

| Keyword | Style |
| :--- | :--- |
| `ricks-style` | **Ricks Clips 1:1** (`RickBeanRig` + toon 3D worlds + cutaway metaphors + sentence-case captions) |
| `cartoon-style` | Painted 3D story shorts + 2D bean-head characters (captionless) |
| `deep-dive` | Zack D. Films-style 3D "what happens if" explainers |
| `night-file` | Moody 3D mysteries & true-crime shorts |
| `paper-atlas` | Cut-paper 3D history with animated maps |
| `stick-story` | Stick-figure survival explainers |
| `inside-out` | Flat 2D X-ray explainers |
| `tall-tale` | Funny true stories in sunny 3D worlds |
| `clone-style` | Reverse-engineer 2–5 reference URLs into a brand-new style bible & keyword |
| `schedule-short` *(or `publish-short`)* | Analyze video(s)/scripts, craft viral metadata, and schedule into next 2/day slot (`schedule.json`) or batch-schedule a week via logged-in Chrome |

Add `(20s)` for a fast demo, `(60s)` for a full Short, `(2K)` for a `1440×2560` master export, or `(now)` / `(unlisted)` / `(private)` / `(draft)` to override the default 2/day schedule.

---

## Installed Skills (`.agents/skills/`)

All workspace skills are auto-discovered by Antigravity on demand. See [`references/skills-manifest.md`](./references/skills-manifest.md) for the exact list of installed skills, upstream GitHub URLs, and update commands.

## Local Toolchain

- **Video & Media:** `ffmpeg`, `yt-dlp` (via Homebrew)
- **Python 3.12 Studio Env (`.venv/` via `uv`):** `edge-tts`, `kokoro-onnx` / `kokoro`, `faster-whisper`, `playwright` + Chromium
- **3D Rendering Engine:** Node.js + Remotion + `@remotion/three` + Three.js + React Three Fiber (`templates/remotion-3d-starter/`)

## Shared Scripts (`scripts/`)

```bash
# 1. Generate voiceover (edge-tts = fast default; --engine kokoro = 100% offline neural voice)
.venv/bin/python scripts/tts_generate.py --text "Your script here" --out projects/demo/audio/vo.mp3
.venv/bin/python scripts/tts_generate.py --engine kokoro --voice af_heart --file projects/demo/script.txt --out projects/demo/audio/vo.wav

# 2. Generate word-level caption timestamps JSON via faster-whisper
.venv/bin/python scripts/align_captions.py --audio projects/demo/audio/vo.mp3 --out projects/demo/audio/captions.json

# 3. Build a visual QA contact sheet from a rendered video
./scripts/make_contact_sheet.sh projects/demo/out/draft.mp4 projects/demo/out/qa_sheet.png

# 4. Upload or schedule Shorts in YouTube Studio via logged-in Chrome (no API needed)
.venv/bin/python scripts/upload_youtube_short.py --login                 # one-time Google/YouTube login
.venv/bin/python scripts/schedule_shorts.py status                       # view schedule.json & next open 2/day slots
.venv/bin/python scripts/schedule_shorts.py add --slug wake-up-rich-demo # schedule into next open slot
.venv/bin/python scripts/schedule_shorts.py batch --all-ready --dry-run  # preview a full weekend batch schedule
.venv/bin/python scripts/schedule_shorts.py batch --all-ready            # batch-schedule all ready Shorts (2/day)
```

## Reference Docs

- [`GEMINI.md`](./GEMINI.md) — Always-on studio rules & quality gates
- [`references/source-video-notes.md`](./references/source-video-notes.md) — Detailed breakdown of `JmR5zS42Bt8`
- [`references/skills-manifest.md`](./references/skills-manifest.md) — Complete skill inventory & upstream sources
