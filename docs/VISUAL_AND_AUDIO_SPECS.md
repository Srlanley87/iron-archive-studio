# Visual, Editing & Audio/Voice Forensics Report — Part 2 (06:00–11:58) + Full Audio/Voice Analysis

**Source File**: `/home/antigravity/doc-studio/reference/ref_video.mp4` (`854x480`, 25.0 fps, H.264 Main, 718.40s / 11:58.40; audio 44.1 kHz stereo AAC-LC 128 kbps)  
**Channel Identified**: **AWM SANDBOX** (circular eagle-in-shemagh + stars-and-stripes badge watermark in top-right corner of every narrative frame)  
**Companion Audio Files**: `audio_stereo.wav` (44.1 kHz stereo, 646.42s), `audio_24k.wav` (24 kHz mono, 646.42s), `audio_stats.txt` (`-14.1 LUFS` integrated, `2.4 LU` LRA, `-1.4 dBFS` true peak)

> **CRITICAL FORENSIC FINDING — CORRUPTED DOWNLOAD GAP (09:14.12 – 10:26.56)**:  
> `ref_video.mp4` contains a **72.44-second corrupted bitstream chunk** from `09:14.12` (`554.12s`) to `10:26.56` (`626.56s`) with invalid H.264 NAL units (`Invalid NAL unit size`) and duplicate AAC packets (`channel element 0.0 duplicate`).
> - Visually, ffmpeg holds the last decoded frame (`09:13` `"17 JAN → 28 FEB"` timeline graphic) frozen across `09:14–10:25`, then glitches at `10:26` before recovering cleanly at `10:26.56`.
> - In audio, ffmpeg dropped **72.03 seconds** of corrupted AAC packets when extracting `audio_stereo.wav` and `audio_24k.wav` (`646.42s` vs `718.45s`). Consequently, **every WAV timestamp after `554.1s` (`09:14.1`) maps to `MP4_time ≈ WAV_time + 72.03s`** (verified via `transcript.json`: the sentence at `551.68–556.54s` splices mid-clause from *"Ten weeks later, some of those same men tried to..."* [Aug 1991 coup] directly into *"...[199]4 [GAO report], and it is not flattering. 92% of the bombs dropped were ordinary, unguided ones."*).
> - All ASL and shot metrics below are calculated strictly over the **285.96s of intact valid footage** in Part 2 (`360.00–554.12s` + `626.56–718.40s`).

---

## PART 1: VISUAL, EDITING & MOTION FORENSICS (06:00 – 11:58)

### 1.1 Editing Rhythm, Transition Signature & Motion Breakdown

Why ffmpeg's baseline `cuts.json` reported only 29 cuts (`ASL = 24.77s`): **over 75% of transitions in this video are ultra-short cross-dissolves (~5–7 frames / 0.20–0.28s)** rather than single-frame hard cuts, which defeats default scene-cut thresholds. Using 25 fps frame-difference, histogram intersection, structural correlation (`corr4`), and visual verification against all 4 contact sheets:

| Metric | Intact Part 2 (`06:00–09:14` + `10:26–11:58`) |
|---|---|
| **Valid Footage Analyzed** | **285.96 s** (`194.12s` Seg A + `91.84s` Seg B) |
| **Total Distinct Shots** | **68 shots** (67 narrative shots + 1 end screen) |
| **True Narrative ASL** (excl. 19.24s end screen) | **3.98 s** (Seg A: `3.88s`, Seg B: `4.27s`, Median: `~4.10s`, Typical range: `2.0–6.5s`) |
| **Overall ASL** (incl. 19.24s end screen) | **4.21 s** |
| **Dominant Transition** | **Short Cross-Dissolve (5–7 frames / 0.20–0.28s)** — ~65% of edits |
| **Secondary Transitions** | **Hard Cut** (~18%), **Medium Dissolve (10–19 frames / 0.40–0.76s)** (~7%), **Fade-to-Black** (~10%, reserved exclusively for Chapter Cards, Quote Cards, CTA Card, and Comment Prompt) |
| **Footage Composition (Part 2)** | **~88% Real Archival Video** (public-domain film/newsreel/training film), **~3% Slow-Zoom/Ken Burns Archival Stills**, **~9% Full-Screen Branded Motion Graphics** (Chapter Cards, CTA Card, End Screen). **0% AI-generated B-roll.** |
| **Maps Detected (06:00–11:58)** | **0 geographic maps** (only a 3D tactical sand-table map inside the US Army dramatization film at `06:55–07:08`, plus data infographics: horizontal bar chart at `08:20–08:23` and diagonal vector timeline at `09:12–09:14`). |

### 1.2 Color Grade, Vignette & Texture Signature

Measured across 10 representative Part 2 archival frames (`854x480` RGB):
- **Unified Color Grade**: Warm, desaturated vintage-military sepia/khaki look — **Mean RGB = `(84.3, 69.5, 55.9)`**, **R/B warmth ratio = `1.51`**, **Mean HSV saturation = `0.424`**. This unifies 1971 B&W/color Soviet clips, 1973–1975 US Navy film, 1988–1990 summit tape, and 1991 Desert Storm Betacam/FLIR into one cohesive archival aesthetic.
- **Heavy Radial Vignette**: Center luminance (`107.1`) vs corner luminance (`17.7`) = **83.5% corner attenuation**, creating a dark frame perimeter that ensures high legibility for bottom-left provenance tags, top-right watermark, and lower-third typography without heavy drop boxes.
- **Top-Right Channel Watermark**: Persistent circular `AWM SANDBOX` emblem (`~52x52 px` at `480p`, ~50% opacity) on every narrative shot; disappears only on full-screen branded cards (`07:20` Ch.5, `08:55` Ch.6, `11:13` CTA, `11:39` End Screen).

### 1.3 Complete Shot-by-Shot Breakdown (06:00 – 11:58)

*Legend: `XD` = Short Cross-Dissolve (0.20–0.28s unless noted), `HC` = Hard Cut, `FTB` = Fade through Black, `RV` = Real Archival Video, `KB` = Ken Burns/Slow Zoom, `MG` = Full-Screen Motion Graphic.*

#### Segment A: 06:00.00 – 09:14.12 (50 Shots, 194.12s, ASL = 3.88s)

