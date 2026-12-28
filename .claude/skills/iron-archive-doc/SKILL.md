---
name: iron-archive-doc
description: End-to-end YouTube production pipeline for Iron Dossier — Post-Vietnam Declassified Military Counter-Perspective Documentaries (1975-2003 U.S. conflicts told from adversary declassified memos, RAND/IDA/NHHC/ICJ/GAO reports). Targets 18-20 min retention-engineered runtime, weekly YouTube algorithm viral topic vetting (80%+ confidence, no hardcoded unvetted next-video teasers), natural paragraph-flow Qwen3-TTS voice cloning, 100% public-domain archival footage, 1080p warm sepia compositing (--no-watermark, high-efficiency 1080p compression), -14 LUFS mastering, viral Browse/Suggested thumbnail & SEO packaging, and automated QA.
---
# Iron Dossier Documentary Production Skill (`Srlanley87/iron-archive-studio`)

Official channel brand: **Iron Dossier** (`assets/iron_dossier_badge.png`, circular transparent emblem).
Use this skill whenever producing, scripting, sourcing archival footage for, voice-cloning, rendering, or packaging a YouTube documentary in the **Post-Vietnam Declassified Military Counter-Perspective** niche (1975–2003 U.S. conflicts told through adversary archives, declassified studies, court filings, and post-war audits).

Always obey `quota-guard` (batch tool calls, compile deterministic engines once, run Qwen3-TTS + FFmpeg 100% locally at zero API cost).

## 1. Weekly YouTube Algorithm Vetting (80%+ Viral Confidence Gate)
- **Never hardcode an unvetted "Next File" promise** at the end of a video. Before starting any new episode, run live YouTube search & trend analysis across candidate topics to verify:
  1. **Proven multi-hundred-thousand to multi-million view demand** in military history / naval / aviation / Cold War documentaries.
  2. **Zero or low competition on the Counter-Perspective angle** (`"What [Adversary Admirals/Generals/Commanders] REALLY [Saw/Thought/Admitted]..."`).
  3. **High-stakes visual & hardware contrast** (iconic warships, stealth aircraft, superpower clashes, 1-day/8-hour/100-hour shock timelines) — not low-stakes minor skirmishes.
  4. **Suggested-feed bridge** to breakout competitors and previous channel uploads.
- Only commit to an episode topic if its combined Demand + Blue-Ocean Angle + Thumbnail CTR score is **≥80% viral confidence**. Only tease a next episode if that next topic has already passed the 80% gate.

## 2. The Niche & Research Formula ("1 Spine + 4 Corroborators")
- **Angle:** Never retell Wikipedia summaries. Frame every episode around **what the adversary's own commanders saw, recorded, admitted under oath, or changed in doctrine afterward**.
- **Primary Spine + Corroborators:** Anchor ~70% of facts in 1–2 official primary spines (NHHC H-Grams & Deck Logs, ICJ filings, RAND, IDA *Iraqi Perspectives Project*, U.S. Army CMH, GWAPS) + corroborate with DoD Reports, GAO/BDA audits (for the contrarian Act-3 twist), and official oral histories.
- **Persona:** "Dry Archivist Across the Desk" — understated, factual, zero AI clichés (never use *delve, tapestry, shattered, seismic, unspeakable, chilling*). Cite formal report/case IDs visually in gold micro-chyrons.

## 3. 18–20 Minute Retention-Engineered Script & Pacing Architecture
- **Target Runtime:** **18–20 minutes** (`~2,800–3,050 spoken words`, `~42–46` cohesive spoken paragraphs, `7–8` tightly escalating chapters, zero filler).
- **Retention Rules (Engineered for 50%+ AVD & High Browse Push):**
  - **Cold Open (`0:00–0:50`):** Drop straight into the moment of peak shock with concrete numbers and an unanswered mystery.
  - **Brisk 2.5s `IRON DOSSIER` Logo Sting (`~0:50`) — ZERO minute-1 subscribe card interruption!** On a growing channel, asking for a subscribe at minute 1 causes immediate drop-off before viewers trust the channel. Dive straight into Chapter 1 action instead.
  - **Open-Loop Cliffhangers:** Close every chapter by opening a concrete tactical or declassified question answered in the next chapter so viewers stay past minutes 3, 6, 10, and 15.
  - **Mid-Roll Soft Engagement (~8:30–10:00, AFTER 3–4 major payoffs):** One concise, value-earned veteran/comment prompt (`comment_cta_card`) + brief subscribe mention (`sub_cta_card`).
  - **Late Soft Like Ask (~14:30):** Brief 10s `like_cta_banner` right before the Act-3 Contrarian Audit Twist.
  - **Outro (`~17:30–19:30`):** Act-3 epigram (*"That is the file."*) → merit-based Subscribe → polarizing binary debate comment prompt → clean 16s two-slot `end_screen` (`WATCH NEXT` / `MORE FROM IRON DOSSIER`) with no hardcoded unvetted next-video promise.
