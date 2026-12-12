# Long-Form Ricks Clips Retention & Architecture Blueprint (8–15 Min)

This reference extends `references/style-bibles/ricks-clips-style-bible.md` from 60-second vertical Shorts into **8–12+ minute 16:9 long-form YouTube videos** (mid-roll monetizable, high-AVD documentary storytelling).

---

## 1. Why Long-Form Isn't Just a "Stretched Short"

| Dimension | `ricks-style` (60s Short) | `longform:rickstyles` (8–12+ Min) |
| :--- | :--- | :--- |
| **Aspect Ratio** | `9:16` (`1080×1920`) | `16:9` (`1920×1080` / `2560×1440` 2K) |
| **Word Count** | `210–240 words` | `1,450–2,200+ words` (`~1,550` = ~8m20s) |
| **Narration Speed** | `210–225 WPM` (non-stop sprint) | `180–195 WPM` (rhythmic breathing + `205 WPM` sprint bursts) |
| **Shot Cadence** | `2.3–2.7s` per beat (~25 shots) | `3.0–4.5s` avg (`2.0s` hooks/climaxes, `4.5s` sweeping reveals; ~130–180 shots) |
| **Structure** | Single 5-Act arc | **Golden Minute Hook + 5–7 Nested Open-Loop Chapters + Finale Payoff** |
| **Captions** | Word-by-word centered (mandatory) | **Kinetic emphasis callouts + clean `.srt`** (or subtle bottom-third 16:9 captions if requested) |
| **Audio Score** | 1 chord progression with 1 turn | **Chapter-scored soundtrack** (distinct tempo/key/instrument palette per chapter + silence drops) |
| **Render Strategy** | Single Remotion composition | **Modular per-chapter compositions (`Chapter01`..`Chapter0N`) + FFmpeg stitch** |

---

## 2. The High-Retention Long-Form Script Engine

### A. The Golden Minute (`0:00 – 0:45`) — Stopping the 30-Second Drop-Off
YouTube viewers decide in the first 30 seconds whether to commit to an 8–10 minute video. Never waste it on channel intros, definitions, or background history.

1. **`0:00–0:08` — The Visual/Verbal Pattern Interrupt:**
   - Start mid-action on an absurd, concrete physical detail.
   - *Bad:* "Today we're going to talk about why medieval castles had spiral staircases."
   - *Good:* "In 1974, a guy walked into the world's most secure vault holding nothing but a lukewarm cup of soup... and walked out with forty million dollars."
2. **`0:08–0:25` — Click Confirmation + Primary Open Loop:**
   - Immediately validate the title/thumbnail promise so the viewer feels zero clickbait regret.
   - Plant the **Master Question** — the overarching mystery that will not be fully answered until Chapter 5/6.
3. **`0:25–0:45` — Stakes Escalation + Future Flash-Forward:**
   - Show a 3-second flash-forward cutaway of the craziest moment from Minute 6 (*"Nobody noticed for eleven years... until one bored intern pulled the wrong lever."*).
   - Transition straight into Chapter 1 with zero dead air.

### B. The Nested Open-Loop Staircase (Minutes `0:45 – 7:30`)
The #1 killer of long-form retention is the **"Satisfied Pause"** — when you completely answer a topic at minute 3:30 and the viewer subconsciously feels done and clicks away.

**Rule:** Always **overlap loops** like overlapping roof shingles:
```text
[Master Loop: Opened at 0:15 --------------------------------------------------------> Resolved at 8:00]
  [Ch 1 Loop: Opened 0:45 --------> Mini-Payoff 2:05]
                 [Ch 2 Loop: Planted 1:55 ---------------> Mini-Payoff 3:30]
                                    [Ch 3 Loop: Planted 3:20 -------------> Mini-Payoff 5:00]
                                                       [Ch 4 Twist: Planted 4:50 ----------> Climax 7:30]
```

Every single chapter (`~80–115s`) follows the **M.E.C.P.B.** beat loop:
1. **M — Mini-Hook (5–8s):** Start the chapter with a fresh angle, contrast, or ticking clock.
2. **E — Escalation / Friction (35–45s):** Introduce an authority doubter, flawed first attempt, or escalating consequence. Use the Rick-Bean cast to act out the human absurdity!
3. **C — 3D Visual-Metaphor Cutaway (20–30s):** Explain the hidden science/math/psychology/loophole using a physical 3D diagram (X-ray brain, cross-section tank, giant balance scale, glowing map vectors, zoomed-in gear mechanism, comparative size lineup).
4. **P — Mini-Payoff + Comic Beat (10–15s):** Deliver a crisp "aha!" moment punctuated by a signature Rick-Bean expression (`purple_rage`, `blue_panic`, `boss_grid_grin`, `laughing_tears`).
5. **B — Cliffhanger Bridge (5–8s):** Immediately expose the *new* problem created by that answer (`"Problem was... solving that one flaw accidentally triggered something ten times worse."`).

