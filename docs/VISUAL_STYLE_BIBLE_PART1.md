# Visual, Editing & Clip-Sourcing Forensics — Part 1 (0:00–6:00)

**Target:** `/home/antigravity/doc-studio/reference/ref_video.mp4` (`AWM SANDBOX` — Soviet/Gulf War Documentary)  
**Analyzed Span:** `00:00.00` – `06:00.00` (360.00s / 9,000 frames @ 25.00 fps, `854×480` progressive H.264, Bt.709)  
**Methodology:** Full 25fps frame-by-frame transition & alpha-ramp analysis (9,000 frames), 100% visual verification of all 111 candidate boundaries against contact sheets & before/mid/after strips, Gauss-Newton Lucas-Kanade similarity alignment (`scale, dx, dy`) across all 92 verified shots at `320×180` + precision `426×240` refits on all still photos/maps, pixel-level color/vignette/grain/4:3-edge telemetry, and full-resolution (`854×480`) inspection of 28 extracted keyframes.

---

## 1. Executive Summary & Headline Metrics

| Metric | Hook (`0:00–1:00`) | Body (`1:00–6:00`) | Total (`0:00–6:00`) | Notes |
|---|---:|---:|---:|---|
| **Total Shots (incl. internal archival cuts)** | **22** | **70** | **92** | `cuts.json` (`scene>0.22`) caught only **19** (missed ~80% due to fast cross-dissolves) |
| **Editorial Shots (creator edits only)** | **21** | **63** | **84** | 8 additional hard cuts are pre-existing cuts inside single archival reels |
| **True ASL (All Shots)** | **2.87s** | **4.24s** | **3.91s** | Hook cuts **32% faster** than body |
| **True ASL (Editorial Only)** | **3.01s** | **4.71s** | **4.29s** | vs. misleading `24.77s` reported by naive `scene>0.22` |
| **Median Shot Length (All / Editorial)** | **2.62s / 2.64s** | **4.22s / 4.52s** | **3.74s / 4.24s** | Interquartile range (IQR): `2.59s–4.92s` |
| **Min / Max Shot Length** | `1.64s` / `6.04s` | `0.60s` / `9.68s` | `0.60s` / `9.68s` | Longest shots: maps (`9.04s`), quote/CTA cards (`8.24–8.48s`), Yazov (`9.68s`) |
| **Dominant Transition** | 20/21 Dissolves | 49/70 Dissolves | **69/91 (75.8%)** | Standard **5–6 frame (200–240ms)** fast crossfade (`~0.20–0.25s`) |
| **Dip-to-Black (`FADE_BLACK`)** | 0 | 11 | **11/91 (12.1%)** | Used as structural punctuation before bumpers, CTAs, and Chapter Cards (`12–19f` / `480–760ms`) |
| **Hard Cuts (Editorial / Internal Archival)** | 0 / 1 | 2 / 7 | **2 / 8 (11.0%)** | Creator almost **never** uses hard cuts between separate clips (only 2 in 6 min!) |
| **Wipe / Graphic Transition** | 0 | 1 | **1/91 (1.1%)** | Horizontal red/white stripe wipe into `AWM SANDBOX PRESENTS` (`01:11.60`) |
| **AI-Generated Video / Stills** | **0%** | **0%** | **0.0%** | **Zero AI footage or stills.** 100% public-domain archival reels, DoD stills, and 2D vector graphics |

### Key Forensic Breakthroughs
1. **The "5-Frame Dissolve Engine":** The reason `ffmpeg scene>0.22` failed so badly is that **75.8% of all transitions (69 of 91)** are tight, linear **5–6 frame (`200–240ms`) fast cross-dissolves** (alpha stepping `~0.18–0.24` per frame at 25fps). This avoids the harsh jarring feel of archival jump cuts while preserving fast documentary momentum.
2. **100% Copyright-Safe Public-Domain Pipeline:** Rather than scraping copyrighted CNN/AP news clips, the creator assembled a compact, reusable library of **~10–12 public-domain U.S. government archival reels** (NARA, USIA, DoD, U.S. Navy, U.S. Army OPFOR training film, DVIDS/Desert Storm) plus **~8 DoD/Wikimedia still photos**, honestly stamping non-1991 illustrative archival clips with a tiny bottom-left dark-crimson provenance pill (`MOSCOW, 1988`, `WASHINGTON, 1990`, `U.S. NAVY, 1975`, `USS MISSOURI, 1988`, `MEDITERRANEAN, 1969`, `MEDITERRANEAN, 1972`, `FILMED 1968`, `DRAMATIZED - U.S. ARMY TRAINING FILM`).
3. **Identical Programmatic Ken Burns Preset:** All 5 foreground archival still photos share the **exact same motion formula**: slow zoom-in (`+1.42%` to `+3.64%/s`, totaling `+6%` to `+12%` across the shot) paired with a gentle **positive `panX` rightward image drift (`+0.26%` to `+0.69%/s`)** and **zero vertical drift (`panY ≈ 0.00%/s`)**, plus a radial tilt-shift periphery blur and dark crimson lower-center caption bar.
4. **Unified Gritty Archival Coat:** Every 4:3 archival reel is **scaled & cropped full-bleed to 16:9** (zero pillarboxes, zero blurred sidebars) and pushed through a cohesive grade: warm desaturated sepia/olive bias (`R−B = +0.082`, `G` neutral `0.000`, median HSV saturation `0.406`), crushed shadows (`p5 luma = 0.009`), heavy radial vignette (corners darkened **~81%** vs center, median `corner/center = 0.192`), and **synthetic temporal film grain** applied even over flat vector maps (`temp_HF_std = 5.6–6.2/255`).

---

## 2. Pacing, Editing Rhythm & Transition Forensics

### 2.1 Hook (`0:00–1:00`) vs. Body (`1:00–6:00`) Pacing Architecture
- **Hook (`0:00–1:00`) — High-Velocity Cold Open:** **22 shots** (21 editorial, 1 internal archival cut), **ASL = 2.87s** (`median = 2.62s`, IQR `2.13s–3.23s`). Almost every sentence clause gets a new visual (`1.64s–3.36s`), with deliberate "breather" anchors only for the **Slipchenko RAND Pull-Quote Card (`6.04s`)**, the **`5 MIN` Stat Callout (`3.80s`)**, and the two high-detail DoD still photos (`5.00s` radar site, `4.28s` T-72).
- **Intro / Channel Packaging Block (`1:00–1:42`):** Transitions out of the hook via 3 quick shots (`2.56s–3.44s`), then deploys a deliberate **three-beat channel launch sequence** (`AWM SANDBOX PRESENTS` `3.92s` → `MOSCOW, 1988` / `FILMED 1968` B-roll → `ROAD TO 1,000` counter `6.40s` → `MOSCOW, 1988` parade → `JOIN THE AWM SANDBOX` CTA `6.16s` → `CHAPTER 01` card `4.52s`), punctuated by **dips-to-black**.
- **Body (`1:00–6:00`) — Measured Documentary Cadence:** **70 shots** (63 editorial, 7 internal archival cuts), **ASL = 4.24s** (`4.71s` editorial, `median = 4.22s`, IQR `3.06s–5.18s`). Standard B-roll holds settle into a hypnotic **3.5s–5.4s** groove, expanding to **6.5s–9.7s** only for dense information visuals:
  - Animated Maps (`S36` Baghdad 58 batteries: `9.04s`; `S45` 200 km USSR border: `7.32s`)
  - Full-screen Pull-Quote & Split-Stat Cards (`S53` Akhromeyev quote: `8.48s`; `S84` `~3,800 vs 15` tank losses: `6.96s`)
  - Mid-roll Engagement CTA (`S86` `WHERE WERE YOU IN JANUARY 1991?`: `8.24s`)
  - Character Portrait Reveals (`S51` Akhromeyev: `6.68s`; `S92` Yazov + quote onset: `9.68s`).