| # | MP4 Time | Dur | Trans In | Source Type | Visual Subject & Camera Motion | On-Screen Graphic / Overlay | Bottom-Left Provenance / Likely Source |
|---|---|---|---|---|---|---|---|
| 1 | `06:00.00–06:03.40` | 3.40s | Cont. | RV + MG | Marshal Dmitry Yazov saluting (darkened, slowed archival clip) | **Quote Card**: red `“` + serif *"We have weak spots in the antiaircraft system, and we need to examine them."* + gold attribution `— MARSHAL D. YAZOV TO THE SUPREME SOVIET, QUOTED IN TIME, 1 APRIL 1991` (type/fade-in) | Unlabeled (1990–91 Soviet archival newsreel) |
| 2 | `06:03.40–06:08.60` | 5.20s | XD | RV | Red Soviet radar/missile support truck (`D5` stenciled) rolling past camera, slow pan | None | Unlabeled (Soviet military archive) |
| 3 | `06:08.60–06:10.64` | 2.04s | XD | RV | Soviet honor guard lined up in front of Red Square / Kremlin reviewing stand (wide pan) | None | `MOSCOW, 1988` (NARA Reagan-Gorbachev Summit) |
| 4 | `06:10.64–06:15.12` | 4.48s | XD (7f) | RV + MG | Soviet Tu-95 Bear strategic bomber banking in dark cloudy sky, flanked by escort fighters | **Big Stat Callout**: `$100 BILLION` (bold white w/ red glow) + red line + `SOVIET RADAR AND MISSILE SHIELD - TIME, 1 APRIL 1991` | `FILMED 1971` (USAF/NARA Cold War intercept film) |
| 5 | `06:15.12–06:16.40` | 1.28s | XD (6f) | RV | Fast whip-pan / motion-blurred Soviet officials walking across Kremlin hall | None | `MOSCOW, 1988` (NARA) |
| 6 | `06:16.40–06:18.48` | 2.08s | XD (9f) | RV | Kremlin ornate yellow facade & arched window behind tree (slow handheld drift) | None | `MOSCOW, 1988` (NARA) |
| 7 | `06:18.48–06:20.20` | 1.72s | XD | RV | Kremlin red brick tower & star spire framed past white palace corner | None | `MOSCOW, 1988` (NARA) |
| 8 | `06:20.20–06:22.36` | 2.16s | XD | RV | Rough sea waves crashing off Malta harbor, Soviet naval vessel distant | Type-in begins: `"INCLUDING A` | `MALTA, 1989` (NARA Bush-Gorbachev Summit) |
| 9 | `06:22.36–06:26.76` | 4.40s | XD (6f) | RV + MG | Same rough Malta sea/harbor boat footage continuing | **Bold Pull-Quote**: `"INCLUDING A STEALTH FIGHTER"` (red glow) + `YAZOV, QUOTED BY THE CHRISTIAN SCIENCE MONITOR` | `MALTA, 1989` (NARA) |
| 10 | `06:26.76–06:31.12` | 4.36s | XD (6f) | RV | Air-to-air shot of interceptor jet carrying large air-to-air missile under wingtip (steady wing-mounted camera) | None | Unlabeled (Cold War USAF/DoD air-to-air archive) |
| 11 | `06:31.12–06:35.28` | 4.16s | XD (6f) | RV / Slow | F-117A Nighthawk stealth fighter inside green-lit night hangar, taxi light glowing | **Red Pill Lower-Third**: `F-117 LOSSES IN DESERT STORM: ZERO` (solid `#7B1120` bar) | Unlabeled (1991 DoD Desert Storm archive) |
| 12 | `06:35.28–06:42.04` | 6.76s | XD (6f) | RV + MG | Silhouette of coalition attack aircraft (A-10/Su-25/Jaguar profile) & ground crew silhouetted against bright desert dawn sky | **Big Stat Callout**: `38` (bold white w/ red glow) + red line + `COALITION AIRCRAFT LOST TO IRAQI FIRE - GAO` | Unlabeled (1991 Desert Storm DoD archive) |
| 13 | `06:42.04–06:45.72` | 3.68s | XD | RV + MG | Soviet ceremonial honor guard marching past with flags (camera pans with troops) | **Bold Pull-Quote**: `"SHEER PROPAGANDA"` + `MARSHAL V. KULIKOV` | `MOSCOW, 1988` (NARA) |
| 14 | `06:45.72–06:47.60` | 1.88s | XD | RV | Coalition/Iraqi military trucks with inverted-V chevron markings parked in desert staging area | None | Unlabeled (1991 Desert Storm DoD archive) |
| 15 | `06:47.60–06:50.40` | 2.80s | XD | RV | Gen. Norman Schwarzkopf in desert camo speaking/briefing surrounded by officers | None | Unlabeled (1991 Desert Storm DoD/newsreel) |
| 16 | `06:50.40–06:54.40` | 4.00s | XD | RV | Huge orange fireball / burning oil or ammunition explosion silhouetted in foreground | None | Unlabeled (1991 Desert Storm DoD archive) |
| 17 | `06:54.40–06:59.24` | 4.84s | XD (19f/0.76s) | KB / Slow RV | Soviet officers in uniform standing over illuminated 3D terrain relief sand-table map (slow zoom-in `z≈1.015`) | None | `DRAMATIZED - U.S. ARMY TRAINING FILM` (NARA/PeriscopeFilm OPFOR series) |
| 18 | `06:59.24–07:04.24` | 5.00s | XD (5f) | RV / Slow | Onion domes of Kremlin Cathedral (Assumption Cathedral) against dark sky, slow tilt/drift | None | `MOSCOW, 1988` (NARA) |
| 19 | `07:04.24–07:08.84` | 4.60s | HC | RV + MG | Soviet officers standing around sand-table war map (medium shot) | **Bold Verdict Lower-Third**: `SOVIET DOCTRINE: OUT OF DATE` (types in) + `COL. A. TSALKO - 1 MARCH 1991` | `DRAMATIZED - U.S. ARMY TRAINING FILM` |
| 20 | `07:08.84–07:12.72` | 3.88s | XD (5f) | RV | Bolshoi Theatre / neoclassical Moscow facade behind dark trees, slow pan | None | `MOSCOW, 1988` (NARA) |
| 21 | `07:12.72–07:17.00` | 4.28s | XD (5f) | RV + MG | Soviet troops marching with red banners before crowd & dignitaries | **Big Stat Callout**: `150 - 200%` (types in) + `"STRONGER" - MARSHAL O. LOSIK ON LIFE WITHOUT THE WARSAW PACT` | `MOSCOW, 1988` (NARA) |
| 22 | `07:17.00–07:20.04` | 3.04s | XD (5f) | RV | Bolshoi Theatre bronze quadriga (four horses statue) above columns, smooth camera pan | None | `MOSCOW, 1988` (NARA) |
| 23 | `07:20.04–07:24.56` | 4.52s | **FTB** | **MG** (over blurred RV) | **CHAPTER 05 CARD** over blurred archival greeting/officer handshake | `——— CHAPTER 05 ———` / `HONEST TALK` (serif) / `IN THE LOBBY` (red brush-script wipe L→R) / `MARCH 1991` | Branded Chapter Card (synced w/ `-24 dBFS` sub-drop at `07:20.10`) |
| 24 | `07:24.56–07:28.88` | 4.32s | XD (7f) | RV | Fighter jet (F-4 Phantom profile) taking off/climbing steeply across pale sky (panning tracking shot) | None | Unlabeled (USAF/DoD archive) |
| 25 | `07:28.88–07:32.16` | 3.28s | HC | RV | Silhouette of Soviet naval fire-control radar dish rotating rapidly on warship superstructure | None | `MEDITERRANEAN, 1973` (US Navy/NARA) |
| 26 | `07:32.16–07:35.84` | 3.68s | HC | RV + MG | Hull of Soviet cruise liner *МАКСИМ ГОРЬКИЙ* (Maxim Gorky) moored in harbor, slow pan | Typewriter header `KRASNAYA ZVEZDA - 22 MARCH 1991` + red rule + `"PREPARED STATEMENTS FROM THE PODIUM, HONEST TALK IN THE LOBBY"` + `COL. A. LUGIN` | `MALTA, 1989` (NARA) |
| 27 | `07:35.84–07:38.84` | 3.00s | XD (5f) | RV / Slow | Wide shot of Soviet officers standing in formation on tarmac airfield | None | `MOSCOW, 1988` (NARA) |
| 28 | `07:38.84–07:42.64` | 3.80s | XD | RV | Close pan across Soviet officers in dress uniform walking/reviewing; cuts into dignitaries shaking hands under umbrellas (`07:40`) | None | `MOSCOW, 1988` (NARA) |
| 29 | `07:42.64–07:45.28` | 2.64s | XD | RV | Dignitaries/officials conferring in rain under black umbrellas (`07:42`), then cut to Soviet officers talking in dimly lit briefing room (`07:44`) | None | `MOSCOW, 1988` → `DRAMATIZED - U.S. ARMY TRAINING FILM` |
| 30 | `07:45.28–07:48.04` | 2.76s | XD (10f) | RV | Soviet officer in uniform walking/speaking in dark red-lit headquarters room | None | `DRAMATIZED - U.S. ARMY TRAINING FILM` |
| 31 | `07:48.04–07:49.92` | 1.88s | XD | RV | Close-up on senior Soviet general actor looking sternly across room | None | `DRAMATIZED - U.S. ARMY TRAINING FILM` |
| 32 | `07:49.92–07:54.36` | 4.44s | XD (6f) | RV | Air-to-air footage of Tu-95 Bear bomber flying left-to-right across horizon | None | `FILMED 1971` (USAF/NARA) |
| 33 | `07:54.36–07:56.16` | 1.80s | HC | RV + MG | Aerial bombing / gun-camera view of strike smoke plume on ground | **Bold Pull-Quote**: `"WARS ARE NOT WON FROM THE AIR"` (types in) | Unlabeled (DoD combat footage) |
| 34 | `07:56.16–07:59.08` | 2.92s | XD (6f) | RV + MG | Explosion flash in dark aerial/night gun-camera footage, expanding smoke cloud | **Bold Pull-Quote** continues + attribution `G. GERASIMOV - HE CALLED IT HIS MISTAKE` | Unlabeled (1991 DoD archive) |
| 35 | `07:59.08–08:03.20` | 4.12s | XD (5f) | RV | Soviet warship / helicopter carrier (*Moskva* class) steaming left-to-right across Mediterranean | None | `MEDITERRANEAN, 1973` (US Navy/NARA) |
| 36 | `08:03.20–08:08.32` | 5.12s | HC | RV + MG | Fighter jet silhouette (F-15/Su-27 profile) pitching/banking across sunset sky | Header `KRASNAYA ZVEZDA - 14 MARCH 1991` + red rule + `"AIR POWER PREDETERMINED THE OUTCOME"` + `LT. GEN. A. MALYUKOV` | Unlabeled (USAF/DoD archive) |
| 37 | `08:08.32–08:13.40` | 5.08s | XD (5f) | RV + MG | Darkened night/cloud aerial footage behind centered quote card | **Quote Card**: red `“` + serif *"We have seen a war in which aviation took care almost entirely of all the main tasks."* + gold `— LT. GEN. A. MALYUKOV, KRASNAYA ZVEZDA, 14 MARCH 1991, IN RAND R-4164-AF P. 43` | Unlabeled (DoD archive) |
| 38 | `08:13.40–08:19.80` | 6.40s | **FTB** | RV + MG | Soviet cruiser/carrier bow-on shot steaming through swell | **Bold Verdict Lower-Third**: `RIGHT. WRONG. RIGHT AGAIN.` + `AKHROMEYEV, MARCH 1991` | `MEDITERRANEAN, 1973` (US Navy/NARA) |
| 39 | `08:19.80–08:23.92` | 4.12s | XD (6f) | RV + **Data Viz** | Darkened FLIR targeting crosshair reticle footage behind animated chart | **Animated Bar Chart**: `INDEPENDENT AIR OPERATION` / `SOVIET THEORY` gray bar animating `6 → 7 DAYS` vs `DESERT STORM` crimson bar growing to `39 → 40 DAYS` | Unlabeled (1991 Desert Storm FLIR archive) |
| 40 | `08:23.92–08:31.20` | 7.28s | **FTB** | RV/Still + MG | Heavily darkened archival portrait/group of Soviet officers | **Quote Card**: serif *"The American command conducted independent air operations not for seven days but for forty days."* + gold `— MARSHAL S. AKHROMEYEV, NOVOYE VREMYA NO. 10, MARCH 1991, IN RAND R-4164-AF P. 43` (fades out into smoke/dust transition at `08:30`) | Unlabeled (Soviet archive) |
| 41 | `08:31.20–08:33.52` | 2.32s | XD | RV | Armored vehicle / tank advancing through dusty pink-lit desert smoke | None | Unlabeled (1991 Desert Storm DoD) |
| 42 | `08:33.52–08:38.56` | 5.04s | XD (6f) | RV + MG | Soldiers riding in open desert tactical truck / gun truck driving across sand | **Bold Pull-Quote**: `THE ARMY ON THE GROUND DECIDES` + `GEN. BOGDANOV - KRASNAYA ZVEZDA, 17 MAY 1991` | Unlabeled (1991 Desert Storm DoD) |
| 43 | `08:38.56–08:42.80` | 4.24s | XD (6f) | RV + **Stamp** | St. Basil's Cathedral / Kremlin spire framed through stone arch | **Diagonal Rubber Stamp Slam** (`-12°` red bordered box): `"NOTHING EXCEPTIONAL"` | `MOSCOW, 1988` (NARA) |
| 44 | `08:42.80–08:45.68` | 2.88s | XD (5f) | RV | Large US flag flying on warship superstructure over sailors on deck | None | Unlabeled (US Navy/NARA) |
| 45 | `08:45.68–08:50.52` | 4.84s | XD | RV | White Soviet passenger liner (*Maxim Gorky*) hull/superstructure pan | None | `MALTA, 1989` (NARA) |
| 46 | `08:50.52–08:54.72` | 4.20s | XD (5f) | RV + **Mid-CTA** | Close-up of coalition soldier in desert-camo helmet looking through binoculars | **Organic Mid-Video Like CTA**: `ONE NEW NAME TODAY?` + `THAT IS WHAT THE LIKE BUTTON IS FOR` | Unlabeled (1991 Desert Storm DoD) |
| 47 | `08:54.72–09:00.28` | 5.56s | **FTB** | **MG** (over blurred RV) | **CHAPTER 06 CARD** over blurred tank barrel/turret silhouette | `——— CHAPTER 06 ———` / `FORTY THOUSAND` (serif) / `TANKS` (red brush-script wipe) / `JUNE – SEPTEMBER 1991` | Branded Chapter Card (synced w/ `-24.8 dBFS` sub-drop at `08:54.75`) |
| 48 | `09:00.28–09:06.76` | 6.48s | XD (6f) | RV | US military honor guard lined up on White House South Lawn during state visit ceremony | None | `WASHINGTON, 1990` (NARA Bush-Gorbachev Summit) |
| 49 | `09:06.76–09:11.40` | 4.64s | XD (7f) | RV | Black Soviet ZIL-41047 presidential limousine parked curbside with Secret Service / KGB agents walking past | None | `WASHINGTON, 1990` (NARA) |
| 50 | `09:11.40–09:14.12` | 2.72s* | XD (6f) | RV/Still + **Timeline** | Darkened ZIL limousine behind animated red vector timeline (`*`truncated by 72.44s file corruption at `09:14.12`) | **Diagonal Timeline**: `1991` (gold) / `AIR WAR BEGINS 17 JAN` (dot) —red diagonal line drawing→ `28 FEB CEASEFIRE` | `WASHINGTON, 1990` (NARA) |

