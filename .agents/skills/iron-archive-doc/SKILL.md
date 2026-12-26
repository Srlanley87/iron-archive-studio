---
name: iron-archive-doc
description: End-to-end YouTube production pipeline for Post-Vietnam Declassified Military Counter-Perspective Documentaries ("The Other Side's File" — 1975-2003 U.S. conflicts told from adversary declassified memos, RAND/IDA/DoD/GAO reports). Covers primary-source research, 6-chapter + 4-CTA scriptwriting, natural paragraph-flow Qwen3-TTS voice cloning, 100% public-domain Internet Archive & Wikimedia archival footage sourcing, 1080p warm sepia documentary compositing, -14 LUFS broadcast mastering, and automated QA.
---
# Iron Archive Documentary Production Skill (`Srlanley87/iron-archive-studio`)

Use this skill to produce complete 1080p YouTube military history documentaries in the **Post-Vietnam Declassified Military Counter-Perspective** niche (1975–2003 U.S. conflicts: Grenada 1983, Libya 1986, Operation Praying Mantis 1988, Panama 1989, Desert Storm 1991, Somalia 1993, Bosnia 1995, Kosovo 1999, Iraq 2003).

## Repository Layout
- `SKILL.md` (and `.agents/skills/iron-archive-doc/SKILL.md`, `.claude/skills/iron-archive-doc/SKILL.md`): Agent skill instructions
- `engine/overlays.py`: 1920x1080 RGBA frame-cached documentary motion-graphics suite (15 archetypes)
- `engine/composer.py`: Audio-anchored 1080p 30fps compositor, sepia-military grader, hierarchical `xfade`, seamless vocal mastering, sidechain BGM, 2-pass `-14 LUFS` loudnorm & QA
- `engine/badge.py`: Parameterized military-patch channel emblem generator
- `scripts/qwen_clone.py` & `scripts/qwen_clone_parallel.py`: Local CPU/GPU Qwen3-TTS voice cloning (`Qwen/Qwen3-TTS-12Hz-0.6B-Base`)
- `assets/fonts/`: Open-source bundled fonts (`Montserrat`, `Playfair Display`, `Permanent Marker`, `IBM Plex Mono`)
- `assets/audio/`: Copyright-free `-22 LUFS` dark ambient G/D/C underscore (`bgm_bed_75s.wav`) + 5 synced SFX
- `docs/`: Full forensic style bible (`VISUAL_STYLE_BIBLE_PART1.md`, `VISUAL_AND_AUDIO_SPECS.md`, `SCRIPT_AND_CTA_BLUEPRINT.md`) and `10_EPISODE_ROADMAP.md`
- `episodes/`: Complete episode scripts, spoken paragraph JSONs, and build pipelines

## 1. Research Formula ("1 Spine + 4 Corroborators")
- Never retell generic Wikipedia battle summaries. Frame every episode around **what the adversary's commanders actually wrote, taped, or admitted in declassified archives**.
- Anchor ~70% of facts in **1 primary declassified spine report** (RAND, IDA *Iraqi Perspectives Project*, U.S. Army CMH, GWAPS, USMC History Division) + corroborate with DoD Final Reports, GAO audits (used for the contrarian Act-3 twist), and contemporary press (*Time*, *Christian Science Monitor*, adversary papers).
- **Persona:** "Dry Archivist Across the Desk" — restrained, factual, zero AI clichés (never use *delve, tapestry, shattered, seismic, unspeakable, chilling*). Cite formal reports in gold on-screen micro-chyrons so narration stays crisp.