### 2.2 Frame-Accurate Transition Profiles (25 fps, 40ms/frame)
Frame-by-frame projection of `alpha(t) = dot(F[t]-A, B-A) / ||B-A||^2` across clean hook dissolves confirms a **razor-consistent 5–6 frame (200–240ms) linear cross-dissolve preset**:

| Transition Sample | Mid-Ramp Frames (`0.03 < α < 0.97`) | Exact Duration | Frame-by-Frame `α(t)` Progression |
|---|---:|---:|---|
| `S01 → S02` (`00:02.64`) | **6 frames** | **240ms** | `0.14 → 0.21 → 0.39 → 0.59 → 0.77 → 0.92 → 0.97` (`+0.19/f`) |
| `S02 → S03` (`00:06.00`) | **5 frames** | **200ms** | `0.19 → 0.32 → 0.51 → 0.71 → 0.91 → 0.99` (`+0.20/f`) |
| `S10 → S11` (`00:28.68`) | **5–6 frames** | **200–240ms** | `0.01 → 0.07 → 0.27 → 0.52 → 0.75 → 0.91 → 0.97` (`+0.22/f`) |
| `S15 → S16` (`00:41.80`) | **5 frames** | **200ms** | `0.00 → 0.07 → 0.29 → 0.56 → 0.82 → 0.98` (`+0.24/f`) |
| `S16 → S17` (`00:46.80`) | **6 frames** | **240ms** | `0.00 → 0.13 → 0.34 → 0.56 → 0.73 → 0.88 → 0.96` (`+0.19/f`) |
| `S18 → S19` (`00:52.12`) | **5 frames** | **200ms** | `0.35 → 0.48 → 0.64 → 0.80 → 0.92` (`+0.16/f`) |

- **Transition Grammar Rules:**
  1. **Standard B-Roll / Still / Map cut (`69×`):** `5–6f` (`200–240ms`) linear cross-dissolve (longer `10–15f` / `400–600ms` occasionally on slow atmospheric scenes).
  2. **Structural Break / Chapter Card / Bumper / CTA (`11×`):** `FADE_BLACK` (dip-to-black, `min_luma = 0.003–0.011`, total fade-out + fade-in span `12–19f` / `480–760ms` around chapter cards `S32`, `S55`, `S75`, `S90`, and `6–13f` / `240–520ms` on quick dark resets like `S27`, `S29`, `S30`, `S37`, `S46`, `S85`, `S87`).
  3. **Hard Cuts (`10×` total):** **8 of 10** are *internal archival cuts* preserved untouched inside a single source reel (notice on-screen titles/stamps continue seamlessly across `S04→S05`, `S37→S38`, `S46→S47`, `S59→S60`, `S80→S81`, `S82→S83`!). Only **2** are true editorial hard cuts (`S68→S69` at `04:16.00` submarine→dusk desert armor, and `S90→S91` at `05:48.80` Chapter 04 out→Moscow crowd).
  4. **Graphic Wipe (`1×`):** `S25→S26` (`01:11.60`) horizontal red-and-white flag-stripe wipe into the `AWM SANDBOX PRESENTS` logo card.

---

## 3. Complete 92-Shot Master Forensic Breakdown (`0:00–6:00`)

*Legend: `*` = Internal archival cut inside same source reel (editorial text/narrative continues). `Trans` = Transition into shot (`DISS` = cross-dissolve, `FADE` = dip-to-black, `HARD` = hard cut, `WIPE` = stripe wipe). Motion types: `LIVE` = live-action archival video, `KB-STILL` = Ken Burns still photo, `MAP` = 2D vector animated map, `CH-CARD` = chapter title card over blurred still, `GFX-CTA` = channel bumper/CTA, `QUOTE-BG` = pull-quote over darkened video, `DRAM` = dramatized US Army training film.*