> **GAP**: `09:14.12 – 10:26.56` (`72.44s` corrupted in `ref_video.mp4` — frozen on `17 JAN → 28 FEB` frame; decodes corrupted macroblocks at `10:26`).

#### Segment B: 10:26.56 – 11:58.40 (18 Shots, 91.84s; 17 Narrative Shots = 72.60s, ASL = 4.27s + 19.24s End Screen)

| # | MP4 Time | Dur | Trans In | Source Type | Visual Subject & Camera Motion | On-Screen Graphic / Overlay | Bottom-Left Provenance / Likely Source |
|---|---|---|---|---|---|---|---|
| 51 | `10:26.56–10:29.12` | 2.56s | Recovery | RV | Night/IR reconnaissance or bomber bay/explosion flash footage (first clean frames post-gap) | None | Unlabeled (DoD archive) |
| 52 | `10:29.12–10:33.64` | 4.52s | XD | RV + MG | US Navy carrier jet (`203` nose number, A-6/F-14/F-4) on flight deck with deck crew walking past | **Big Stat Callout**: `92%` (bold white w/ red glow) + red line + `OF THE BOMBS DROPPED WERE UNGUIDED - GAO` | `U.S. NAVY, 1975` (US Navy/NARA) |
| 53 | `10:33.64–10:38.40` | 4.76s | XD (6f) | RV + MG | Classic monochrome Desert Storm laser-guided bomb / F-117 FLIR targeting crosshair footage | **Red Pill Lower-Third**: `F-117 HITS CLAIMED: ABOUT 1 IN 3 NOT CONFIRMED - GAO` | Unlabeled (1991 DoD FLIR gun camera) |
| 54 | `10:38.40–10:42.80` | 4.40s | HC | RV / Slow | Glowing orange desert sunset / burning oil fire horizon at dusk | None | Unlabeled (1991 Desert Storm DoD) |
| 55 | `10:42.80–10:47.56` | 4.76s | XD | RV + MG | Desert convoy of armored vehicles & military trucks moving through dust | **Big Stat Callout**: `17%` + `OF HITS ON 163 TANKS EXAMINED CAME FROM THE AIR - GAO` | Unlabeled (1991 Desert Storm DoD) |
| 56 | `10:47.56–10:53.52` | 5.96s | XD | RV + MG | Coalition light trucks/jeeps & soldiers advancing across open desert plain | **Bold Verdict Lower-Third**: `THE GROUND TROOPS KILLED THE ARMOR` (types in) | Unlabeled (1991 Desert Storm DoD) |
| 57 | `10:53.52–10:56.80` | 3.28s | XD (5f) | RV | KC-135 aerial refueling tanker with fighter jet in close formation (air-to-air) | None | Unlabeled (USAF/DoD archive) |
| 58 | `10:56.80–11:02.60` | 5.80s | XD (11f/0.44s) | RV + MG | Distant line of burning oil wells / desert fires under heavy crimson haze | **Bold Pull-Quote**: `COULD NOT SEE. COULD NOT TALK.` + `AN ARMY LEFT BLIND BEFORE THE TANKS CAME` | Unlabeled (1991 Desert Storm DoD) |
| 59 | `11:02.60–11:07.28` | 4.68s | HC | RV + MG | Grand arched Kremlin / Moscow palace hall & facade with dignitaries outside | **Bold Question Lower-Third**: `WHICH LESSON WOULD YOU TAKE HOME?` (types in) | `MOSCOW, 1988` (NARA) |
| 60 | `11:07.28–11:10.76` | 3.48s | XD (11f/0.44s) | RV + MG | Main battle tank rolling across industrial backdrop with grain silos | **Split Verdict Lower-Third**: `AIRMEN: THE FUTURE` (bold white w/ red glow) + `TANK GENERALS: THE RECEIPTS` | Unlabeled (DoD/Archive) |
| 61 | `11:10.76–11:13.32` | 2.56s | XD | RV | Coalition troops securing Iraqi POWs / trench position in sand berm | None | Unlabeled (1991 Desert Storm DoD) |
| 62 | `11:13.32–11:19.80` | 6.48s | XD (5f) | **MG** | **FULL-SCREEN ANIMATED CTA CARD** (diagonal crimson stripes + drifting stars on dark olive-brown spotlight) | Circular `AWM SANDBOX` badge + `JOIN THE AWM SANDBOX` + animated cursor clicks `SUBSCRIBE`→`SUBSCRIBED` (`11:16`) → clicks bell (`11:17–11:18`) + `LIKE` + red pill `NEW STORIES EVERY WEEK` | Branded Channel Motion Graphic |
| 63 | `11:19.80–11:26.16` | 6.36s | **FTB** | RV + MG | US soldiers in chocolate-chip desert camo climbing onto/walking behind armored vehicle | **Next-Episode Teaser**: `NEXT FILE: THE IRAQI SIDE` + `WHAT IRAQI OFFICERS TOLD THE AMERICANS` | Unlabeled (1991 Desert Storm DoD) |
| 64 | `11:26.16–11:28.16` | 2.00s | XD (7f) | RV | Dramatic backlit silhouette of helicopter pilot / tanker crewman in helmet against bright sun | None | Unlabeled (1991 Desert Storm DoD) |
| 65 | `11:28.16–11:33.68` | 5.52s | XD (18f/0.72s) | RV/Still + **UI Mock** | Darkened silhouette of desert tank profile behind interactive YouTube comment mockup | **Comment Debate Prompt**: `WON FROM THE AIR - OR ONLY MADE EASY?` + dark rounded YT comment box (`AWM SANDBOX` avatar) live-typing `"Air made it easy. The tanks finished it|"` + red pill `TELL ME IN THE COMMENTS` | Unlabeled (DoD) + Branded UI Motion Graphic |
| 66 | `11:33.68–11:35.96` | 2.28s | **FTB** | RV | USMC CH-46 Sea Knight twin-rotor helicopter hovering low over water | None | Unlabeled (USMC/DoD Desert Storm) |
| 67 | `11:35.96–11:39.16` | 3.20s | HC | RV | Long column of coalition military supply trucks & HMMWVs rolling down desert highway | Dissolves directly into End Screen (`11:38.5–11:39.2`) | Unlabeled (1991 Desert Storm DoD) |
| 68 | `11:39.16–11:58.40` | 19.24s | XD (18f) | **MG** | **YOUTUBE END SCREEN** (19.2s silent-narration music swell) | Diagonal crimson stripes + drifting stars; shimmering headline `WON FROM THE AIR - OR ON THE GROUND?`; red ribbon `COMMENT · LIKE · SUBSCRIBE`; **two 16:9 crimson-bordered video card frames** (`WATCH NEXT` / `MORE FROM AWM SANDBOX`); bottom-center `AWM SANDBOX` circular badge | Branded Channel End Screen |