## 2. Script Structure & 3-Speed Pacing (11–12 Min Target: `1,850–1,920 words`)
- **Pacing:** Body `159–168 WPM`; Hook `172–178 WPM`; All 4 CTAs accelerate (`185–200 WPM`, zero dead air).
- **Cadence:** `~12 words/sentence` avg using **Long Setup → 1-to-5 Word Guillotine** (*"How many Iraqi troops surrendered in four days? Eighty-six thousand."*).
- **Mandatory 6-Chapter + 4-CTA Blueprint:**
  1. **Cold Open Hook (`0:00–1:10`)**: Present-tense *in media res* paradox room → quote bomb → 2-word stat guillotine → plant 2 long-range open loops.
  2. **Logo Bumper (`3.6–4.2s`)** → **CTA #1 Early Meta-Wry Subscribe (`1:14–1:35`)** (`road_to_1k` progress bar + `sub_cta_card`).
  3. **Chapter 01 (`1:35–3:15`)**: On-paper baseline, adversary hubris, introduce a "Flip-Flopper" officer with a timed cliffhanger.
  4. **Chapter 02 (`3:15–4:55`)**: First contact, institutional denial montage, empathetic doctrinal explanation.
  5. **Chapter 03 (`4:55–6:25`)**: Hubristic foil + battlefield guillotine → **CTA #2 Mid-Roll Veteran/Memory Comment Prompt** (`comment_cta_card` w/ live-typing sample comment).
  6. **Chapter 04 (`6:25–8:10`)**: Public cracks, caught in a verifiable lie, pay off Open Loop #1.
  7. **Chapter 05 (`8:10–9:50`)**: The Archivist's Favorite Document + internal schism → **CTA #3 Soft 11s Value-Earned Like Ask** (`like_cta_banner`).
  8. **Chapter 06 (`9:50–11:20`)**: Pay off Open Loop #2 (**Contrarian Act-3 Receipts Twist** from GAO/post-war audit) → 2-line parallel epigram (*"A brought X. B brought Y."*).
  9. **Outro & CTA #4 (`11:20–11:42`)**: *"That is the file."* → merit Subscribe (`sub_cta_card`) → concrete `NEXT FILE` chapter teaser → binary debate prompt inviting disagreement (`comment_cta_card`) → `16s` two-slot `end_screen`.

## 3. Natural Paragraph-Flow Qwen3-TTS Voice Cloning
- **CRITICAL:** Never chunk narration into 1-sentence 5s clips! Write `narration_paragraphs.json` as **26–32 cohesive spoken paragraphs (`50–80 words` each, ~20–26s continuous flow)** with all years and numbers expanded to natural spoken English (`"nineteen ninety-one"`, `"eighty-six thousand"`).
- Clone from a clean **8–10s multi-sentence baritone reference WAV** (24 kHz mono, 85 Hz HPF, zero clipping, exact verbatim `ref_text`) via `scripts/qwen_clone_parallel.py`.
- Verify every generated `.wav` with `faster-whisper` before rendering.
- `engine/composer.py` handles seamless 24ms cosine edge fades, gentle global leveling (no per-chunk RMS jumping, no body `atempo` distortion), warm baritone broadcast EQ (`+2.4 dB @ 138 Hz`, TTS de-harsh `-2.2 dB @ 4.2 kHz`), 4s equal-power looped dark ambient bed sidechain-ducked `-8 dB` under voice, synced SFX, and 2-pass `-14.0 LUFS / -1.4 dBTP` loudnorm.

## 4. 100% Public-Domain Archival Footage Sourcing (Zero AI B-Roll)
- Pull public-domain U.S. DoD / NARA / USIA / FedFlix reels (17 U.S.C. §105) from **Internet Archive** (`archive.org/advancedsearch.php` + `/metadata/<id>/files`) using HTTP range-request slicing:
  `ffmpeg -ss <t> -i "<archive_mp4_url>" -t 12 -an -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30" -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p out.mp4`
- Supplement with public-domain **Wikimedia Commons / Wikipedia** (`generator=images` + `generator=categorymembers`) DoD/CIA stills (Ken Burns linear zoom `1.00 → 1.08`).
- Visually inspect a labeled contact sheet of every clip before compositing; stamp archival reels with bottom-left `provenance_tag` overlays.

## 5. 1080p Compositing & Automated QA
- Run `python engine/composer.py --episode episodes/<ep>/episode.json --out episodes/<ep>/final_1080p.mp4 --workers 4`.
- Specs enforced automatically: Hook ASL `~2.9s`, Body ASL `~4.1s`, full-bleed 16:9 crop, warm sepia grade (`sat 0.45`, `R/B 1.50`, radial vignette `PI/3.05`, subtle grain), `0.24s` 6-frame cross-dissolves + `0.36s` fade-to-black on cards.
- Mandatory QA gate: `av_skew_sec < 0.05s`, `I = -14.0 ± 0.5 LUFS`, `True Peak <= -1.0 dBFS`, and visual inspection of `qa/qa_contact_sheet.jpg`.