| # | Start–End | Dur | Trans | Type | Visual Content & Camera Motion | Provenance Pill / Caption / On-Screen Overlay | Source Category |
|---:|---|---:|---|---|---|---|---|
| 01 | `00:00.00–00:02.64` | 2.64s | START | `LIVE` | Soviet flag waving beside embassy building | `WASHINGTON, 1990` / **`A SOVIET GENERAL`** | USIA/DoD Summit |
| 02 | `00:02.64–00:06.00` | 3.36s | DISS | `LIVE` | Desert Storm military briefing room / speaker | **`TELLING AMERICANS`** | Desert Storm 1991 |
| 03 | `00:06.00–00:07.96` | 1.96s | DISS | `LIVE` | Iraqi missile launcher/crane raising amid smoke | **`HOW WRONG HIS SIDE WAS`** | Desert Storm 1991 |
| 04 | `00:07.96–00:10.80` | 2.84s | DISS | `LIVE` | Kremlin Senate dome with red Soviet flag | `MOSCOW, 1988` / **`VLADIMIR SLIPCHENKO`** + sub | USIA/DoD Summit |
| 05* | `00:10.80–00:13.20` | 2.40s | HARD* | `LIVE` | Golden Kremlin cathedral domes (internal cut) | `MOSCOW, 1988` / (`VLADIMIR SLIPCHENKO` cont.) | USIA/DoD Summit |
| 06 | `00:13.20–00:15.20` | 2.00s | DISS | `LIVE` | Armored vehicle/tank column parked/moving | **`MARCH 1991`** | Desert Storm 1991 |
| 07 | `00:15.20–00:17.60` | 2.40s | DISS | `LIVE` | Moscow crowd & children waving balloons | `MOSCOW, 1988` | USIA/DoD Summit |
| 08 | `00:17.60–00:20.16` | 2.56s | DISS | `LIVE` | Night Baghdad sky explosions / AAA flashes | **`HE WATCHED IT ON CNN`** | Desert Storm 1991 |
| 09 | `00:20.16–00:22.64` | 2.48s | DISS | `LIVE` | Highway of Death destroyed Iraqi vehicles (pan) | *(clean footage)* | Desert Storm 1991 |
| 10 | `00:22.64–00:28.68` | 6.04s | DISS | `QUOTE-BG` | Darkened burning oil smoke rising | Red `“` + Typewriter serif quote (Slipchenko, **RAND R-4164-AF**) | Desert Storm 1991 |
| 11 | `00:28.68–00:30.72` | 2.04s | DISS | `LIVE` | B-52 Stratofortress touching down / low pass | *(clean footage)* | Desert Storm 1991 |
| 12 | `00:30.72–00:32.76` | 2.04s | DISS | `LIVE` | Dark briefing room silhouette pointing at screen | *(clean footage)* | Desert Storm 1991 |
| 13 | `00:32.76–00:35.36` | 2.60s | DISS | `LIVE` | F-14 Tomcat flying right-to-left / gear down | `U.S. NAVY, 1975` / **`TAKEOFF TO SHOOTDOWN`** | US Navy/USAF Archival |
| 14 | `00:35.36–00:38.00` | 2.64s | DISS | `LIVE` | Formal Kremlin state banquet table | `MOSCOW, 1988` | USIA/DoD Summit |
| 15 | `00:38.00–00:41.80` | 3.80s | DISS | `LIVE` | Heavily darkened ARCENT briefing officer | Counter `4`→**`5 MIN`** / crimson bar `AVERAGE LIFE OF AN IRAQI PILOT IN THE AIR` | Desert Storm 1991 |
| 16 | `00:41.80–00:46.80` | 5.00s | DISS | `KB-STILL` | Aerial destroyed radar site (`+1.42%/s` zoom, `+0.43%/s` panX) | Crimson bar: `IRAQI RADAR SITE - DESTROYED, MARCH 1991` | DoD/NARA Still |
| 17 | `00:46.80–00:49.44` | 2.64s | DISS | `LIVE` | Soviet generals standing in row at ceremony | `MOSCOW, 1988` / **`BOUGHT FROM MOSCOW`** | USIA/DoD Summit |
| 18 | `00:49.44–00:52.12` | 2.68s | DISS | `LIVE` | Military truck convoy driving down desert highway | *(clean footage)* | Desert Storm 1991 |
| 19 | `00:52.12–00:56.40` | 4.28s | DISS | `KB-STILL` | Destroyed T-72 tank (`+1.96%/s` zoom, `+0.51%/s` panX) | Crimson bar: `IRAQI T-72 - KUWAIT, 1991` | DoD/NARA Still |
| 20 | `00:56.40–00:58.04` | 1.64s | DISS | `DRAM` | Actors in Soviet officer uniforms looking grim | Crimson bar: `DRAMATIZED - U.S. ARMY TRAINING FILM` | US Army OPFOR Film |
| 21 | `00:58.04–00:59.80` | 1.76s | DISS | `LIVE` | Vintage prop/jet aircraft silhouettes over clouds | *(clean footage)* | US Navy/USAF Archival |
| 22 | `00:59.80–01:03.24` | 3.44s | DISS | `LIVE` | Soviet generals applauding/standing in hall | `MOSCOW, 1988` / **`THEY WROTE IT DOWN`** / `OR SAID IT IN A HALLWAY` | USIA/DoD Summit |
| 23 | `01:03.24–01:05.84` | 2.60s | DISS | `LIVE` | Soviet cruiser steaming right-to-left (`pan/zoom`) | `MEDITERRANEAN, 1969` | US Navy/USAF Archival |
| 24 | `01:05.84–01:09.04` | 3.20s | DISS | `LIVE` | Dark green-tinted bunker/hill silhouette | Tilted red rubber stamp: **`THE PAPER TRAIL`** | Desert Storm 1991 |
| 25 | `01:09.04–01:11.60` | 2.56s | DISS | `LIVE` | Carrier flight-deck director signaling aircraft `203` | `U.S. NAVY, 1975` | US Navy/USAF Archival |
| 26 | `01:11.60–01:15.52` | 3.92s | WIPE | `GFX-CTA` | Animated stripe wipe → spinning/pop crest logo | **`AWM SANDBOX* / PRESENTS`** | Channel Bumper/CTA |
| 27 | `01:15.52–01:19.00` | 3.48s | FADE | `LIVE` | Kremlin honor guard goose-stepping past camera | `MOSCOW, 1988` | USIA/DoD Summit |
| 28 | `01:19.00–01:22.32` | 3.32s | DISS | `LIVE` | Soviet naval warship silhouette on horizon | `FILMED 1968` | US Navy/USAF Archival |
| 29 | `01:22.32–01:28.72` | 6.40s | FADE | `GFX-CTA` | Animated counter (`297→864→1,000`) + progress bar | **`ROAD TO 1,000`** / `FILM NUMBER ONE · THE COUNTER STARTS HERE` / `SUBSCRIBE` | Channel Bumper/CTA |
| 30 | `01:28.72–01:31.40` | 2.68s | FADE | `LIVE` | Kremlin military band / honor guard formation | `MOSCOW, 1988` | USIA/DoD Summit |
| 31 | `01:31.40–01:37.56` | 6.16s | DISS | `GFX-CTA` | Animated YouTube Subscribe/Bell/Like cursor click | **`JOIN THE AWM SANDBOX`** / `NEW STORIES EVERY WEEK` | Channel Bumper/CTA |
| 32 | `01:37.56–01:42.08` | 4.52s | FADE | `CH-CARD` | Blurred/darkened tank still (`+0.52%/s` zoom) | `CHAPTER 01` / **`THE ARMY`** / red brush **`MOSCOW BUILT`** / `IRAQ, 1990` | Chapter Card |
| 33 | `01:42.08–01:45.56` | 3.48s | DISS | `LIVE` | Heavy green night-vision graded armored vehicle | **`4TH LARGEST ARMY`** / `PENTAGON REPORT TO CONGRESS, 1992` | Desert Storm 1991 |
| 34 | `01:45.56–01:47.72` | 2.16s | DISS | `LIVE` | High-angle dense column of desert supply trucks | *(clean footage)* | Desert Storm 1991 |
| 35 | `01:47.72–01:50.92` | 3.20s | DISS | `KB-STILL` | Wrecked MiG-29 nose (`+3.64%/s` zoom, `+0.69%/s` panX) | Crimson bar: `IRAQI MIG-29 - WRECKED, 1991` | DoD/NARA Still |
| 36 | `01:50.92–01:59.96` | 9.04s | DISS | `MAP` | 2D vector map of Iraq; slow pull/pan + pulsing concentric white radar rings on Baghdad | Top dark bar: **`58 MISSILE BATTERIES AROUND BAGHDAD`** | Custom Vector Map |
| 37 | `01:59.96–02:00.92` | 0.96s | FADE | `LIVE` | Two U.S. Navy sailors in ship CIC | `USS MISSOURI, 1988` | US Navy/USAF Archival |
| 38* | `02:00.92–02:04.52` | 3.60s | HARD* | `LIVE` | Analog shipboard radar scope sweep (internal cut) | `USS MISSOURI, 1988` / **`KARI = IRAK`** / `THE FRENCH-BUILT AIR DEFENSE NETWORK` | US Navy/USAF Archival |
| 39 | `02:04.52–02:08.20` | 3.68s | DISS | `LIVE` | Strategic bomber silhouette crossing bright sky | `FILMED 1968` | US Navy/USAF Archival |
| 40 | `02:08.20–02:13.08` | 4.88s | DISS | `DRAM` | Soviet officer actor moving pieces on terrain table | `DRAMATIZED - U.S. ARMY TRAINING FILM` | US Army OPFOR Film |
| 41 | `02:13.08–02:18.92` | 5.84s | DISS | `LIVE` | Night SAM/missile launch flare from launcher | `KOMSOMOLSKAYA PRAVDA - 23 FEBRUARY 1991` / **`"I TAUGHT SADDAM'S ACES TO FLY"`** / `LT. COL. SERGEI BEZLYUDNII` | Desert Storm 1991 |
| 42 | `02:18.92–02:21.24` | 2.32s | DISS | `LIVE` | Soviet red-star military drummers marching | `MOSCOW, 1988` | USIA/DoD Summit |
| 43 | `02:21.24–02:24.28` | 3.04s | DISS | `LIVE` | Soviet guided-missile cruiser silhouette at sea | `MEDITERRANEAN, 1969` | US Navy/USAF Archival |
| 44 | `02:24.28–02:27.40` | 3.12s | DISS | `LIVE` | Uniformed officer pointing at large wall map | *(clean footage)* | Desert Storm 1991 |
| 45 | `02:27.40–02:34.72` | 7.32s | DISS | `MAP` | 2D vector map panning north from Iraq to `SOVIET UNION`, animated white distance line | Red badge: **`200 KM`** | Custom Vector Map |
| 46 | `02:34.72–02:39.52` | 4.80s | FADE | `DRAM` | Two Soviet officer actors studying map table | `DRAMATIZED - U.S. ARMY TRAINING FILM` / **`IT RAN THE NUMBERS`** | US Army OPFOR Film |
| 47* | `02:39.52–02:43.76` | 4.24s | HARD* | `DRAM` | Reverse angle of Soviet officers at map table | Crimson bar: `DRAMATIZED - U.S. ARMY TRAINING FILM` | US Army OPFOR Film |
| 48 | `02:43.76–02:48.68` | 4.92s | DISS | `LIVE` | Tanks lined along desert horizon | **`THE MODELS GOT IT WRONG`** / `V. TSYGICHKO, LECTURE AT NATO HEADQUARTERS` | Desert Storm 1991 |
| 49 | `02:48.68–02:50.88` | 2.20s | DISS | `LIVE` | Handheld pan across blown-open Iraqi armored hull | *(clean footage)* | Desert Storm 1991 |
| 50* | `02:50.88–02:52.96` | 2.08s | HARD* | `LIVE` | Tighter shot inside burnt vehicle wreckage | *(clean footage)* | Desert Storm 1991 |
| 51 | `02:52.96–02:59.64` | 6.68s | DISS | `KB-STILL` | Close portrait of Akhromeyev (`+1.91%/s` zoom, `+0.34%/s` panX) | Crimson bar: `MARSHAL SERGEI AKHROMEYEV - WASHINGTON, 1988` | DoD/NARA Still |
| 52 | `02:59.64–03:04.28` | 4.64s | DISS | `LIVE` | Akhromeyev speaking/smiling with Adm. Crowe (live video) | Crimson bar: `WITH ADM. WILLIAM CROWE, 1988` | USIA/DoD Summit |
| 53 | `03:04.28–03:12.76` | 8.48s | DISS | `QUOTE-BG` | Darkened Pentagon honor guard ceremony | Red `“` + Typewriter serif quote (Akhromeyev, *Avanti!*, 13–14 Jan 1991, RAND R-4164-AF p. 21) | USIA/DoD Summit |
| 54 | `03:12.76–03:16.72` | 3.96s | DISS | `LIVE` | Shipboard radar array rotating against sky | `MEDITERRANEAN, 1972` / **`REMEMBER THAT LINE`** | US Navy/USAF Archival |
| 55 | `03:16.72–03:21.24` | 4.52s | FADE | `CH-CARD` | Blurred/darkened radar photo reuse (`+0.48%/s` zoom) | `CHAPTER 02` / **`THE FIRST`** / red brush **`NIGHT`** / `17 JANUARY 1991` | Chapter Card |
| 56 | `03:21.24–03:25.88` | 4.64s | DISS | `LIVE` | Night Baghdad anti-aircraft tracer streaks | `TASS - 17 JANUARY 1991` / **`"THE BASIC BLOWS... WERE STRUCK BY THE AIR FORCES"`** | Desert Storm 1991 |
| 57 | `03:25.88–03:29.96` | 4.08s | DISS | `LIVE` | Soviet warship superstructure silhouette at sea | `MEDITERRANEAN, 1969` | US Navy/USAF Archival |
| 58 | `03:29.96–03:32.40` | 2.44s | DISS | `LIVE` | Night naval launch / bright white shipboard plume | *(clean footage)* | Desert Storm 1991 |
| 59 | `03:32.40–03:37.32` | 4.92s | DISS | `LIVE` | Close-up A-10 Warthog shark-mouth nose art | `KRASNAYA ZVEZDA - 19 JANUARY 1991` / **`"COMPARABLE TO THE FORCE OF NUCLEAR WEAPONS"`** | Desert Storm 1991 |
| 60* | `03:37.32–03:38.00` | 0.68s | HARD* | `LIVE` | Brief flash of aircraft/munitions (internal cut) | *(Krasnaya Zvezda quote persists)* | Desert Storm 1991 |
| 61 | `03:38.00–03:43.20` | 5.20s | DISS | `LIVE` | Soviet military brass band marching past camera | `MOSCOW, 1988` | USIA/DoD Summit |
| 62 | `03:43.20–03:48.28` | 5.08s | DISS | `LIVE` | Uniformed briefing officer gesturing with hands | *(clean footage)* | Desert Storm 1991 |
| 63 | `03:48.28–03:52.64` | 4.36s | DISS | `LIVE` | Soviet naval mast & deckhouse | `MEDITERRANEAN, 1969` / **`31 JANUARY`** / `GEN. S. BOGDANOV: "UNWISE" TO PREDICT IRAQ'S DEFEAT` | US Navy/USAF Archival |
| 64 | `03:52.64–03:56.68` | 4.04s | DISS | `LIVE` | Military helicopter flying past tall obelisk/tower | *(clean footage)* | Desert Storm 1991 |
| 65 | `03:56.68–04:01.24` | 4.56s | DISS | `LIVE` | Soviet soldiers marching in crisp formation | `MOSCOW, 1988` / **`TECHNOLOGY DOESN'T DECIDE WARS`** / `PEOPLE DO - GEN. BOGDANOV` | USIA/DoD Summit |
| 66 | `04:01.24–04:07.40` | 6.16s | DISS | `LIVE` | U.S. & Soviet flags flying side by side in wind | `MOSCOW, 1988` / **`1 FEBRUARY`** / `GEN. V. LOBOV: WAIT FOR THE GROUND WAR` | USIA/DoD Summit |
| 67 | `04:07.40–04:11.88` | 4.48s | DISS | `LIVE` | Soviet cruiser silhouette against bright horizon | `MEDITERRANEAN, 1969` / **`6 FEBRUARY`** / `GEN. I. MALTSEV: NOT BY "AVIATION ALONE"` | US Navy/USAF Archival |
| 68 | `04:11.88–04:16.00` | 4.12s | DISS | `LIVE` | Soviet submarine running on surface in dark sea | `FILMED 1968` | US Navy/USAF Archival |
| 69 | `04:16.00–04:21.12` | 5.12s | HARD | `LIVE` | Armored vehicles driving down dusk desert track | *(clean footage)* | Desert Storm 1991 |
| 70 | `04:21.12–04:26.36` | 5.24s | DISS | `LIVE` | Soviet sailors lined along ship railing | `MEDITERRANEAN, 1972` / **`"FAIRLY PROTRACTED"`** / `AKHROMEYEV, MID-WAR` | US Navy/USAF Archival |
| 71 | `04:26.36–04:31.64` | 5.28s | DISS | `LIVE` | Bomber crossing warm pink sky (16mm cue dots @ `4:27.56`) | `FILMED 1968` | US Navy/USAF Archival |
| 72 | `04:31.64–04:36.16` | 4.52s | DISS | `LIVE` | Overhead top-down tracking shot of swing-wing jet | *(clean footage)* | US Navy/USAF Archival |
| 73 | `04:36.16–04:41.56` | 5.40s | DISS | `LIVE` | Wide Red Square / Kremlin marching formation | `MOSCOW, 1988` / **`5 - 7 DAYS`** / `SOVIET THEORY: AIR OPERATION BEFORE THE TANKS ROLL` | USIA/DoD Summit |
| 74 | `04:41.56–04:46.04` | 4.48s | DISS | `LIVE` | Soviet generals walking/inspecting at ceremony | `MOSCOW, 1988` | USIA/DoD Summit |
| 75 | `04:46.04–04:50.52` | 4.48s | FADE | `CH-CARD` | Blurred/darkened desert armor still | `CHAPTER 03` / **`THE MAN`** / red brush **`IN BAGHDAD`** / `GEN. V. FILATOV` | Chapter Card |
| 76 | `04:50.52–04:55.76` | 5.24s | DISS | `LIVE` | Coalition soldier in NBC gas mask in sand trench | *(clean footage)* | Desert Storm 1991 |
| 77 | `04:55.76–04:56.36` | 0.60s | DISS | `LIVE` | Brief desert oil well / dark smoke horizon | *(clean footage)* | Desert Storm 1991 |
| 78* | `04:56.36–04:59.08` | 2.72s | HARD* | `LIVE` | Military truck silhouetted against thick smoke | *(clean footage)* | Desert Storm 1991 |
| 79 | `04:59.08–05:04.36` | 5.28s | DISS | `LIVE` | Coalition troops in 6-color desert camo walking | *(clean footage)* | Desert Storm 1991 |
| 80 | `05:04.36–05:07.28` | 2.92s | DISS | `LIVE` | Silhouetted U.S. soldier standing on desert ridge | Tilted red rubber stamp: **`"SECOND VIETNAM"`** | Desert Storm 1991 |
| 81* | `05:07.28–05:09.32` | 2.04s | HARD* | `LIVE` | Silhouetted soldier second camera angle | *(red stamp `"SECOND VIETNAM"` persists)* | Desert Storm 1991 |
| 82 | `05:09.32–05:12.80` | 3.48s | DISS | `LIVE` | U.S. tanks advancing across crimson-graded desert | **`100 HOURS`** / `GROUND WAR: 24 - 28 FEBRUARY 1991` | Desert Storm 1991 |
| 83* | `05:12.80–05:14.40` | 1.60s | HARD* | `LIVE` | Interior shot of tank/IFV crewman (internal cut) | *(`100 HOURS` persists)* | Desert Storm 1991 |
| 84 | `05:14.40–05:21.36` | 6.96s | DISS | `LIVE` | Darkened wrecked Iraqi tank background | Split stat: `IRAQI TANKS LOST` **`~3,800`** \| `U.S. TANKS LOST IN COMBAT` **`15`** / `PENTAGON FINAL REPORT TO CONGRESS, 1992` | Desert Storm 1991 |
| 85 | `05:21.36–05:25.32` | 3.96s | FADE | `LIVE` | U.S. military vehicle convoy kicking up desert dust | *(clean footage)* | Desert Storm 1991 |
| 86 | `05:25.32–05:33.56` | 8.24s | DISS | `GFX-CTA` | Darkened tank hull + YouTube comment UI typing | **`WHERE WERE YOU IN JANUARY 1991?`** / `Tulsa. I was 14. Dad: 1st Infantry Division\|` / `TELL ME IN THE COMMENTS` | Channel Bumper/CTA |
| 87 | `05:33.56–05:37.00` | 3.44s | FADE | `LIVE` | F-14 Tomcat taxiing on aircraft carrier flight deck | `U.S. NAVY, 1975` | US Navy/USAF Archival |
| 88 | `05:37.00–05:39.36` | 2.36s | DISS | `LIVE` | Coalition wheeled APC/LAV driving on paved road | *(clean footage)* | Desert Storm 1991 |
| 89 | `05:39.36–05:43.56` | 4.20s | DISS | `LIVE` | Sandbagged desert command tent / bunker | *(clean footage)* | Desert Storm 1991 |
| 90 | `05:43.56–05:48.80` | 5.24s | FADE | `CH-CARD` | Blurred/darkened Iraqi artillery piece & troops | `CHAPTER 04` / **`WEAK`** / red brush **`SPOTS`** / `MOSCOW, LATE FEBRUARY 1991` | Chapter Card |
| 91 | `05:48.80–05:50.32` | 1.52s | HARD | `LIVE` | Outdoor Moscow diplomatic crowd / gathering | `MOSCOW, 1988` | USIA/DoD Summit |
| 92 | `05:50.32–06:00.00` | 9.68s | DISS | `KB-STILL` | Yazov portrait (`+1.51%/s` zoom, `+0.26%/s` panX); darkens @ `5:57.5` for quote overlay | Crimson bar: `MARSHAL DMITRY YAZOV - SOVIET DEFENSE MINISTER (1989 PHOTO)` → Quote `"We have weak s..."` @ `05:58` | DoD/NARA Still |