### 1.4 End-Screen & CTA Visual Treatment Blueprint

This creator executes a **3-stage retention & engagement architecture** in the final 45 seconds (plus a subtle mid-roll value-exchange CTA at `08:50`):
1. **Mid-Roll Value-Exchange Like Prompt (`08:50–08:54`)**: No intrusive pop-up — simply types `ONE NEW NAME TODAY? / THAT IS WHAT THE LIKE BUTTON IS FOR` over archival B-roll while the narrator names specific historical figures (*"Slipchenko, or Filatov, or the colonel in the lobby"*).
2. **Animated Subscribe Card (`11:13–11:19`, 6.5s)**: Cuts cleanly from narration into branded dark-olive/crimson diagonal-stripe canvas; an animated white mouse arrow clicks `SUBSCRIBE` (turns gray `SUBSCRIBED` at `11:16`) and then clicks the notification bell (`11:18`) while narrator says *"like the video and join the first thousand"*.
3. **Next-Episode Hook (`11:20–11:25`, 6.4s)**: Immediately pivots to `"NEXT FILE: THE IRAQI SIDE / WHAT IRAQI OFFICERS TOLD THE AMERICANS"` to seed binge-watching before viewers click away.
4. **Interactive Debate Comment Box (`11:28–11:33`, 5.5s)**: Simulates a real YouTube comment input field typing out a strong stance (`"Air made it easy. The tanks finished it"`), triggering viewer debate right before the final 5.5s visual coda.
5. **19.2-Second End Screen (`11:39–11:58`)**: Narration finishes at `11:38.5` (`WAV 10:26.46`); background music swells by **+6 dB** for a full 19.2 seconds over two symmetrically positioned 16:9 crimson-framed YouTube card slots (`WATCH NEXT` left, `MORE FROM AWM SANDBOX` right) with a subtle horizontal light-sheen sweeping across the top debate headline.

