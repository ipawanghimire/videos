# Style Bible — Ricks Clips 1:1 Blueprint (`ricks-clips-style-bible.md`)

**Target Aesthetic:** Ricks Clips (proven across 5 viral Shorts totaling **123.9M views** — `VS1Z_Q-Klt8`, `7xS87iActkU`, `0m6G8pDtzNs`, `Mz72MuPgnGY`, `PL-Yro2meY4`).
**Format:** `1080×1920` (draft) / `1440×2560` (2K master), `30fps`, 9:16 vertical, H.264 + AAC (`yuv420p`), mastered to **`-14.1 LUFS`**.
**Implementation Stack:** Remotion + Three.js (`@remotion/three`) + crisp 2D SVG/Canvas billboard character rigs with lighting-aware shading.

---

## 1. Character Design & Consistency Bible ("The Rick-Bean Rig")

Every character across EVERY era (ancient empires, 1800s railroads, pirate ships, modern offices, dark bedrooms) MUST share this **exact single anatomical template** so the entire channel has instant brand recognition in <0.2 seconds:

### A. Locked Proportions (Normalized to Head Radius `R = 1.0`)
- **Head:** Slightly squashed horizontal oval — `width = 2.16R`, `height = 1.94R` (ratio `1.11:1`).
- **Torso:** Tapered soft capsule / pill directly beneath the chin (zero neck!) — `width = 1.75R` (top `1.55R` → bottom `1.85R`), `height = 2.45R`.
- **Head-to-Total-Height Ratio:** Roughly `1 : 3.2` (giant expressive head dominates silhouette!).
- **Arms:** Uniform rounded dark ink strokes (`thickness = 0.14R`), anchored at torso upper shoulders (`y = 0.78 × torsoHeight`), ending in **small solid circular ball hands (`radius = 0.15R`)** — NO fingers unless a brief pointing gesture is needed.
- **Legs:** Two thin uniform dark ink strokes (`thickness = 0.14R`, length `~1.3R–1.8R`) with simple bent-L stick feet (`0.35R` long).

### B. Ink, Shading & Lighting Integration (Critical for 1:1 Fidelity!)
- **Outline Color:** Warm dark espresso charcoal **`#241C1A`** (never harsh pure `#000000`!).
  - Head & torso stroke: `~11–13px` at 1080p close-up (`~3.8%` of head diameter).
  - Interior costume details (vest buttons, collar, pockets): `~4–5px`.
- **Head Base Fill:** Soft warm ivory/cream **`#F6F4EF`** (never flat clinical `#FFFFFF`).
- **2D-Meets-3D Lighting Overlay (Never Look "Pasted On"!):**
  - Always apply a **directional radial/linear shading crescent** across the character's head & torso matching the 3D scene's key light:
    - *Sunlit exterior:* Subtle cool lavender-grey ambient shadow crescent (`rgba(110, 120, 155, 0.22)`) along the lower chin & bottom of torso.
    - *Warm torch / bulb interior:* Warm amber key rim (`rgba(255, 210, 130, 0.28)`) on the lit side + warm umber shadow (`rgba(45, 30, 22, 0.32)`) on the opposite cheek.
    - *Night / moonlight:* Cool cobalt tint overlay (`rgba(35, 65, 140, 0.30)`) across the white head so it sits naturally in the moonlit 3D world!
  - Always render a **soft contact drop shadow** directly beneath the character's stick feet on the 3D floor/ground plane.

### C. Instant-Read Character Archetype Differentiation
Differentiate cast members strictly through **ONE bold head silhouette + ONE distinct torso color** (never cluttered outfits):
- **Protagonist / Everyday Hero:** Simple parted brown/black hair cap OR signature working cap (conductor cap, chef toque, scholar topknot) + saturated mid-tone shirt/robe (`#2E6EB5` cobalt blue, `#2D8A7B` teal, `#F3F1EC` white apron).
- **Authority / Doubter / Boss:** Slicked grey hair OR tall status hat (top hat, bowler hat, imperial crown, admiral tricorne) + high-status palette (gold vest `#D9A726`, dark crimson/navy suit `#2B2A38` + red tie `#C92A2A`).
- **Background Crowd / Coworkers:** Same bean rig at 55–75% scale, simpler muted tunics, minimal eye animation so the hero dominates focal contrast.