---

## 4. Motion, Camera & Ken Burns Forensics

### 4.1 Exact Ken Burns Mathematical Formula (All 5 Foreground Stills + 2 Chapter Backgrounds)
Measured via 30-iteration Gauss-Newton Lucas-Kanade 2D similarity alignment at `426×240` on the clean shot interior (excluding transition margins, vignette corners, and bottom caption bars):

| Shot | Subject | Measured Window (`dt`) | Zoom Rate (`%/s`) | Est. Full-Shot Scale | Horizontal Drift (`panX`) | Vertical Drift (`panY`) | Warped NCC | Residual Reduction |
|---|---|---|---:|---:|---:|---:|---:|---:|
| **S16** | Iraqi Radar Site (1991) | `42.8–46.0s` (`3.2s`) | **`+1.42%/s`** | `1.00 → 1.071` (`+7.1%`) | **`+0.43%/s`** (right) | `+0.00%/s` | `0.9818` | `71%` (`r=0.29`) |
| **S19** | Iraqi T-72 Tank (1991) | `52.8–55.6s` (`2.8s`) | **`+1.96%/s`** | `1.00 → 1.084` (`+8.4%`) | **`+0.51%/s`** (right) | `+0.01%/s` | `0.9889` | `79%` (`r=0.21`) |
| **S35** | Wrecked MiG-29 (1991) | `108.0–110.2s` (`2.2s`) | **`+3.64%/s`** | `1.00 → 1.116` (`+11.6%`) | **`+0.69%/s`** (right) | `+0.02%/s` | `0.9773` | `77%` (`r=0.23`) |
| **S51** | Marshal Akhromeyev (1988) | `173.6–179.0s` (`5.4s`) | **`+1.91%/s`** | `1.00 → 1.128` (`+12.8%`) | **`+0.34%/s`** (right) | `+0.00%/s` | `0.9915` | `75%` (`r=0.25`) |
| **S92** | Marshal Yazov (1989 Photo) | `351.2–356.6s` (`5.4s`) | **`+1.51%/s`** | `1.00 → 1.11–1.14` | **`+0.26%/s`** (right) | `+0.01%/s` | `0.9948` | `73%` (`r=0.27`) |
| **S32** | Ch. 01 BG Still (Tank) | `99.0–101.2s` (`2.2s`) | **`+0.52%/s`** | `1.00 → 1.024` (`+2.4%`) | `-0.00%/s` | `-0.01%/s` | `0.9643` | *(blurred)* |
| **S55** | Ch. 02 BG Still (Radar) | `197.8–200.5s` (`2.7s`) | **`+0.48%/s`** | `1.00 → 1.022` (`+2.2%`) | `-0.00%/s` | `-0.01%/s` | `0.9689` | *(blurred)* |