---

## PART 2: AUDIO, MUSIC, SFX & VOICE CLONE FORENSICS

### 2.1 Loudness, Stereo Architecture & Music-to-Voice Ducking

Analyzed on `audio_stereo.wav` (44.1 kHz, 2-ch, 646.42s) and `audio_stats.txt`:

| Parameter | Measured Value | Forensic Interpretation |
|---|---|---|
| **Integrated Loudness** | **-14.1 LUFS** (`LRA = 2.4 LU`, True Peak `-1.4 dBFS`) | Textbook YouTube target (`-14 LUFS`), tightly compressed dynamic range (`2.4 LU`) |
| **Global RMS** | L: `-17.64 dBFS`, R: `-17.64 dBFS`, Mid: `-17.64 dBFS`, Side: `-48.02 dBFS` | Balanced stereo; **-30.38 dB global Side/Mid ratio** |
| **Narrator Stereo Width** | **L/R Correlation = `0.9991`** during speech (`Mid = -16.64 dBFS`, `Side = -50.49 dBFS`) | **100% dead-center mono voice** (`-33.85 dB` Side relative to Mid!) |
| **Pause Floor (Music Only)** | `Mid = -39.19 dBFS`, `Side = -46.01 dBFS`, **L/R Correlation = `0.5785`** | Stereo ambient music bed (`Mid` sits ~6.8 dB above `Side`) |
| **Music-to-Voice Ratio** | **-22.5 dB** (during pauses) → **~-27.0 dB under active speech** | Extremely clean vocal-first mix; **-4.48 dB active sidechain ducking** measured directly via `Side` drop (`-46.01 dBFS` in pauses → `-50.49 dBFS` during speech) |
| **End-Screen Music Swell** | `Mid = -33.5 dBFS`, `Side = -38.0 dBFS`, `L/R corr = 0.30–0.38` (`WAV 10:27–10:46`) | Music swells **+5.7 dB (Mid) / +8.0 dB (Side)** for the final 19.2s end screen |

