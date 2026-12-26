#!/usr/bin/env python3
"""Build audio-anchored `episode.json` for the 1-minute Iron Archive benchmark documentary:
'What Iraqi Generals REALLY Told Americans After 1991'
"""
import json
import os
import subprocess
import numpy as np

SR = 48000
CLIPS_DIR = "/home/antigravity/doc-studio/bench/clips"
VO_DIR = "/home/antigravity/doc-studio/bench/vo"
AUDIO_DIR = "/home/antigravity/doc-studio/assets/audio"
SFX_DIR = f"{AUDIO_DIR}/sfx"


def measure_trimmed_dur(wav_path: str, speed: float = 1.0) -> float:
    cmd = ["ffmpeg", "-v", "error", "-i", wav_path, "-f", "f32le", "-acodec", "pcm_f32le", "-ar", str(SR), "-ac", "2", "pipe:1"]
    p = subprocess.run(cmd, capture_output=True, check=True)
    arr = np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, 2)
    mono = np.abs(arr).mean(axis=1)
    nz = np.where(mono > 0.004)[0]
    if len(nz) > 0:
        s0 = max(0, nz[0] - int(0.03 * SR))
        s1 = min(len(arr), nz[-1] + int(0.06 * SR))
        arr = arr[s0:s1]
    return (len(arr) / SR) / speed