**Forensic Takeaway:** Every foreground photo uses a **single standardized Ken Burns template**:
- **Scale:** Linear push-in from `1.00` to `~1.08–1.12` over the duration of the shot (`+1.4% to +3.6%/s`, i.e., **total target zoom ≈ +8% to +12% regardless of clip length**, so shorter clips like the `3.2s` MiG-29 move faster per second than the `6.7s` Akhromeyev portrait!).
- **Pan:** Subtle rightward image translation (`+1.4% to +2.2%` of frame width across the clip, i.e., virtual camera panning slightly left) with **strictly locked Y-axis (`panY = 0.00%`)**.
- **Chapter Card Backgrounds:** Slower centered push-in (`+0.50%/s`, zero pan) under heavy Gaussian blur + ~70% darkening.

### 4.2 Custom Animated Map Choreography (`S36` & `S45`)
- **`S36` (`01:50.92–01:59.96`, 9.04s) — Baghdad Air Defense:** Simplified low-vertex GeoJSON polygons (Iraq crimson `#9d2834`, surrounding Middle East parchment `#867150`, Persian Gulf deep slate-navy `#090d13`, crisp `1.5px` dark borders). Camera performs a gentle pull/re-center (`zoom ≈ -0.7%/s`) while **3–4 concentric crisp white radar rings** expand/pulse continuously around the white Baghdad node dot; a full-width translucent black top ticker banner (`58 MISSILE BATTERIES AROUND BAGHDAD`) anchors the top 10% of frame.
- **`S45` (`02:27.40–02:34.72`, 7.32s) — Iraq-to-USSR Border Proximity:** Starts framed on Iraq (`02:28`), then smoothly pans northward (`panY = +0.54%/s`, `panX = -0.36%/s`) to reveal the southern Transcaucasian border of the `SOVIET UNION` (dark burgundy `#331a1b`) and Caspian Sea; a crisp **white vector measuring line** animates between northern Iraq and the Soviet border, triggering a dark-crimson pill callout (`#7d1c23`): **`200 KM`**.

