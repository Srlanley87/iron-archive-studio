# Iron Dossier Studio — Post-Vietnam Military History Documentary Engine

An open-source, AI-agent-ready documentary production studio and reusable Agent Skill (`iron-archive-doc`) built for **Iron Dossier** to produce 1080p YouTube military history documentaries in the **Post-Vietnam Declassified Counter-Perspective** niche (*1975–2003 U.S. conflicts told through adversary records, captured tapes, RAND/IDA studies, and post-war GAO audits*).

## Agent Skill Discovery
This repository ships the complete reusable skill in all standard agent locations:
- [`SKILL.md`](./SKILL.md)
- [`.agents/skills/iron-archive-doc/SKILL.md`](./.agents/skills/iron-archive-doc/SKILL.md)
- [`.claude/skills/iron-archive-doc/SKILL.md`](./.claude/skills/iron-archive-doc/SKILL.md)

## Quick Start
```bash
# 1. Clone narrator voice across cohesive spoken paragraphs (Qwen3-TTS local)
python scripts/qwen_clone_parallel.py \
  --ref-audio path/to/ref_flow_10s.wav \
  --ref-text "Exact transcript of the 8-10s reference clip." \
  --segments-json episodes/ep01_iraqi_generals/narration_paragraphs.json \
  --out-dir episodes/ep01_iraqi_generals/vo

# 2. Render 1080p 30fps broadcast-mastered (-14 LUFS, compressed, --no-watermark) MP4 + QA sheet
python engine/composer.py \
  --episode episodes/ep01_iraqi_generals/episode.json \
  --out episodes/ep01_iraqi_generals/final_1080p.mp4 \
  --workers 4 --no-watermark

# 3. Composite Browse/Suggested 1280x720 A/B thumbnails
python engine/thumbnail.py --help
```

## Included Documentation
- [`docs/10_EPISODE_ROADMAP.md`](./docs/10_EPISODE_ROADMAP.md) — Sequenced Episodes #02–#11 with primary declassified spine reports & archival sources
- [`docs/SCRIPT_AND_CTA_BLUEPRINT.md`](./docs/SCRIPT_AND_CTA_BLUEPRINT.md) — Complete 6-chapter + 4-CTA script architecture & 3-speed WPM pacing
- [`docs/VISUAL_STYLE_BIBLE_PART1.md`](./docs/VISUAL_STYLE_BIBLE_PART1.md) & [`docs/VISUAL_AND_AUDIO_SPECS.md`](./docs/VISUAL_AND_AUDIO_SPECS.md) — Exact color grade, vignette, cross-dissolve, Ken Burns, and `-14 LUFS` audio mastering specs