def main():
    # AWM Sandbox 3-speed gearbox: Hook 1.06x, Body 1.04x, CTAs 1.14x
    vo_specs = [
        {"id": "seg_01", "speed": 1.06, "pause_after": 0.22},
        {"id": "seg_02", "speed": 1.06, "pause_after": 0.26},
        {"id": "seg_03", "speed": 1.05, "pause_after": 0.34},
        {"id": "seg_04", "speed": 1.04, "pause_after": 0.52},  # Guillotine beat after "Eighty-six thousand."
        {"id": "seg_05", "speed": 1.05, "pause_after": 0.34},
        {"id": "seg_06", "speed": 1.03, "pause_after": 0.42},
        {"id": "seg_07", "speed": 1.05, "pause_after": 0.36},
        {"id": "seg_08", "speed": 1.02, "pause_after": 0.46},  # Epigram landing pause
        {"id": "seg_09", "speed": 1.14, "pause_after": 0.16},  # Accelerated CTA #1
        {"id": "seg_10", "speed": 1.14, "pause_after": 0.20},  # Accelerated CTA #2
    ]

    lead_in = 0.20
    end_tail = 4.50
    cursor = lead_in
    seg_times = {}
    vo_segments = []

    for sp in vo_specs:
        wav = f"{VO_DIR}/{sp['id']}.wav"
        dur = measure_trimmed_dur(wav, sp["speed"])
        seg_times[sp["id"]] = (round(cursor, 3), round(cursor + dur, 3), round(dur, 3))
        vo_segments.append({
            "id": sp["id"],
            "wav": wav,
            "speed": sp["speed"],
            "pause_after": sp["pause_after"],
        })
        cursor += dur + sp["pause_after"]

    outro_start = round(cursor, 3)
    total_dur = round(cursor + end_tail, 3)

    print("Exact audio-anchored segment map:")
    for k, v in seg_times.items():
        print(f"  {k}: {v[0]:6.2f}s -> {v[1]:6.2f}s ({v[2]:.2f}s)")
    print(f"  END SCREEN: {outro_start:.2f}s -> {total_dur:.2f}s (TOTAL={total_dur:.2f}s)")

    s1_0, s1_1, s1_d = seg_times["seg_01"]
    s2_0, s2_1, s2_d = seg_times["seg_02"]
    s3_0, s3_1, s3_d = seg_times["seg_03"]
    s4_0, s4_1, s4_d = seg_times["seg_04"]
    s5_0, s5_1, s5_d = seg_times["seg_05"]
    s6_0, s6_1, s6_d = seg_times["seg_06"]
    s7_0, s7_1, s7_d = seg_times["seg_07"]
    s8_0, s8_1, s8_d = seg_times["seg_08"]
    s9_0, s9_1, s9_d = seg_times["seg_09"]
    s10_0, s10_1, s10_d = seg_times["seg_10"]

    # 18 distinct archival shots matching AWM Sandbox's ~3.5s ASL & 6-frame (0.24s) cross-dissolves
    shot_boundaries = [
        (0.0, round(s1_0 + s1_d * 0.48, 3), f"{CLIPS_DIR}/clip_07_safwan_commanders_table.mp4", 1.0, "dissolve", 0.24),
        (round(s1_0 + s1_d * 0.48, 3), s2_0, f"{CLIPS_DIR}/clip_08_tactical_map_h1_briefing.mp4", 1.5, "dissolve", 0.24),
        (s2_0, round(s2_0 + s2_d * 0.54, 3), f"{CLIPS_DIR}/clip_11_burning_iraqi_tanks.mp4", 1.0, "dissolve", 0.24),
        (round(s2_0 + s2_d * 0.54, 3), s3_0, f"{CLIPS_DIR}/photo_03_burning_iraqi_tanks.jpg", 0.0, "dissolve", 0.24),
        (s3_0, round(s3_0 + s3_d * 0.48, 3), f"{CLIPS_DIR}/clip_02_f15_f117_jets_formation.mp4", 1.5, "dissolve", 0.24),
        (round(s3_0 + s3_d * 0.48, 3), s4_0, f"{CLIPS_DIR}/clip_04_desert_bombers_tankers.mp4", 1.2, "dissolve", 0.24),
        (s4_0, round(s4_0 + s4_d * 0.50, 3), f"{CLIPS_DIR}/clip_03_b52_stratofortress_flight.mp4", 1.0, "dissolve", 0.24),
        (round(s4_0 + s4_d * 0.50, 3), s5_0, f"{CLIPS_DIR}/clip_09_iraqi_pows_surrendering.mp4", 1.0, "dissolve", 0.24),
        (s5_0, round(s5_0 + s5_d * 0.50, 3), f"{CLIPS_DIR}/clip_16_psyop_leaflets_sand.mp4", 1.0, "dissolve", 0.24),
        (round(s5_0 + s5_d * 0.50, 3), s6_0, f"{CLIPS_DIR}/photo_05_gulf_war_psyop_leaflets.jpg", 0.0, "dissolve", 0.24),
        (s6_0, s7_0, f"{CLIPS_DIR}/clip_15_patriot_radar_scope.mp4", 1.0, "fade_black", 0.36),
        (s7_0, round(s7_0 + s7_d * 0.58, 3), f"{CLIPS_DIR}/clip_06_schwarzkopf_kto_map_briefing.mp4", 1.0, "dissolve", 0.24),
        (round(s7_0 + s7_d * 0.58, 3), s8_0, f"{CLIPS_DIR}/clip_10_abrams_desert_column.mp4", 1.0, "dissolve", 0.24),
        (s8_0, s9_0, f"{CLIPS_DIR}/clip_05_flir_precision_strike.mp4", 1.0, "dissolve", 0.24),
        (s9_0, round(s9_0 + s9_d * 0.58, 3), f"{CLIPS_DIR}/clip_13_mlrs_rockets_firing.mp4", 1.0, "fade_black", 0.36),
        (round(s9_0 + s9_d * 0.58, 3), s10_0, f"{CLIPS_DIR}/clip_12_apache_blackhawk_desert.mp4", 1.0, "dissolve", 0.24),
        (s10_0, outro_start, f"{CLIPS_DIR}/clip_14_patriot_night_launch.mp4", 1.0, "fade_black", 0.32),
        (outro_start, total_dur, f"{CLIPS_DIR}/clip_18_desert_convoy_abrams_staging.mp4", 1.0, "fade_black", 0.36),
    ]

    shots = []
    for st, en, clip, trim_s, tr, tr_d in shot_boundaries:
        shots.append({
            "clip_path": clip,
            "start": st,
            "end": en,
            "dur": round(en - st, 3),
            "trim_start": trim_s,
            "transition": tr,
            "transition_dur": tr_d,
        })

    # Calibrated AWM Sandbox Motion-Graphics & CTA Overlay Suite
    sub_cta_start = round(s9_0, 3)
    sub_cta_end = round(s9_0 + s9_d * 0.62, 3)
    sub_click_rel = round((sub_cta_end - sub_cta_start) * 0.48, 2)

    overlays = [
        # Shot 1: Present-tense paradox hook open
        {"type": "punch_title", "start": 0.25, "end": round(s1_0 + s1_d * 0.45, 3),
         "title": "BAGHDAD, NOVEMBER 1995", "subtitle": "A REPUBLICAN GUARD GENERAL SPEAKS UP", "size": 66, "y_ratio": 0.72},
        {"type": "provenance_tag", "start": 0.10, "end": round(s1_0 + s1_d * 0.47, 3),
         "text": "SAFWAN ARCHIVE · U.S. DOD, 1991"},

        # Shot 2: Map briefing
        {"type": "punch_title", "start": round(s1_0 + s1_d * 0.50, 3), "end": round(s2_0 - 0.08, 3),
         "title": "TELLING SADDAM THE TRUTH", "size": 66, "y_ratio": 0.74},
        {"type": "provenance_tag", "start": round(s1_0 + s1_d * 0.49, 3), "end": round(s2_0 - 0.05, 3),
         "text": "CENTCOM BRIEFING · 1991"},

        # Shot 3: Named primary insider lower-third
        {"type": "lower_third", "start": round(s2_0 + 0.12, 3), "end": round(s2_0 + s2_d * 0.52, 3),
         "name": "RAAD AL-HAMDANI", "role": "LT. GENERAL · IRAQI REPUBLICAN GUARD"},
        {"type": "provenance_tag", "start": round(s2_0 + 0.05, 3), "end": round(s2_0 + s2_d * 0.53, 3),
         "text": "KUWAIT THEATER · 1991"},

        # Shot 4: Saddam's retort punch-in
        {"type": "punch_title", "start": round(s2_0 + s2_d * 0.56, 3), "end": round(s3_0 - 0.08, 3),
         "title": "“MENTAL HOSTAGE”", "subtitle": "SADDAM HUSSEIN · IDA RECORD, NOV 1995", "size": 70, "y_ratio": 0.72},

        # Shot 5-6: Air Force report rewritten overnight
        {"type": "punch_title", "start": round(s3_0 + 0.15, 3), "end": round(s3_0 + s3_d * 0.46, 3),
         "title": "TWO DAYS LATER", "size": 66, "y_ratio": 0.74},
        {"type": "provenance_tag", "start": round(s3_0 + 0.05, 3), "end": round(s3_0 + s3_d * 0.47, 3),
         "text": "U.S. AIR FORCE · 1991"},
        {"type": "punch_title", "start": round(s3_0 + s3_d * 0.50, 3), "end": round(s4_0 - 0.08, 3),
         "title": "REWRITTEN OVERNIGHT", "subtitle": "REPORT ALTERED TO AVOID SADDAM'S WRATH", "size": 64, "y_ratio": 0.72},

        # Shot 7: 29 Million Leaflets stat counter
        {"type": "stat_counter", "start": round(s4_0 + 0.25, 3), "end": round(s4_0 + s4_d * 0.48, 3),
         "start_number": 12, "target_number": 29, "suffix": " MILLION", "commas": False, "count_dur": 0.55,
         "label": "SURRENDER LEAFLETS DROPPED OVER KUWAIT", "source": "USAF PSYOP REPORT · 1994"},

        # Shot 8: 2-word Stat Guillotine (86,743!)
        {"type": "stat_counter", "start": round(s4_0 + s4_d * 0.54, 3), "end": round(s5_0 - 0.05, 3),
         "start_number": 42000, "target_number": 86743, "count_dur": 0.65,
         "label": "IRAQI TROOPS SURRENDERED IN FOUR DAYS", "source": "ICRC / DOD FINAL REPORT TO CONGRESS · 1992"},

        # Shot 9-10: Real leaflet clip + 345 receipt stat
        {"type": "punch_title", "start": round(s5_0 + 0.12, 3), "end": round(s5_0 + s5_d * 0.48, 3),
         "title": "EXECUTION FOR POSSESSION", "size": 62, "y_ratio": 0.74},
        {"type": "provenance_tag", "start": round(s5_0 + 0.05, 3), "end": round(s5_0 + s5_d * 0.49, 3),
         "text": "U.S. PSYOP ARCHIVE · 1991"},
        {"type": "stat_counter", "start": round(s5_0 + s5_d * 0.52, 3), "end": round(s6_0 - 0.06, 3),
         "start_number": 120, "target_number": 345, "count_dur": 0.50,
         "label": "LEAFLETS CARRIED BY ONE SURRENDERING PRISONER", "source": "4TH PSYOP GROUP REPORT · 1994"},

        # Shot 11: Signature Darkened Typewriter Quote Card (clone of 0602_quote.jpg)
        {"type": "quote_card", "start": round(s6_0 + 0.08, 3), "end": round(s7_0 - 0.06, 3),
         "quote": "One lied to the other from the first lieutenant up, until it reached Saddam.",
         "attribution": "IRAQI AIR DEFENSE GENERAL · CAPTURED RECORD / IDA"},

        # Shot 12: Animated Horizontal Comparison Bar Chart (clone of 0822_barchart.jpg)
        {"type": "bar_chart", "start": round(s7_0 + 0.10, 3), "end": round(s7_0 + s7_d * 0.56, 3),
         "heading": "THE COLLAPSE ON PAPER",
         "bars": [
             {"label": "BRIEFED IRAQI THEATER STRENGTH", "value": 623000, "display": "623,000", "color": "grey", "value_inside": True},
             {"label": "CAPTURED IN 4 DAYS", "value": 86743, "display": "86,743", "color": "crimson", "value_inside": False},
         ],
         "source": "DOD FINAL REPORT (1992) · GWAPS VOL. II"},

        # Shot 13: Abrams advancing across empty brigades
        {"type": "caption_pill", "start": round(s7_0 + s7_d * 0.60, 3), "end": round(s8_0 - 0.08, 3),
         "text": "HOLLOWED OUT BEFORE DAY ONE · KUWAIT, 1991"},

        # Shot 14: 2-line Parallel Epigram (clone of 11:08 AIRMEN / TANK GENERALS)
        {"type": "punch_title", "start": round(s8_0 + 0.18, 3), "end": round(s9_0 - 0.08, 3),
         "title": "PRECISION WEAPONS", "subtitle": "VS. A SYSTEM THAT PUNISHED THE TRUTH", "size": 68, "y_ratio": 0.72},
        {"type": "provenance_tag", "start": round(s8_0 + 0.05, 3), "end": round(s9_0 - 0.06, 3),
         "text": "U.S. AIR FORCE · F-111 STRIKE, 1991"},

        # Shot 15: Animated Subscribe + Bell + Like CTA Card (clone of 1116_cta_card.jpg)
        {"type": "sub_cta_card", "start": sub_cta_start, "end": sub_cta_end,
         "click_time": sub_click_rel, "footer": "NEW FILES EVERY WEEK"},

        # Shot 16: Next File Teaser Card (clone of 11:20 NEXT FILE)
        {"type": "chapter_card", "start": round(sub_cta_end + 0.04, 3), "end": round(s10_0 - 0.05, 3),
         "eyebrow": "NEXT FILE ON MY DESK", "title": "PANAMA", "brush_accent": "JUST CAUSE", "date": "DECEMBER 1989"},

        # Shot 17: Live-Typing YouTube Comment-Box CTA (clone of 1131_comment_box.jpg)
        {"type": "comment_cta_card", "start": round(s10_0 + 0.05, 3), "end": round(outro_start - 0.05, 3),
         "prompt": "AIRPOWER — OR SADDAM'S\nOWN YES-MEN?",
         "sample_comment": "Yes-men. You can't fight a war you aren't allowed to see.",
         "pill": "TELL ME IN THE COMMENTS"},

        # Shot 18: Branded Two-Slot End Screen (clone of 1146_endscreen.jpg)
        {"type": "end_screen", "start": round(outro_start, 3), "end": total_dur,
         "headline": "AIRPOWER OR YES-MEN?"},
    ]

    # Synced SFX cues
    sfx = [
        {"time": round(s4_0 + 0.30, 3), "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -14.0},
        {"time": round(s4_0 + s4_d * 0.56, 3), "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -11.0},
        {"time": round(s5_0 + s5_d * 0.54, 3), "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -14.0},
        {"time": round(s6_0 + 0.15, 3), "wav": f"{SFX_DIR}/paper_whoosh.wav", "gain_db": -16.0},
        {"time": round(s7_0 + 0.15, 3), "wav": f"{SFX_DIR}/paper_whoosh.wav", "gain_db": -17.0},
        {"time": round(sub_cta_start + sub_click_rel, 3), "wav": f"{SFX_DIR}/click_sub.wav", "gain_db": -11.0},
        {"time": round(sub_cta_end + 0.08, 3), "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -12.5},
    ]
    # Add subtle vintage typewriter ticks during Quote Card & Comment-Box live typing
    for i in range(6):
        sfx.append({"time": round(s6_0 + 0.45 + i * 0.34, 3), "wav": f"{SFX_DIR}/type_tick.wav", "gain_db": -22.0})
    for i in range(8):
        sfx.append({"time": round(s10_0 + 0.65 + i * 0.32, 3), "wav": f"{SFX_DIR}/type_tick.wav", "gain_db": -21.0})

    episode = {
        "title": "What Iraqi Generals REALLY Told Americans After 1991",
        "channel_name": "IRON ARCHIVE",
        "badge_path": "/home/antigravity/doc-studio/assets/iron_archive_badge.png",
        "fps": 30,
        "width": 1920,
        "height": 1080,
        "lead_in_sec": lead_in,
        "end_screen_tail_sec": end_tail,
        "vo_segments": vo_segments,
        "bgm": {
            "wav": f"{AUDIO_DIR}/bgm_bed_75s.wav",
            "pause_gain_db": -3.5,
            "duck_gain_db": -9.0,
            "outro_boost_db": 5.5,
        },
        "sfx": sfx,
        "shots": shots,
        "overlays": overlays,
    }

    out_json = "/home/antigravity/doc-studio/bench/episode.json"
    with open(out_json, "w") as f:
        json.dump(episode, f, indent=2)
    print(f"Wrote {out_json} ({len(shots)} shots, {len(overlays)} overlays, {len(sfx)} SFX, total={total_dur:.2f}s)")


if __name__ == "__main__":
    main()