### 4.3 Live-Action Archival Video & Zero-AI Confirmation
- **77 of 92 shots (75.4% of runtime)** are authentic live-action historical video clips (confirmed by independent object motion — waving flags, marching bands, ocean wakes, jet flybys, talking officials like Adm. Crowe in `S52` where `face_diff = 0.0731` vs `bg_diff = 0.0266`, and authentic 16mm telecine reel-change cue dots `O O O O` flashed at `04:27.56` in `S71`).
- **0 AI-generated clips or stills** appear anywhere in `0:00–6:00`. (Only the circular `AWM SANDBOX` keffiyeh-eagle mascot emblem is a modern illustrated/vector channel logo.)

---

## 5. Visual Styling, Color Grade, Framing & Typography System

### 5.1 Aspect Ratio Handling (4:3 Archival in 16:9 Canvas)
- **Method: 100% Full-Bleed Scale-and-Crop (NO pillarboxes, NO blurred sidebars).**
- Quantitative proof at the exact 4:3 boundary inside `854×480` (`x = 107px` and `x = 747px`): horizontal edge gradient across `x=107` averages `0.34–1.27` vs interior average `2.35–8.22` — **zero vertical seam**. Every 4:3 telecine clip (1968–1991) and 3:2 photo is scaled up ~133% horizontally and cropped to fill 16:9 edge-to-edge.
- **Special Still-Photo Treatment:** Foreground DoD stills (`S16`, `S19`, `S35`, `S51`, `S92`) receive a **radial tilt-shift peripheral Gaussian blur** (sharp oval center focus, softly defocused periphery) that disguises archival print grain/framing while directing the eye immediately to the subject.

