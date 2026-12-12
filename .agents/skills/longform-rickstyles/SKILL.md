---
name: longform-rickstyles
description: >-
  Turnkey 8–12+ minute long-form YouTube documentary/explainer pipeline in the Ricks Clips
  2D-Rick-Bean-in-3D-toon-world style for /Users/pawan/projects/videos. Activate immediately
  whenever the user writes "longform:rickstyles", "longform-rickstyles", "longform ricks",
  "rick longform", or asks for an 8+ minute long-form video in the Ricks Clips style. Starts
  with an interactive Ideation & High-Engagement Script Co-Design phase (title/thumbnail hooks,
  Golden Minute opener, nested open-loop chapter architecture, pacing & visual-metaphor blueprint)
  before executing a modular chapter-by-chapter TTS -> Whisper -> 16:9 Three.js/Remotion ->
  per-chapter QA -> FFmpeg master stitch pipeline.
---

# `longform:rickstyles` — 8–12+ Min Long-Form Ricks Clips Pipeline

When triggered by **`longform:rickstyles`** (e.g., `longform:rickstyles` followed by the user's raw idea, notes, or outline), **NEVER jump straight to rendering**. Long-form YouTube lives or dies on **CTR + Average View Duration (AVD)** — so this skill ALWAYS runs a **2-Gate Workflow**:

- **Gate 1 (Interactive Creative Partner):** Ideate against the user's concept, sharpen the angle, propose viral Title/Thumbnail pairs, and architect a high-retention chapter blueprint.
- **Gate 2 (Script & Beat Approval):** Write the full word-for-word 8–12+ minute spoken script (`1,450–2,200+ words`) with timestamped hooks, open loops, pattern interrupts, 3D cutaway cues, and Rick-Bean comedy beats — then wait for user approval before launching production.
- **Gate 3 (Modular Chapter Production):** Render chapter-by-chapter (`Chapter01`..`Chapter0N`) in 16:9 widescreen (`1920×1080` @ `30fps`, optional `2560×1440` 2K), QA each chapter via contact sheets, and stitch cleanly into a broadcast-ready `-14.0 LUFS` master MP4 + `.srt` captions + YouTube `chapters.txt` + thumbnail still.

> **Mandatory Reference:** Read [longform-retention-architecture.md](./references/longform-retention-architecture.md) AND `references/style-bibles/ricks-clips-style-bible.md` whenever executing this skill.

---

## Defaults (Override Only If User Specifies)
- **Target Runtime:** **8–10 minutes** (`1,450–1,900 words` at `180–195 WPM`) — or longer (`10–15 min`, `2,000–2,800 words`) if the user's topic has enough narrative fuel. Never pad with fluff to hit 8:00; expand with **deeper escalations, real-world case studies, counter-intuitive mechanisms, and 3D visual-metaphor experiments**.
- **Format:** **16:9 Widescreen** — `1920×1080` @ `30fps` (`Chapter01`..`Chapter0N`), optional `2560×1440` (`2K`) master.
- **Narrator Voice & Pacing:** `edge-tts` (`en-US-AndrewNeural` or `en-US-BrianNeural`, `--rate "+4%"` → tightened to **180–195 WPM**). Slightly calmer than the 215 WPM Shorts sprint so viewers don't experience ear fatigue over 8+ minutes, with deliberate `0.35–0.50s` dramatic pause beats before major twists and brief `~205 WPM` speedups during escalation montages.
- **Captions Mode (Ask or Default Smartly):**
  - Default for 16:9 long-form: **Kinetic Emphasis Callouts + Clean `.srt` Subtitle File** (big Ricks-style punchline words / numbers / chapter titles animated on key beats, leaving the wide 3D world cinematic and unobstructed — plus an `.srt` file for YouTube CC).
  - If the user prefers **burned-in Ricks-style lower-third captions throughout**, use `RicksCaptions` adapted to 16:9 (`bottom: 86px` at `1080p`, 2–4 words per beat).

---

## Phase 1 — Idea Intake & High-Engagement Ideation ("Idealize Against the Plan")

When the user shares their idea, rough notes, or planned beats:

1. **Absorb & Audit Everything They Gave You:**
   - Identify the **core premise**, **emotional engine** (curiosity, absurdity, schadenfreude, awe, survival dread, secret loophole), and **every planned beat** the user wants included.
   - Spot any **retention traps** early (slow chronological setup, encyclopedic info-dumps, mid-video sag around minutes 3–6, weak stakes, or a predictable ending).
2. **Idealize & Elevate (Return a Crisp Creative Brief):**
   - **3 Viral Title + Thumbnail Concepts** (Curiosity-Gap, Absurd-Stakes, and Counter-Intuitive Twist — each with a visual thumbnail layout featuring a Rick-Bean character + bold 3D focal prop + <=3 words of text).
   - **The "Golden Minute" Hook (`0:00–0:45`):**
     - `0:00–0:08` **In-Media-Res Cold Open** (drop straight into the wildest visual/physical moment — zero "Hey guys", zero channel intro).
     - `0:08–0:25` **Title-Promise Validation + Primary Open Loop** (immediately prove they clicked the right video, then lock in ONE overarching question that won't resolve until the final chapter).
     - `0:25–0:45` **Stakes Escalation + Future Tease** (glimpse the weirdest turn coming later without spoiling the answer).
   - **5-to-7 Chapter Retention Architecture (~80–115s per chapter):**
     - Show a scannable table: `Chapter # | Time Window | Mini-Hook | Core Escalation / Insight | Signature 3D Visual Metaphor Cutaway | Cliffhanger Bridge to Next Chapter`.
     - Highlight specifically how the user's planned ideas were kept, upgraded, or re-ordered for maximum momentum.
   - **Confirm 2 Quick Preferences** (only if not already stated): target length (`8–9 min` vs `10–12 min`) and caption style (`kinetic callouts + .srt` vs `full burned-in captions`).

---

## Phase 2 — Full Word-for-Word High-Engagement Script

Once the user confirms the direction (or immediately if they asked for the full script in one shot):

1. Write the complete spoken script to `projects/<slug>/script_full.md` (with clean speakable prose per chapter saved separately as `projects/<slug>/chapters/ch01.txt` .. `ch0N.txt` for TTS!).
2. **Non-Negotiable Script Craft Rules:**
   - **Total Word Count Verification:** Explicitly count words (`~1,500–1,950 words` for an 8–10 min video at ~185 WPM) so the finished audio reliably clears **8:00+** (mid-roll eligible!) with zero filler.
   - **Conversational Ricks Voice:** Punchy short-to-medium sentences, `"You see, ..."` bridges, dry humor, vivid everyday analogies, zero textbook jargon without an instant physical metaphor.
   - **Nested Open Loops:** Never cleanly close a chapter before opening the next tension. Always land the mini-payoff → immediately pivot (`"And that worked... right up until somebody noticed one tiny detail."`).
   - **Pattern Interrupts Every 60–90 Seconds:** Annotate every `[RE-HOOK]`, `[METAPHOR CUTAWAY]`, `[COMIC BEAT: purple_rage / blue_panic / laughing_tears]`, `[LIGHTING SHIFT]`, and `[MUSIC DROP]` inline in `script_full.md`.
   - **Visual Beat Budget:** Plan ~22–30 visual beats per 90s chapter (`~3.0–4.2s` average shot length; faster `2.0–2.5s` during hooks & climaxes, breathing `4.0–5.0s` on sweeping reveals and complex 3D cutaways).
   - **Ending Rule:** End with a resonant mic-drop payoff + optional **1-sentence curiosity bridge** to a related next video (never a needy 20-second "smash like and subscribe" ramble that tanks end-screen retention).
3. Present the script summary, word/runtime estimate, and clickable link to `script_full.md`, and wait for the user's green light (or edits) before rendering.

---

## Phase 3 — Modular Chapter-by-Chapter Production Pipeline (Post-Approval)

**NEVER render an 8+ minute Three.js video as a single monolithic 15,000-frame Remotion composition!** Always split into **5–7 modular Chapter compositions** (`Chapter01`..`Chapter0N`) so memory stays low, iteration is instant, and failures never waste 40 minutes of rendering.

### Step 3.1: Project Scaffold (`projects/<slug>/`)
- Copy `templates/ricks-clips-starter/` into `projects/<slug>/` (keeping `node_modules` symlinked to `templates/remotion-3d-starter/node_modules`).
- Configure `src/Root.tsx` for **16:9 widescreen** (`width={1920} height={1080} fps={30}`, plus optional `2560×1440` variants) registering one `<Composition>` per chapter (`Chapter01`, `Chapter02`, ..., `Chapter0N`) AND a `Thumbnail` still composition (`1920×1080`, `durationInFrames={1}`).
- Create shared reusable story modules:
  - `src/components/StoryCast.tsx` — extends `RickBeanRig.tsx` with the video's consistent recurring cast (protagonist, rival/authority, experts, crowd) so characters look 100% identical across all 8+ minutes!
  - `src/components/WorldKit.tsx` — shared 3D environments, toon-outlined hero props, lighting presets, and camera spline helpers.
  - `src/components/LongformHUD.tsx` — sleek chapter title stings (1.5s non-blocking corner/banner reveals), kinetic emphasis callouts, timeline scrubbers, and optional 16:9 captions.

### Step 3.2: Chapter-by-Chapter Audio & Whisper Alignment (Audio First!)
For each chapter `ch01`..`ch0N`:
1. Generate chapter narration via `.venv/bin/python scripts/tts_generate.py` from `chapters/ch0X.txt`.
2. Pace cleanly to **180–195 WPM** via FFmpeg (`silenceremove` preserving natural `0.25–0.45s` breath/turn beats) → `public/audio/ch0X_vo.wav`.
3. Extract exact word-level frame timings via `.venv/bin/python scripts/align_captions.py --fps 30` → `src/data/ch0X_captions.json` (hand-verify proper nouns & numbers!).
4. Compute exact `durationInFrames` per chapter and confirm total runtime `>= 480 seconds` (`8:00+`).
5. Synthesize chapter-specific dynamic music & diegetic SFX (`make_audio.py`) — **each chapter MUST have a distinct harmonic mood/energy shift** (curious pluck → whimsical heist → tense minor pulse → eerie ambient cutaway → triumphant/ironic finale) so the 8-minute score feels scored like a documentary, mastered per-chapter to **`-14.0 LUFS`**.

### Step 3.3: Build & Visually QA Each Chapter
Build `src/chapters/Chapter01.tsx` .. `src/chapters/Chapter0N.tsx` sequentially (or in parallel subagents once shared `StoryCast.tsx` & `WorldKit.tsx` are locked):
- Compose for **16:9 cinematic rule-of-thirds** (wider FOV `38–44°`, two-character staging, environmental storytelling in background depth, volumetric light cones, atmospheric fog).
- Include **at least 1–2 signature 3D visual-metaphor cutaways** and **1 exaggerated Rick-Bean comic beat** per chapter.
- Run `npm run typecheck`.
- Render **6–8 QA stills per chapter** (`npx remotion still Chapter0X out/qa_ch0X_<f>.png --frame=<f>`), combine into a chapter contact grid, and visually inspect with `read_file` before rendering that chapter's MP4. Fix any framing, z-clipping, dark metals, or text overlap.

### Step 3.4: Render Chapters & Master Stitch
1. Render each approved chapter independently:
   `npx remotion render Chapter0X out/ch0X.mp4 --codec=h264 --pixel-format=yuv420p --crf=18`
2. Stitch all chapters seamlessly via FFmpeg concat (with optional short clean audio room-tone bridge `0.15s` between chapters) and run a final loudness verification check (`-14.0 LUFS` ±0.5 LU):
   `exports/<slug>-longform.mp4`
3. Auto-generate long-form YouTube packaging deliverables in `projects/<slug>/out/`:
   - `chapters.txt` — exact `MM:SS Chapter Title` timestamps computed from the real chapter durations (ready to paste into YouTube Description!).
   - `<slug>.srt` — full combined time-shifted SRT subtitle file generated from `ch01_captions.json`..`ch0N_captions.json`.
   - `thumbnail.png` — rendered `1920×1080` 3D Rick-Bean thumbnail still.
   - `contact_sheet.jpg` — full-video visual QA overview via `scripts/make_contact_sheet.sh`.
4. Inspect final `contact_sheet.jpg` and `thumbnail.png` via `read_file` and return clickable file links to the user.