### D. Standardized 12-Expression Face Rig & Comic FX Pack
Place eyes & brows in the **upper-middle 40% of the head** (leaving generous chin space for charm):
1. `neutral_focused` — two small solid vertical ovals + slightly angled brows + short straight mouth
2. `smug_happy` — arched `^ ^` crescent eyes + wide grin
3. `boss_grid_grin` — arched `^ ^` eyes + wide white rectangle grin with vertical tooth lines (signature Ricks Clips smug boss!)
4. `shocked_gasp` — wide hollow white O-rings with tiny pinpoint pupils + small O mouth or wavy line
5. `sleepy_bored` — heavy horizontal half-lids cutting top half of pupils + tiny flat mouth
6. `determined_angry` — heavy V-slanted brows pressing onto pupils + downturned frown
7. `laughing_tears` — tightly shut `> <` or `^ ^` eyes + translucent cyan waterfall tears streaming off cheeks
8. `purple_rage` — **head fill shifts to `#7C3AED` purple**, gritted tooth-grid mouth, **two white cartoon steam clouds** puffing out both sides of the hat!
9. `blue_panic` — **head fill shifts to `#93C5FD` pale ice-blue**, shaking wide O-eyes, sweat drop on temple
10. `xray_reveal` — translucent glowing cyan (`#38BDF8` @ 45% opacity) body silhouette revealing a pink stylized brain + electric yellow nerve bolt (`#FDE047`)
11. `comic_accents` — single blue-white sweat drop, floating `Zzz`, anime radial white speed lines behind head, concentric white impact/sound-wave arcs (`((( )))`) around clanging objects!

### E. Character Animation Rules (In Remotion / Three.js)
- **Subtle continuous life:** Characters NEVER freeze like mannequins! Even while standing still, add a gentle deterministic breathing bob (`Math.sin(t * 3.2) * 0.018`), subtle head tilt (`±4°`) on sentence emphasis, and snappy 3-frame expression swaps timed to spoken beats.
- **Squash-and-stretch entrance/reaction:** Spring-driven (`damping: 12, stiffness: 180`) pop on shock/reaction beats; smooth stick-arm swing + prop gesture synced to Whisper word timestamps.

---

## 2. 3D World, Lighting & Camera Language

### A. Stylized Toon-Painted 3D Look (Three.js Implementation)
- **Outlines on 3D Geometry:** Apply crisp dark outlines (`#1E1918`) to hero 3D props and major architecture via **inverted-hull back-face extrusion** (`THREE.BackSide` scaled `1.02–1.04×`) or edge-line overlays so 3D objects visually marry with the 2D inked characters.
- **Materials:** Stylized painterly / toon-stepped PBR (`MeshToonMaterial` with 3-step gradient map OR `MeshStandardMaterial` with high roughness `0.75–0.90` + hand-painted procedural canvas textures for wood planks, stone bricks, canyon strata, gravel, brass). Reserve crisp metallic specular highlights (`roughness: 0.15, metalness: 0.85`) strictly for hero focal props (golden dragon, chrome steel balls, brass pendulum, gleaming rails).
- **Color Script & Complementary Contrast:**
  - Every scene locks into a **warm-vs-cool complementary lighting scheme**:
    - *Sunlit Adventure:* Vivid cerulean sky (`#3B82F6` → `#93C5FD`) + warm terracotta/ochre terrain (`#D96B27` / `#EAB308`) + cool purple-blue canyon shadows (`#312E81`).
    - *Palace / Cozy Interior:* Deep burgundy/mahogany/charcoal shadows (`#1C1518`) + glowing warm amber/gold key lights (`#F59E0B` / `#FDE68A`).
    - *Night / Storm / Tension:* Deep cobalt-indigo moonlit sky (`#0F172A` → `#1E3A8A`) + crisp cyan rim highlights (`#38BDF8`) + tiny warm lantern/window orange accents (`#FB923C`).
    - *Corporate / Sterile Office:* Pale mint-green tiled walls (`#7FB069` / `#8DB580`) + vivid cobalt carpet (`#1D4ED8`) + stark warm yellow diagonal window sunbeam (`#FACC15` @ 30% additive).