### 2.2 Background Music Forensics (Continuous vs Sectional, Genre, Mood & Instrumentation)

- **Continuity**: **CONTINUOUS bed from `00:00` to `11:58`** — every single 15-second bucket across the entire timeline shows an uninterrupted music floor (`Pause Mid = -36.7 to -47.8 dBFS`, `Side = -43.9 to -53.0 dBFS`), with zero dry/silent sections.
- **Sectional Shifts**: Subtle cue/intensity transitions align with Chapter Cards (brief quiet dips around `05:00–05:30` and `07:00–07:45` where pause floor drops to `-45 to -48 dBFS`, slight swells around `01:00–01:15`, `06:00–06:45`, `08:00–08:45`, and a full +6 dB stereo swell during the `11:39–11:58` end screen).
- **Genre, Mood & Instrumentation** (measured on `8.2s` of pure pause-window audio + `20s` end-screen outro):
  - **Style**: **Dark cinematic ambient synth drone / low sustained strings (cello/contrabass pad)** — tense, brooding, documentary-thriller undertone designed specifically to stay completely out of the narrator's vocal presence band (`2–4 kHz`).
  - **Spectral Proof**: **99.5% of total music power lies BELOW 1,000 Hz**!
    - `20–60 Hz`: **12.0%** (sub-bass foundation)
    - `60–120 Hz`: **25.1%** (low drone fundamental)
    - `120–250 Hz`: **29.0%** (warm synth/cello body)
    - `250–500 Hz`: **25.6%** (low-mid pad harmonics)
    - `500–1000 Hz`: **7.8%**
    - `1–2 kHz`: **0.3%** | `>2 kHz`: **0.0%** (heavily low-pass filtered above ~800 Hz!)
  - **Harmonic/Percussive Ratio**: **`+16.1 dB`** (overwhelmingly harmonic/sustained; virtually no sharp percussion or drums — spectral centroid = **452 Hz**, spectral flatness = `0.0000`).
  - **Tonal Center / Key**: Drone centers strongly on **G / D / C** (G minor / D Dorian dark tension: `G=0.702, D=0.659, C=0.494`) during narrative sections, resolving toward **C / G / F** (`C=0.459, G=0.427, F=0.399`, subtle ~117.5 BPM pulse) in the outro swell.

### 2.3 SFX Event Forensics & Timestamp Map

Because the narrator is dead-center mono (`L/R corr = 0.9991`) and music has 0% power above `2 kHz`, **all true SFX separate cleanly** into two forensic channels:
1. **Sustained Cinematic Sub-Drops / Booms (`20–70 Hz`, duration `≥0.25s`, `>-28 dBFS`)** — **9 total events**, acting primarily as **Chapter Card & Act-Break stingers**:

| WAV Time | Est. MP4 Time | Duration | Peak (20–70 Hz) | Side (dBFS) | Context / Sync |
|---|---|---|---|---|---|
| `00:38.05` | `00:38.05` | 0.30s | `-24.0 dBFS` | `-51.0` | Hook climax accent |
| `01:06.20` | `01:06.20` | 0.25s | `-24.2 dBFS` | `-44.6` | Pre-Chapter 1 transition |
| **`01:11.95`** | **`01:11.95`** | **1.00s** | **`-18.7 dBFS`** | **`-39.2`** | **Chapter 1 Title Card impact (loudest boom in video)** |
| `01:37.65` | `01:37.65` | 0.40s | `-23.8 dBFS` | `-48.6` | Act 1 dramatic reveal |
| **`03:16.80`** | **`03:16.80`** | **0.40s** | **`-21.9 dBFS`** | **`-48.1`** | **Chapter 2/3 Title Card impact** (exact cut `03:16.72`) |
| **`04:46.10`** | **`04:46.10`** | **0.40s** | **`-24.3 dBFS`** | **`-46.4`** | **Chapter 3/4 Title Card impact** |
| **`05:43.60`** | **`05:43.60`** | **0.45s** | **`-23.9 dBFS`** | **`-45.8`** | **Chapter 4 Title Card impact** |
| **`07:20.10`** | **`07:20.10`** | **0.45s** | **`-24.0 dBFS`** | **`-44.3`** | **CHAPTER 05: HONEST TALK IN THE LOBBY** (exact frame `07:20.04`!) |
| **`08:54.75`** | **`08:54.75`** | **0.45s** | **`-24.8 dBFS`** | **`-45.8`** | **CHAPTER 06: FORTY THOUSAND TANKS** (exact frame `08:54.72`!) |

*(Plus 87 brief `<0.25s` low-end impulses—a mix of subtle text-slam thumps and natural mic proximity plosives.)*