### 5.2 Color Grading, Vignette & Synthetic Film Grain Telemetry (All 92 Shots)
| Visual Parameter | Median | Mean | P10–P90 Range | Forensic Interpretation |
|---|---:|---:|---|---|
| **Mean Luminance (`Y`, 0–1)** | **`0.217`** | `0.240` | `0.104 – 0.414` | Consistently moody, dark low-key exposure |
| **Shadow Floor (`p5 Y`)** | **`0.009`** | `0.018` | `0.003 – 0.041` | **True crushed blacks** (NOT lifted/faded matte blacks!) |
| **Highlight Ceiling (`p95 Y`)** | **`0.634`** | `0.595` | `0.246 – 0.865` | Rolled-off highlights; warm cream whites, rarely clipped |
| **HSV Saturation** | **`0.406`** | `0.429` | `0.250 – 0.619` | Moderately desaturated archival feel (except intentional red accents & 2 green-tinted clips `S24`/`S33`) |
| **Warmth (`R − B`)** | **`+0.082`** | `+0.086` | `+0.030 – +0.163` | Consistent **warm sepia/amber-olive cast** unifying 1968–1991 sources |
| **Green/Magenta Tint (`G − (R+B)/2`)** | **`0.000`** | `+0.001` | `-0.019 – +0.014` | Neutral midtone tint (except intentional night-vision green grade on `S24` & `S33`, `rb = -0.12`) |
| **Radial Vignette (`Corner / Center Y`)** | **`0.192`** | `0.236` | `0.089 – 0.394` | **Heavy, signature dark vignette** — corners are **76%–91% darker** than center! |
| **Temporal Film Grain (`HF std / 255`)** | `2.5–6.2` | — | `0.32` (CTA) vs `6.20` (Maps) | **Global synthetic grain/dust overlay** applied heavily over vector maps (`5.6–6.2`) so flat graphics match 16mm archival (`3.49`), turned off on clean YouTube UI cards (`0.32`) |

### 5.3 Exact Brand Color Palette (Sampled from Full-Res `854×480` PNGs)
- **Hero Text White:** `#e8e4dc` (warm off-white / bone) with soft **crimson outer glow** (`rgba(180, 30, 30, 0.45)`)
- **Primary Editorial Crimson Accent:** `#b52429` – `#bf3534` (quote mark `“`, chapter brush script, horizontal rules, rubber stamps)
- **Caption Bar / Badge Dark Crimson:** `#5c131c` – `#7d1c23` (lower-center photo/disclosure bars, `5 MIN` ribbon, `200 KM` badge, CTA pills)
- **Archival Provenance Corner Pill:** `#220b0c` translucent dark maroon (`~75%` opacity) with muted light-gray text (`#a8a29e`)
- **Quote Attribution Gold:** `#d4cb92` (desaturated warm brass/parchment)
- **Tactical Map Palette:** Iraq `#9d2834`, USSR `#331a1b`, Landmass parchment `#867150`–`#a68c64`, Water `#090d13`.

### 5.4 Complete Typography, HUD & Graphic Template System (9 Distinct Archetypes)
1. **Persistent Watermark:** Circular `AWM SANDBOX` crest badge locked in top-right (`~52×52px` at 480p, `~30–35%` opacity, visible on every documentary frame).
2. **Archival Provenance Corner Pill (Bottom-Left):** Tiny uppercase tracked sans-serif inside dark `#220b0c` rectangle (`WASHINGTON, 1990`, `MOSCOW, 1988`, `U.S. NAVY, 1975`, `USS MISSOURI, 1988`, `MEDITERRANEAN, 1969`, `MEDITERRANEAN, 1972`, `FILMED 1968`).
3. **Hero Kinetic On-Screen Titles (Lower-Third / Center):** Heavy geometric uppercase sans-serif (Montserrat ExtraBold / Gotham Black style) in `#e8e4dc` with soft red outer glow, revealed via **staggered character-by-character scale/drop pop-in** (caught mid-animation at `04:22.0` on `"FAIRLY PROTRACTED"`). When paired with a subtitle (e.g., `VLADIMIR SLIPCHENKO`, `KARI = IRAK`, `1 FEBRUARY`, `31 JANUARY`), separated by a thin **crimson horizontal rule (`#8b1a1a`, 2px)** above clean wide-tracked uppercase sans-serif metadata.
4. **Source Headline / Press Quote Banner (Lower-Third):** Small pale-gold/white tracked publication+date line (`KOMSOMOLSKAYA PRAVDA - 23 FEBRUARY 1991`, `KRASNAYA ZVEZDA - 19 JANUARY 1991`, `TASS - 17 JANUARY 1991`) → thin crimson rule → bold uppercase white quote typing/cascading in → speaker credit below.
5. **Full-Screen Pull-Quote Card (`S10`, `S53`, `S92` end):** Darkened (~65%) blurred archival video background + centered large red opening quote mark `“` + editorial **serif** body (Libre Baskerville / Georgia style) revealed **typewriter-style** (`~25–30 chars/sec`) + wide-tracked **gold** attribution (`— MAJ. GEN. V. SLIPCHENKO, MARCH 1991, QUOTED IN RAND R-4164-AF`).
6. **Documentary Photo / Disclosure Caption Bar (Bottom-Center):** Solid dark crimson bar (`#5c131c`) with crisp wide-tracked uppercase white sans-serif (`IRAQI RADAR SITE - DESTROYED, MARCH 1991`, `DRAMATIZED - U.S. ARMY TRAINING FILM`, `MARSHAL DMITRY YAZOV - SOVIET DEFENSE MINISTER (1989 PHOTO)`).
7. **Chapter Title Card (`S32`, `S55`, `S75`, `S90`):** Blurred/darkened Ken Burns DoD still (`+0.5%/s` zoom) + `─── CHAPTER 0X ───` kicker + condensed bold **serif** Line 1 (`THE ARMY`, `THE FIRST`, `THE MAN`, `WEAK`) + distressed crimson **brush-script** Line 2 (`MOSCOW BUILT`, `NIGHT`, `IN BAGHDAD`, `SPOTS`, animated left-to-right brush reveal) + tracked small date/location kicker below.
8. **Big-Number Stat Callouts (`S15`, `S84`):** Animated counting digits (`4 → 5 MIN`) or two-column split comparison separated by a vertical crimson hairline (`~3,800` white glow `|` `15` red glow) with dark crimson subtitle ribbon / Pentagon report citation.
9. **Distressed Rubber-Stamp Overlays (`S24`, `S80–S81`):** Tilted (`~-11°` CCW) bordered crimson stamp box (`THE PAPER TRAIL`, `"SECOND VIETNAM"`) stamped over atmospheric silhouetted footage.
10. **YouTube Channel & Engagement Graphics (`S26`, `S29`, `S31`, `S86`):** Diagonal dark-red striped military bumper (`AWM SANDBOX PRESENTS`), minimalist dark subscriber counter (`ROAD TO 1,000`), animated Subscribe/Bell/Like cursor prompt (`JOIN THE AWM SANDBOX`), and mid-roll dark-mode YouTube comment box mockup (`WHERE WERE YOU IN JANUARY 1991?` with live-typed example comment).

---

## 6. Clip-Sourcing Intelligence (`0:00–6:00`)

### 6.1 Exact Runtime & Shot Distribution by Source Category (Sums to 100.0%)