- **Atmospheric Depth:**
  - Exponential or linear fog tinting distant horizons.
  - Translucent additive **volumetric light cones / god-rays** (bare ceiling bulb cone, window sunbeam, moonbeam piercing storm clouds, underwater sunlight shafts).
  - Subtle drifting dust motes or rain streaks in foreground.
  - **Shallow Depth-of-Field simulation** in close-ups (blur background layer or apply CSS/post-process bokeh blur behind hero character/prop).

### B. Signature Visual-Metaphor Cutaways (Include 1–2 Per Short!)
Never explain a mechanism purely with talking characters — cut to an unforgettable **visual metaphor**:
- **Mechanical interior cutaway** (inside the bronze jar, beneath the train tracks)
- **Geological / underwater depth gauge** (soil strata with glowing seismic wave, underwater depth markers `AWAKE → LIGHT SLEEP → DEEP SLEEP`)
- **Physical everyday prop close-up** (wine goblet ripple, coin/paper caliper measurement, soup bowl oil film, corkboard red-string connections, calendar page flip, newspaper headline front page)

### C. Camera Choreography & Transitions
- **Camera ALWAYS glides smoothly** — slow dolly push-in (3–8% over a 2.5s beat), subtle orbital drift, sweeping high crane pull-back for scale, or dramatic low-angle worm's-eye look up at looming danger/authority.
- **Shot Variety Cycle:** Alternate every 2.3–2.6s between:
  1. **Macro Prop Close-up** (dragon mouth, rail gap, wine cup, steel balls on plate)
  2. **Medium 2-Shot / Character Reaction** (protagonist vs. mocking boss)
  3. **Wide Scale Establishing** (entire palace courtyard, towering canyon bridge, dark skyscraper exterior, ship in giant wave)
  4. **Cutaway / Metaphor Diagram** (X-ray, interior mechanism, cross-section)
- **Transitions:** Prefer **6–10 frame smooth cross-dissolves** or motivated camera wipes over harsh abrupt jump cuts (except on sudden shock/impact moments like a crashing plate or snapping wave!).

---

## 3. Captions & On-Screen Packaging Specification

- **Chunk Size:** Strictly **1–3 words** per caption beat (average **1.8 words**). Never dump full sentences!
- **Case:** **Sentence case** (natural capitalization: `"The Emperor"`, `"every gap."`, `"you might"`, `"rail,"`) — NEVER aggressive ALL CAPS.
- **Font:** Heavy geometric rounded sans-serif (`Montserrat ExtraBold` / `Poppins ExtraBold` / `Inter Black`), weight `800–900`, tight tracking (`-0.02em`).
- **Styling:** Pure white **`#FFFFFF`** text fill, crisp heavy black outline (`paint-order: stroke fill`, `stroke: #000000`, `10–12px` outer stroke at 1080p) + soft drop shadow (`0 4px 12px rgba(0,0,0,0.65)`). **No background pill/box, no distracting rainbow word highlights.**
- **Placement:** Horizontally centered, vertically locked at **`~70%` from top** (`bottom: 560px` at `1080×1920`, `bottom: 745px` at `1440×2560`) — right in the focal lower-third sweet spot and safely clear of YouTube Shorts/Reels UI!
- **Motion:** Crisp 2–3 frame micro-pop (`scale 0.94 → 1.0`) synchronized to Whisper `startFrame`.