- **Cadence:** Body `158–166 WPM`; Hook `170–176 WPM`; CTAs brisk (`180–192 WPM`, zero dead air). Use **Long Setup → 1-to-5 Word Guillotine** (~12 words/sentence avg).

## 4. Natural Paragraph-Flow Qwen3-TTS Voice Cloning
- **NEVER chunk into 1-sentence 5s clips!** Write `narration_paragraphs.json` as **cohesive 55–80 word spoken paragraphs (~22–28s continuous flow)** with all numbers/years/hull numbers spelled out in natural spoken English.
- Clone from the clean **9.7s multi-sentence baritone reference WAV** (`ref_flow_10s.wav`) via `scripts/qwen_clone_parallel.py` (2 workers × 2 threads, `--skip-existing`, mini-batches of 6–8 paragraphs to stay well under command timeouts) and verify word accuracy with Whisper.
- `engine/composer.py` applies 24ms cosine edge fades, gentle cohesive leveling (never per-chunk RMS jumps, never body `atempo` distortion), warm baritone EQ (`+2.4 dB @ 138 Hz`, TTS de-harsh `-2.2 dB @ 4.2 kHz`), 4s equal-power looped dark ambient bed sidechain-ducked `-8 dB` under speech, synced SFX, and 2-pass `-14.0 LUFS / -1.4 dBTP` loudnorm.

## 5. 100% Public-Domain Archival Footage Sourcing (Zero AI B-Roll)
- Pull public-domain U.S. DoD / NARA / DIMOC / FedFlix reels (`17 U.S.C. §105`) from **Internet Archive** via HTTP range-request slicing + **Wikimedia Commons** DoD/Navy archival photos.
- Visually audit clips via contact sheet before editing; stamp archival reels with bottom-left `provenance_tag` overlays.

## 6. 1080p Compositing, High-Efficiency Compression & QA
- Always render with `--no-watermark` (clean top-right frame; Iron Dossier circular logo appears on Bumper, Subscribe CTAs, Comment Avatars, and End Screen).
- Use chunked `--time-range` rendering (110–180s chunks for 18–20 min episodes) + `-crf 23 -maxrate 2500k -bufsize 5000k` + AAC `128k` + `-movflags +faststart` so full 18–20 min 1080p videos stay razor-sharp at `~260–320 MB`.
- Mandatory QA gate: `av_skew_sec < 0.05s`, `I = -14.0 ± 0.5 LUFS`, `True Peak <= -1.0 dBFS`, visual inspection of `qa_contact_sheet.jpg`.

## 7. Mandatory Browse & Suggested Packaging Gate (EVERY EPISODE)
Never consider an episode complete until delivering the full ready-to-post YouTube Packaging Kit alongside the MP4:
1. **Suggested-Bridge Title (≤62 chars) + 2 A/B Browse Backups:** Mirror proven curiosity-gap grammar (`"What [Adversary Admirals/Generals] REALLY [Saw/Thought] When America ..."`).
2. **2 A/B High-CTR 1280×720 Thumbnails (`engine/thumbnail.py`):** Text-free photorealistic 16:9 base art (pitch-black left 45% negative space, dramatic stunned adversary commander right 55%, glowing smoky hardware silhouette bottom-left) + razor-sharp 4-line stacked typography (Lines 1–2 Cream White, Line 3 Sand-Gold `#E8C98A`, Line 4 Giant White in solid Crimson Red Box `#A81224`). NEVER repeat the title — complete its curiosity gap! Visually verify zero seams/clipping.
3. **Properly Sourced YouTube Description:** 2-line hook summary, exact audio-anchored clickable timestamps (`00:00`..), full primary-source bibliography with real report/case IDs, public-domain archival footage credit, synthetic narration disclosure note, and engagement question.
4. **Tags & Debate Pinned Comment:** 18–20 high-signal topic/suggested tags + polarizing binary-choice pinned comment inviting veterans/viewers to reply.
5. **Delivery:** Upload compressed 1080p MP4 + both A/B thumbnails + `PACKAGING.md` directly to connected Google Drive AND push repo updates to GitHub.