2. **Stereo High-Frequency Whooshes, Risers & Graphic/Archival Accents (`Side 2.5–12 kHz`, `>-45 dBFS`)** — **29 discrete stereo events** (all restrained at `-28.6 to -44.3 dBFS`, subtle documentary taste—no loud YouTube-gamer swooshes):
   - **Intro / Hook**: `00:00.30` (`-37.3`), `00:20.30` (`-34.8`), `00:26.75` (`-28.6`, loudest stereo SFX—archival/riser accent), `01:11.90` (`-43.9`, paired w/ Ch.1 boom)
   - **Mid-video transitions/overlays**: `01:50.35`, `01:55.20` (`-33.2`), `02:19.40`, `02:38.70`, `03:23.50`, `03:27.00`, `03:33.40`, `03:54.00`, `04:22.65` (`-29.9`, major stereo hit)
   - **Part 2 (06:00–11:58)**:
     - `05:58.05` (`-31.8` — Yazov Quote Card entrance)
     - `06:06.50` (`-35.6`), `06:12.40` (`-33.2` — `$100 BILLION` stat reveal!), `06:19.15` (`-30.4` — transition into Malta/Stealth claim)
     - `07:33.25` (`-31.3` — *Maxim Gorky* / `KRASNAYA ZVEZDA` typewriter headline!), `07:39.45` (`-32.4`), `07:52.05` (`-42.4`)
     - `WAV 09:16.15` (`MP4 ~10:28.18`, `-43.8`), `WAV 09:30.10` (`MP4 ~10:42.13`, `-36.4` — `17%` GAO stat reveal!), `WAV 09:33.65` (`MP4 ~10:45.68`), `WAV 09:54.70` (`MP4 ~11:06.73`, `-36.8` — `WHICH LESSON` → `AIRMEN: THE FUTURE` transition)
   - **Outro UI SFX (`11:13–11:39`)**: Notably **minimal/silent UI foley** — subtle low-level ticks (`SideHi` jumps from `-92 dBFS` to `-59 to -66 dBFS` at `MP4 11:15`, `11:18` bell click, `11:29–11:32` comment typing) plus a soft sub-thump at `MP4 11:33.73` (`-19.3 dBFS` exit from comment box). No noisy archival radio chatter or loud jet flybys compete with narration.

### 2.4 Narrator Voice Profile & Human vs AI TTS Verdict

| Characteristic | Measured Value | Notes |
|---|---|---|
| **Vocal Register / Pitch (F0)** | **Mean `128.9 Hz`**, **Median `122.7 Hz`**, Mode `105–135 Hz` (`pYIN`, N=4,030 voiced frames; `YIN` cross-check: median `128.3 Hz`) | Authoritative **male baritone** |
| **Pitch Expressiveness** | **Std `37.4 Hz`** (`CV = 29.1%`), **P5–P95: `74.2 – 210.0 Hz`** (`P10–P90: 86.3 – 183.8 Hz`) | Wide, engaging documentary prosody (calm narrative baseline ~115–130 Hz, drops to ~80–90 Hz on dry punchlines/verdicts, rises to ~175–200 Hz on rhetorical questions) |
| **Micro-Pitch Jitter** | **1.22%** (median `|dF0|/F0` on contiguous voiced frames) | Natural vocal-fold micro-variation |
| **Speaking Cadence** | **165.0 WPM overall** (`1,723 words / 10.44 min` via Whisper transcript); **~4.19 syllables/sec** during active speech; **86.3% speech duty cycle** | Brisk, tight documentary pacing — median phrase `1.90s`, mean `2.20s`, crisp `0.3–0.6s` dramatic beat pauses (almost zero long dead air!) |
| **Channel / Spatiality** | **Dead-center Mono** (`L/R corr = 0.9991`), dry studio acoustics (no noticeable room reverb) | Ideal for voice cloning |
| **EQ Profile** (44.1 kHz Mid, rel. to `200–1000 Hz` avg) | Sub (`<60 Hz`): `-4.8 dB` · Low (`60–100 Hz`): `+4.0 dB` · **Warmth/F0 (`100–200 Hz`): `+6.7 dB`** · Body (`200–400 Hz`): `+3.4 dB` · Mid (`400–1k Hz`): `-2.3 dB` · Upper-Mid (`1–2 kHz`): `-8.8 dB` · Presence (`2–4 kHz`): `-13.2 dB` · Sibilance (`4–8 kHz`): `-17.9 dB` · Brilliance (`8–12 kHz`): `-23.8 dB` · Air (`12–16 kHz`): `-29.8 dB` · Ultra-High (`16–20 kHz`): `-73.3 dB` | Classic **warm broadcast-baritone EQ curve**: strong chest warmth (`100–250 Hz`), smooth controlled upper-mids (zero harshness/nasality), natural airy sibilants extending cleanly to `15 kHz` before the YouTube AAC-LC `15.6 kHz` brickwall |

#### Human vs. AI TTS Forensic Verdict
**Verdict: High probability of a REAL HUMAN narrator (or, less likely, a frontier studio-cloned neural voice like ElevenLabs v3 trained on a close-mic human voiceover) — leaning ~80% Human Broadcast Voiceover.**
- **Evidence supporting Human**:
  1. **No neural-vocoder frequency ceiling**: Both Mid (speech) and Side (music) share the exact same `15.6 kHz` brickwall (`15.0 kHz = -84.0 dB/Hz` → `16.0 kHz = -122.7 dB/Hz`), proving the cutoff is YouTube's 128 kbps AAC-LC encoder, NOT a 22.05/24 kHz TTS vocoder (`11–12 kHz` Nyquist). Speech contains natural, non-aliased energy all the way to `15 kHz`.
  2. **Organic pre-phrase breath intakes**: Across 64 phrase onsets following `≥0.45s` pauses, `1.8–6.5 kHz` breath intake noise rises by a median of **`+5.8 dB`** (`>+6 dB` in **48.4%** of onsets, `>+10 dB` in **42.2%**).
  3. **Close-mic proximity plosives**: 87 brief `<0.25s` sub-70 Hz puffs aligned with vocal stops (`p`/`b`/`t`)—classic Shure SM7B / broadcast condenser proximity effect without a steep 80 Hz HPF.
  4. **Wide natural prosody**: `29.1%` F0 coefficient of variation (`74–210 Hz`), `1.22%` natural jitter, and conversational comedic timing (*"Fine."*, *"And this is the bit that makes me wince."*, *"Pause on that hundred hours"*).