---

## 4. Scriptwriting, Audio & Virality Checklist

### A. The 5-Act Viral Script Formula (`60–65s` target, `210–240 words`)
1. **`0.0s – 4.0s` — In-Media-Res Absurd Action Hook:**
   - Start on word 1 at `0.00s` with ZERO intro.
   - Pattern: `[Subject] + [seemingly crazy concrete physical action] + [absurd stakes / shocking promise]`.
   - First visual beat transition hits at **`2.1 – 2.4s`**.
2. **`4.0s – 28.0s` — `"You see,"` Context + Authority Mockery:**
   - Bridge effortlessly with conversational `"You see, ..."`
   - Introduce a doubting boss / laughing crowd / rival who appears to beat the protagonist.
   - Include 1 comic reaction beat (purple steam rage, laughing tears, smug Friday boss).
3. **`28.0s – 45.0s` — The Time-Shift Pivot:**
   - One crisp turning line (*"Then one night..."*, *"Then summer comes..."*, *"Then one Monday..."*) where the hidden danger or mystery activates.
   - Shift the color lighting palette dramatically (warm daylight → dark night/storm or scorching heat!).
4. **`45.0s – 58.0s` — The Everyday-Analogy Cutaway Reveal:**
   - Explain the science/loophole in 1–2 sentences using a tangible everyday image (bowl of soup, coin & paper, pendulum & rod, elevator floors) paired with a 3D cutaway.
5. **`58.0s – 65.0s` — Mic-Drop Visual Payoff (ZERO CTA!):**
   - End on a vivid poetic punchline synchronized to the climax visual.
   - **Never add "like, subscribe, follow for more"** — end cleanly so viewers replay immediately.

### B. Audio & Narration Mix Rules
- **Narration Speed:** **`205–225 WPM`** (~3.5–3.8 words/sec) — warm, crisp, conversational storyteller tone (in `edge-tts`: `en-US-AndrewNeural` or `en-US-BrianNeural` at `--rate +8%`; in `kokoro`: `am_michael` at `--speed 1.08`).
- **Zero Dead Air:** Trim silences > `0.28s` except for at most 1–2 intentional `0.35–0.40s` dramatic turn beats.
- **Layered Sound Design:**
  - Subtle moody/quirky storytelling underscore (`-20 dB` to `-24 dB` under voice, shifting tension at Act 3!).
  - Crisp diegetic SFX timed to frame events (`-10 dB` to `-14 dB`): metallic clink, wine ripple, steam hiss, paper rustle, clock tick, creaking iron, wave crash, soft whoosh on dissolves.
- **Final Master Loudness:** Normalize final mix to **`-14.0` to `-14.1 LUFS`** (`ffmpeg -af loudnorm=I=-14:TP=-1.5:LRA=9`).

---

## 5. Pre-Render 1:1 QA Checklist (Run Before Every Final Export)

- [ ] **0.0s Hook Check:** Does frame 1–60 immediately show an intriguing 3D focal prop + expressive bean character, with a visual beat shift by `2.4s`?
- [ ] **Character Consistency Check:** Cream-ivory oval head (`#F6F4EF`), espresso outline (`#241C1A`), capsule torso, stick limbs with ball hands, directional scene lighting gradient, and ground contact shadow?
- [ ] **No Floating / Clipping:** Do stick feet touch the ground plane cleanly and hold props without clipping?
- [ ] **Visual Beat Density:** At least 1 clear camera/scene/metaphor beat every `2.3–2.7s` (~24–27 beats per 60–65s Short)?
- [ ] **Caption Check:** Sentence case, 1–3 words max, pure white + heavy black stroke, centered at `~70%` frame height, zero overlap with bottom/right Shorts UI?
- [ ] **Audio Check:** `205–225 WPM`, zero awkward silences, mastered to `-14.1 LUFS`, zero outro CTA?