| Clip Source Category | Shots | Runtime | % of 6:00 | Provenance & Exact Acquisition Channel |
|---|---:|---:|---:|---|
| **1. Operation Desert Storm / DoD Combat & ARCENT Briefing Reels (1991)** | 37 | 124.24s | **34.5%** | **NARA / DVIDS / Internet Archive** public-domain U.S. DoD Desert Storm combat camera reels (B-52, A-10 shark-mouth, ARCENT briefings, night Baghdad AAA/tracers, Highway of Death, Bradley/Abrams advances, NBC gas-mask foxhole, convoys, destroyed armor). |
| **2. USIA / DoD Cold War Summit & Moscow/DC Reels (1988–1990)** | 18 | 67.92s | **18.9%** | **NARA / USIA / White House TV Office** public-domain summit films: (a) *1988 Reagan–Gorbachev Moscow Summit* (`MOSCOW, 1988` — 14 shots recycled across all 6 min: Kremlin dome, cathedrals, Red Square honor guard, drummers, brass band, banquet, generals, twin flags!), (b) *1990 Washington Summit* (`WASHINGTON, 1990` Soviet flag), (c) *July 1988 Marshal Akhromeyev Pentagon Visit* (with Adm. Crowe + Pentagon honor guard). |
| **3. U.S. Navy / USAF Cold War Surveillance & Fleet Reels (1968–1988)** | 18 | 63.60s | **17.7%** | **NARA / U.S. Navy / USAF** public-domain Cold War fleet/recon films, explicitly date-labeled: `MEDITERRANEAN, 1969` (Sixth Fleet surveillance of Soviet cruisers — 5 shots), `FILMED 1968` (Soviet sub, warships, strategic bombers w/ 16mm cue dots — 4 shots), `U.S. NAVY, 1975` (F-14 Tomcat & carrier deck — 3 shots), `MEDITERRANEAN, 1972` (rotating shipboard radar & Soviet crew — 2 shots), `USS MISSOURI, 1988` (CIC radar operators & scope — 2 shots), plus 2 Cold War jet clips. |
| **4. DoD / NARA Archival Still Photos (Ken Burns)** | 5 | 28.84s | **8.0%** | **Wikimedia Commons / NARA / Defense Imagery (DoD public domain)**: `IRAQI RADAR SITE` (Mar 1991), `IRAQI T-72` (Kuwait 1991), `IRAQI MIG-29` (1991), `MARSHAL SERGEI AKHROMEYEV` (Washington 1988), `MARSHAL DMITRY YAZOV` (1989 DoD/Wikimedia photo). *(Plus 3 additional blurred DoD stills behind Chapters 01–04.)* |
| **5. Channel Branding & YouTube CTA Graphics** | 4 | 24.72s | **6.9%** | Custom motion graphics (After Effects / Remotion / Premiere MOGRT): `AWM SANDBOX PRESENTS`, `ROAD TO 1,000`, `JOIN THE AWM SANDBOX`, and `WHERE WERE YOU IN JANUARY 1991?` comment box. |
| **6. Chapter Title Cards** | 4 | 18.76s | **5.2%** | Reusable motion-graphics template over blurred/darkened Ken Burns DoD stills (Chapters 01–04; Chapter 02 directly reuses the `S16` Iraqi Radar Site still). |
| **7. Custom 2D Vector Animated Maps** | 2 | 16.36s | **4.5%** | Custom simplified-GeoJSON 2D maps rendered with textured parchment + crimson fills, vector rings/distance lines, and heavy synthetic film grain (`58 MISSILE BATTERIES AROUND BAGHDAD`, `200 KM` Iraq–USSR border). |
| **8. U.S. Army Cold War OPFOR Training Film** | 4 | 15.56s | **4.3%** | **NARA / Internet Archive** public-domain 1970s–80s U.S. Army training film depicting Soviet General Staff officers around a war-game map table — ethically disclosed via `DRAMATIZED - U.S. ARMY TRAINING FILM` bar. |
| **TOTAL** | **92** | **360.00s** | **100.0%** | **100% public-domain archival + custom 2D graphics; 0% copyrighted TV news; 0% AI video/stills.** |

### 6.2 How the Creator Solved "Soviet B-Roll Scarcity" (Crucial Sourcing Lesson)
Authentic 1991 Soviet General Staff indoor footage does not exist in public-domain archives. Instead of generating cheesy AI video or risking copyright strikes from Russian state TV, the creator solved this with **three brilliant, legally bulletproof documentary workarounds**:
1. **Public-Domain U.S. Coverage of Soviet Subjects:** Used NARA/USIA footage from the **1988 Moscow Summit** (`MOSCOW, 1988`), **1988 Akhromeyev Pentagon Visit** (`WASHINGTON, 1988`), and **U.S. Sixth Fleet Soviet naval surveillance reels** (`MEDITERRANEAN, 1969/1972`, `FILMED 1968`) — all U.S. federal works (17 U.S.C. §105 public domain!).
2. **Disclosed Cold War Training Film Dramatization:** Cut 4 separate scenes from a single public-domain U.S. Army OPFOR training film (`DRAMATIZED - U.S. ARMY TRAINING FILM`) whenever the script describes Soviet General Staff officers running war-game models around a map table.
3. **Radical Transparency via Corner Provenance Pills:** Stamping `MOSCOW, 1988` or `U.S. NAVY, 1975` in the lower-left turns archival substitution from a weakness into a **credibility superpower** — signaling rigorous historical honesty to military-history viewers.

---

## 7. Actionable Replication Spec for `doc-studio`
To faithfully reproduce this exact visual signature in an automated Remotion / FFmpeg documentary pipeline:
- **Pacing Targets:** Hook (`0:00–1:00`) ASL **`2.7–3.0s`** (~20–22 shots); Body (`1:00+`) ASL **`4.0–4.5s`** (~14 shots/min), stretching to `7–9s` for maps, pull-quotes, and comparison stats.
- **Transitions:** Default **`xfade=fade:duration=0.22`** (`5–6 frames` @ 25fps / `6–7 frames` @ 30fps) between >75% of shots; **`fade=out/in` through black (`0.50–0.70s`)** exclusively for Chapter Cards, bumpers, and major act breaks.
- **Aspect Ratio & Grade Chain:** Full-bleed `scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080` → warm desaturated archival LUT (`sat ≈ 0.40`, `R−B ≈ +0.08`, crushed `p5` black floor) → radial dark vignette (`corner/center ≈ 0.19`) → subtle animated film-grain overlay (stronger on flat vector maps so `HF_std ≈ 5–6/255`).
- **Ken Burns Preset (Stills):** `scale: 1.00 → 1.10` linear across shot duration + `+1.8%` horizontal rightward drift (`panY = 0`), plus radial peripheral blur (`radial tilt-shift`) and dark crimson `#5c131c` bottom-center caption bar.
- **Typography Stack:** Bold geometric sans-serif (`Montserrat ExtraBold`) with soft crimson outer glow for kinetic callouts + editorial serif (`Libre Baskerville`) for typewriter pull-quotes + condensed serif + distressed red brush script (`#bf3534`) for Chapter Title Cards + muted `#220b0c` bottom-left provenance pills on all illustrative archival clips.
