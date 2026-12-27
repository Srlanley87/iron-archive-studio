---
name: iron-archive-doc
description: End-to-end YouTube production pipeline for Iron Dossier — Post-Vietnam Declassified Military Counter-Perspective Documentaries (1975-2003 U.S. conflicts told from adversary declassified memos, RAND/IDA/DoD/GAO reports). Covers primary-source research, 6-chapter + 4-CTA scriptwriting, natural paragraph-flow Qwen3-TTS voice cloning, 100% public-domain archival footage sourcing, 1080p warm sepia compositing (--no-watermark, high-efficiency 1080p compression), -14 LUFS mastering, viral Browse/Suggested thumbnail & SEO packaging, and automated QA.
---
# Iron Dossier Documentary Production Skill (`Srlanley87/iron-archive-studio`)

Official channel brand: **Iron Dossier** (`assets/iron_dossier_badge.png`, circular transparent emblem).
Use this skill whenever producing, scripting, sourcing archival footage for, voice-cloning, rendering, or packaging a YouTube documentary in the **Post-Vietnam Declassified Military Counter-Perspective** niche (1975–2003 U.S. conflicts: Grenada 1983, Libya 1986, Operation Praying Mantis 1988, Panama 1989, Desert Storm 1991, Somalia 1993, Bosnia 1995, Kosovo 1999, Iraq 2003).

Always obey `quota-guard` (batch tool calls, compile deterministic engines once, run Qwen3-TTS + FFmpeg 100% locally at zero API cost).

## 1. The Niche & Research Formula ("1 Spine + 4 Corroborators")
- **Angle:** Never retell Wikipedia battle summaries. Frame every episode around **what the adversary's own commanders wrote, taped, or admitted in declassified archives**.
- **Primary Spine + Corroborators:** Anchor ~70% of facts in 1 primary declassified spine report (RAND, IDA *Iraqi Perspectives Project*, U.S. Army CMH, GWAPS, USMC History Division) + corroborate with DoD Final Reports, GAO audits (used for the contrarian Act-3 twist), and contemporary press.
- **Persona:** "Dry Archivist Across the Desk" — understated, factual, zero AI clichés (never use *delve, tapestry, shattered, seismic, unspeakable, chilling*). Cite formal report IDs visually in gold micro-chyrons.

## 2. Script Structure & 3-Speed Pacing (11–12 Min Target: `1,850–1,920 words`, or 18–20 Min Extended)
- **Pacing:** Body `159–168 WPM`; Hook `172–178 WPM`; All 4 CTAs accelerate (`185–200 WPM`, zero dead air).
- **Cadence:** `~12 words/sentence` avg using **Long Setup → 1-to-5 Word Guillotine**.
- **Mandatory 6-Chapter + 4-CTA Blueprint:** Cold Open Hook (`0:00–1:10`) → 3.6s `IRON DOSSIER` Logo Bumper → CTA #1 Early Subscribe (`road_to_1k` + `sub_cta_card`) → Chapters 01–03 → CTA #2 Mid-Roll Veteran/Memory Comment Prompt (`comment_cta_card`) → Chapters 04–05 → CTA #3 Soft 11s Value-Earned Like Ask (`like_cta_banner`) → Chapter 06 Contrarian Act-3 Audit Twist + 2-line epigram → Outro & CTA #4 (*"That is the file."* + merit Subscribe + `NEXT FILE` teaser + binary debate comment prompt + 16s two-slot `end_screen`).

## 3. Natural Paragraph-Flow Qwen3-TTS Voice Cloning
- **NEVER chunk into 1-sentence 5s clips!** Write `narration_paragraphs.json` as **cohesive 50–80 word spoken paragraphs (~20–26s continuous flow)** with all numbers/years spelled out in natural spoken English.
- Clone from a clean **8–10s multi-sentence baritone reference WAV** (`ref_flow_10s.wav`, 85 Hz HPF, zero clipping) via `scripts/qwen_clone_parallel.py` (2 workers × 2 threads, 4-paragraph mini-batches, `--skip-existing`) and verify word accuracy with `faster-whisper`.
- `engine/composer.py` applies 24ms cosine edge fades, gentle cohesive leveling (never per-chunk RMS jumps, never body `atempo` distortion), warm baritone EQ (`+2.4 dB @ 138 Hz`, TTS de-harsh `-2.2 dB @ 4.2 kHz`), 4s equal-power looped dark ambient bed sidechain-ducked `-8 dB` under speech, synced SFX, and 2-pass `-14.0 LUFS / -1.4 dBTP` loudnorm.

## 4. 100% Public-Domain Archival Footage Sourcing (Zero AI B-Roll)
- Pull public-domain U.S. DoD / NARA / USIA / FedFlix reels (17 U.S.C. §105) from **Internet Archive** via HTTP range-request slicing + **Wikimedia Commons / Wikipedia** (`generator=images` + `generator=categorymembers`) DoD/CIA stills.
- Visually audit clips via contact sheet before editing; stamp archival reels with bottom-left `provenance_tag` overlays.

## 5. 1080p Compositing, High-Efficiency Compression & QA
- Always render with `--no-watermark` (clean top-right frame; Iron Dossier circular logo appears on Bumper, Subscribe CTAs, Comment Avatars, and End Screen).
- Use chunked `--time-range` rendering + `-crf 23 -maxrate 2500k -bufsize 5000k` + AAC `128k` + `-movflags +faststart` so full 11–12 min 1080p videos stay sharp while compressing to `~150–180 MB` for fast upload/download.
- Mandatory QA gate: `av_skew_sec < 0.05s`, `I = -14.0 ± 0.5 LUFS`, `True Peak <= -1.0 dBFS`, visual inspection of `qa_contact_sheet.jpg`.

## 6. Mandatory Browse & Suggested Packaging Gate (EVERY EPISODE)
Never consider an episode complete until delivering the full ready-to-post YouTube Packaging Kit alongside the MP4:
1. **Suggested-Bridge Title (≤58 chars) + 2 A/B Browse Backups:** Mirror proven curiosity-gap grammar (`"What [Adversary Generals/Officers] REALLY [Verb] ... [Year]"`) to bridge directly off AWM Sandbox / post-Vietnam military documentary suggested traffic.
2. **2 A/B High-CTR 1280×720 Thumbnails (`engine/thumbnail.py`):** Generate text-free photorealistic 16:9 base art (pitch-black left 45% negative space, dramatic stunned adversary officers right 55%, golden smoky military hardware silhouette bottom-left), then programmatically composite razor-sharp 4-line stacked typography (Lines 1–2 Cream White, Line 3 Sand-Gold `#E8C98A`, Line 4 Giant White in solid Crimson Red Box `#A81224`). NEVER repeat the title — complete its curiosity gap! Visually verify zero seams/clipping.
3. **Properly Sourced YouTube Description:** 2-line hook summary, exact audio-anchored clickable timestamps (`00:00`..), full primary-source bibliography with real report/document IDs (`IDA`, `RAND`, `DoD`, `GWAPS`, `GAO`, `NARA`), public-domain archival footage credit, and engagement question.
4. **Tags & Debate Pinned Comment:** 15–20 high-signal topic/suggested tags + a polarizing binary-choice pinned comment inviting veterans/viewers to reply.
5. **Delivery:** Upload compressed 1080p MP4 + both A/B thumbnails directly to connected Google Drive.