- **Evidence warranting slight caution (modern TTS caveat)**: Very consistent phrase-level RMS (`median -16.39 dBFS`, `std = 1.35 dB`, `IQR = 1.23 dB`) and tight `2.4 LU` LRA—though this is also standard for a heavily compressed YouTube voiceover chain (compressor + limiter + `-14 LUFS` normalize). Regardless, the dry mono vocal quality is **outstanding for Qwen3-TTS cloning**.

---

### 2.5 Voice Clone Reference Candidates & Vocal-Isolation Evaluation (for Qwen3-TTS)

All 109 non-SFX, pause-bounded 5.4–7.9s windows across `audio_24k.wav` / `audio_stereo.wav` were scored for lowest music floor, highest Mid-to-Side separation, zero SFX, representative F0, and clean sentence boundaries snapped to `transcript.json`.

Saved in `/home/antigravity/doc-studio/reference/forensics/voice_candidates/` (24 kHz, 16-bit PCM mono, 15 ms edge fades):

| Candidate | File(s) | Exact Timestamp (WAV = MP4) | Dur | M/S Ratio | L/R Corr | F0 Med | Raw SNR (p75/p10) | HPF80 SNR | MS-Iso SNR | Sub (20–80 Hz) Raw→HPF80 | Timbre Corr (HPF / Iso) | Exact Verbatim `ref_text` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **#1 (Best Overall)** | `cand_1.wav`<br>`cand_1_hpf80.wav`<br>`cand_1_ms_isolated.wav` | `05:12.10 – 05:18.25`<br>(`312.10–318.25s`) | **6.15s** | **+38.4 dB** | **0.9997** | **114.5 Hz** | 19.5 dB | 19.4 dB | **19.9 dB** | `-35.2 → -47.6 dBFS` | `1.0000` / `0.9999` | *"It lasted a hundred hours. American planners put Iraq's tank losses at roughly 3,800."* |
| **#2 (Pure Narrative)** | `cand_2.wav`<br>`cand_2_hpf80.wav`<br>`cand_2_ms_isolated.wav` | `07:23.35 – 07:28.65`<br>(`443.35–448.65s`) | **5.30s** | **+35.1 dB** | **0.9994** | **125.6 Hz** | 13.4 dB | 13.9 dB | **14.0 dB** | `-39.4 → -46.8 dBFS` | `1.0000` / `0.9997` | *"In mid-March, the Air Defence Forces held a workshop on what had gone wrong over Baghdad."* |
| **#3 (Highest SNR)** | `cand_3.wav`<br>`cand_3_hpf80.wav`<br>`cand_3_ms_isolated.wav` | `05:33.60 – 05:40.00`<br>(`333.60–340.00s`) | **6.40s** | **+34.1 dB** | **0.9992** | **134.2 Hz** | **23.5 dB** | **24.7 dB** | **26.3 dB** | `-36.3 → -48.6 dBFS` | `1.0000` / `0.9998` | *"And if one of your relatives went, in a tank, on a carrier, in a supply truck, put their unit in the comments."* |

#### Does Vocal-Isolation Filtering Improve Qwen3-TTS Cloning Here?
**YES — selectively, with a clear engineering trade-off:**
1. **Why the raw candidates are already exceptionally clean**: At `+34 to +38.4 dB` Mid/Side ratio (`L/R corr = 0.9992–0.9997`) and `-45 to -46 dBFS` pause floor, background music is already **-27 to -30 dB below the narrator's voice**, with **0% music energy above 1 kHz**.
2. **Gentle 80 Hz High-Pass (`*_hpf80.wav`) — RECOMMENDED DEFAULT**: Cuts sub-80 Hz drone & plosive rumble by **-12.4 dB** (`-35.2 → -47.6 dBFS`) while preserving **`1.0000`** voice-band (`200–4000 Hz`) waveform correlation and **zero STFT phase/musical-noise artifacts**. Because Qwen3-TTS can clone low-frequency drone hum into silent gaps if left unfiltered, **`cand_1_hpf80.wav`** (authoritative factual delivery, `114.5 Hz` median F0) or **`cand_3_hpf80.wav`** (highest dynamic SNR `24.7 dB`, expressive phrasing) is the safest zero-artifact reference.
3. **Mid-Side Center-Channel Wiener Isolation (`*_ms_isolated.wav`) — CLEANEST SILENCE FLOOR**: Exploiting the fact that narration is mono (`M`) while the drone pad has stereo width (`S`), STFT Wiener subtraction boosts dynamic SNR further (**up to +2.8 dB on `cand_3_ms_isolated.wav` → `26.3 dB` SNR**) while maintaining **`0.9997–0.9999`** voice-band correlation. Use **`cand_1_ms_isolated.wav`** or **`cand_3_ms_isolated.wav`** if Qwen3-TTS reproduces any faint low-mid drone bleed during pauses when using `*_hpf80.wav`.

---

## APPENDIX: GENERATED FORENSIC ARTIFACTS

- Full-res overlay & outro frames (`7` frames): `/home/antigravity/doc-studio/reference/forensics/part2_fullres/` (`0602_quote.jpg`, `0722_chapter3.jpg`, `0822_barchart.jpg`, `0912_timeline.jpg`, `1116_cta_card.jpg`, `1131_comment_box.jpg`, `1146_endscreen.jpg`)
- Full-res provenance & graphic frames (`6` frames): `/home/antigravity/doc-studio/reference/forensics/part2_provenance/` (`0612_tu95.jpg`, `0634_f117.jpg`, `0656_armyfilm.jpg`, `0732_gorky.jpg`, `0840_stamp.jpg`, `1032_92pct.jpg`)
- Corrupted gap verification sheet: `/home/antigravity/doc-studio/reference/forensics/part2_gap/sheet_550_632.jpg`
- Machine-readable visual & audio forensics JSON: `/home/antigravity/doc-studio/reference/forensics/part2_analysis/shots_25fps.json`, `/home/antigravity/doc-studio/reference/forensics/audio_analysis/audio_forensics.json`, `/home/antigravity/doc-studio/reference/forensics/audio_analysis/final_voice_candidates.json`
- Qwen3-TTS voice clone reference clips (`9` WAVs, 24 kHz mono): `/home/antigravity/doc-studio/reference/forensics/voice_candidates/` (`cand_1..3.wav`, `cand_1..3_hpf80.wav`, `cand_1..3_ms_isolated.wav`)