### C. The 60–90 Second Pattern Interrupt Rule
Never let the viewer stay in the same lighting palette, music loop, or camera distance for more than 60–90 seconds. Rotate intentionally through:
- **Lighting & Color Script Shifts:** Warm sunlit exterior → moody cobalt night → sterile mint office → glowing neon X-ray void → amber archive room.
- **Scale Contrasts:** Macro prop close-up (a single rivet, coin, or synapse) → sudden crane pull-back to massive 3D world scale (entire city, ocean trench, planetary orbit).
- **Audio Drops:** Cut music completely for `0.6–1.2s` right before a jaw-dropping statistic or plot twist, followed by a deep sub-bass hit when the reveal lands.
- **Visual Comparison Props:** Put a tiny Rick-Bean next to a towering 3D bar chart, giant blueprint wall, corkboard with red yarn, or animated world map.

### D. The Climax & Mic-Drop Finale (`Last 60–90 Seconds`)
- Resolve the **Master Loop** planted at `0:15` with the single best 3D visual set-piece in the entire video.
- Deliver the **Unexpected Re-Frame** ("So the next time you see X, you're actually looking at Y...").
- End sharply within 3–5 seconds of the final insight. **Never do a slow "Thanks for watching, hit subscribe, bell icon" outro** — it creates a cliff drop in the retention graph.

---

## 3. Widescreen 16:9 Visual Staging Upgrades (`1920×1080`)

In 9:16 Shorts, Rick-Bean characters fill 60% of the frame width. In **16:9 long-form**, widescreen unlocks cinematic storytelling:
- **Rule-of-Thirds Split Staging:** Place the Rick-Bean hero on the left third (`x ≈ -2.2`) interacting with a 3D cutaway diagram, floating whiteboard, chalkboard, or rival character on the right third (`x ≈ +2.0`).
- **Foreground / Midground / Background Parallax:** Add silhouette foreground framing props (desk edge, railing, hanging cables, bookshelves) so slow horizontal camera trucks create rich 3D parallax depth.
- **Recurring "Story Hub" Set (Optional Anchor):** For analytical/explainer topics, returning briefly to a signature cozy 3D "Narrator Workshop / Corkboard Room" between eras gives the 8-minute video cohesive visual identity while keeping asset creation efficient!
- **Chapter Title Stings (1.5s, Zero Dead Air):** Overlay a sleek non-blocking animated chapter pill/lower-left stamp (`CHAPTER 02 — THE FATAL FLAW`) over moving 3D footage rather than cutting to a dead black screen.

---

## 4. Modular Engineering Architecture (Fast, Crash-Proof 8+ Min Renders)

Rendering 15,000+ WebGL frames in a single Remotion process risks GPU context loss and makes tiny fixes painful. Use this exact layout:

```text
projects/<slug>/
├── script_full.md              # Master annotated script + retention map
├── chapters/
│   ├── ch01.txt ... ch06.txt   # Clean per-chapter narration text for TTS
├── public/audio/
│   ├── ch01_vo.wav ...         # Paced chapter narration (180-195 WPM)
│   ├── ch01_mix.wav ...        # Chapter music + SFX + VO (-14.0 LUFS)
├── src/
│   ├── Root.tsx                # Registers Chapter01..Chapter06 + Thumbnail
│   ├── data/
│   │   ├── chaptersMeta.ts     # Exact frame lengths, titles, start timestamps
│   │   └── ch01_captions.json  # Whisper word timings per chapter
│   ├── components/
│   │   ├── RickBeanRig.tsx     # Locked 1:1 Rick-Bean engine
│   │   ├── StoryCast.tsx       # Video-specific recurring characters
│   │   ├── WorldKit.tsx        # Reusable 3D sets, toon props, cameras
│   │   ├── PaintedTextures.ts  # Procedural painted textures
│   │   ├── ToonPrimitives.tsx  # Outlined 3D toon primitives
│   │   └── LongformHUD.tsx     # Chapter stings, kinetic callouts, 16:9 captions
│   └── chapters/
│       ├── Chapter01.tsx ... Chapter06.tsx
│       └── Thumbnail.tsx       # 1920x1080 3D YouTube thumbnail still
├── make_audio.py               # Generates all chapter mixes + exports combined .srt & chapters.txt
├── stitch_master.sh            # FFmpeg concat + loudness check -> exports/<slug>-longform.mp4
└── out/
    ├── ch01.mp4 ... ch06.mp4
    ├── chapters.txt            # YouTube description chapter timestamps
    ├── <slug>.srt              # Full synced subtitle track
    └── thumbnail.png           # Rendered 1920x1080 thumbnail
```

### FFmpeg Master Stitch Pattern
```bash
# 1. Verify every chapter shares identical codec/fps/pixel-format (h264, 30fps, 1920x1080, 48kHz stereo)
# 2. Concat with a clean 0.15s chapter-breath or direct stream copy:
ffmpeg -y -f concat -safe 0 -i out/concat_list.txt \
  -c:v copy -c:a aac -b:a 192k -movflags +faststart \
  ../../exports/<slug>-longform.mp4
```

### Performance Tips for 8+ Minute 3D Renders
- Keep `dpr={1}` on `<ThreeCanvas>` (or `1.5` for 2K) and use `Config.setVideoImageFormat('jpeg')` for fast encoding.
- Memoize all `THREE.CanvasTexture`, `THREE.BufferGeometry`, and `THREE.Material` instances with `useMemo` and dispose cleanly; never allocate geometries inside frame render loops.
- Only mount the currently active shot's 3D meshes (`frame >= shot.start - 10 && frame <= shot.end + 10`) so Three.js only draws 1–2 scenes per frame instead of all 30 shots in a chapter!
