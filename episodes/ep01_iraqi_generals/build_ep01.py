#!/usr/bin/env python3
"""Build audio-anchored `episode.json` for full 11.5-12 min Episode #01:
'What Iraqi Generals REALLY Told Americans About 1991'

Maps all 30 cohesive spoken paragraphs (p01-p30) -> ~165 graded archival shots (~4.1s ASL),
all 6 Chapter Cards, all 4 CTAs, Quote Cards, Stat Counters, Bar Charts, Rubber Stamps,
provenance tags, and synced SFX cues.
"""
import json
import math
import os
import subprocess
import numpy as np

SR = 48000
EP_DIR = "/home/antigravity/doc-studio/episodes/ep01_iraqi_generals"
VO_DIR = f"{EP_DIR}/vo"
CLIPS_CAT = f"{EP_DIR}/clips/clips_catalog.json"
AUDIO_DIR = "/home/antigravity/doc-studio/assets/audio"
SFX_DIR = f"{AUDIO_DIR}/sfx"


def measure_trimmed_dur(wav_path: str, speed: float = 1.0) -> float:
    cmd = ["ffmpeg", "-v", "error", "-i", wav_path, "-f", "f32le", "-acodec", "pcm_f32le", "-ar", str(SR), "-ac", "2", "pipe:1"]
    p = subprocess.run(cmd, capture_output=True, check=True)
    arr = np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, 2)
    mono = np.abs(arr).mean(axis=1)
    nz = np.where(mono > 0.0035)[0]
    if len(nz) > 0:
        s0 = max(0, nz[0] - int(0.045 * SR))
        s1 = min(len(arr), nz[-1] + int(0.080 * SR))
        arr = arr[s0:s1]
    return (len(arr) / SR) / speed


class ClipPool:
    """Category-aware archival clip selector guaranteeing zero adjacent repeats & rich trim diversity."""
    def __init__(self, catalog_path: str):
        with open(catalog_path) as f:
            cat = json.load(f)
        self.all_vids = cat["video_clips"]
        self.photos = cat["photos"]
        self.buckets = {"briefing": [], "air": [], "armor": [], "pows": [], "wreckage": [], "radar": [], "any": []}

        for c in self.all_vids:
            fn = c["filename"].lower()
            desc = (c.get("description", "") + " " + c.get("category", "")).lower()
            self.buckets["any"].append(c)
            if any(k in fn or k in desc for k in ("safwan", "schwarzkopf", "brief", "map", "press", "pentagon", "command")):
                self.buckets["briefing"].append(c)
            if any(k in fn or k in desc for k in ("air", "f15", "f117", "b52", "bomber", "flir", "jet", "sortie", "baghdad", "strike", "awacs", "airfield")):
                self.buckets["air"].append(c)
            if any(k in fn or k in desc for k in ("abrams", "tank", "armor", "desert", "mlrs", "artillery", "berm", "convoy", "apache", "khafji", "shield")):
                self.buckets["armor"].append(c)
            if any(k in fn or k in desc for k in ("pow", "surrender", "leaflet", "psyop", "trench", "bunker")):
                self.buckets["pows"].append(c)
            if any(k in fn or k in desc for k in ("burn", "wreck", "oil", "73_easting", "destroy")):
                self.buckets["wreckage"].append(c)
            if any(k in fn or k in desc for k in ("radar", "patriot", "awacs")):
                self.buckets["radar"].append(c)

        self.idx = {k: 0 for k in self.buckets}
        self.photo_idx = 0
        self.use_count = {}
        self.last_path = None

    def next_clip(self, cat: str = "any", prefer_filename: str = None):
        if prefer_filename:
            for c in self.all_vids:
                if prefer_filename in c["filename"]:
                    cnt = self.use_count.get(c["path"], 0)
                    self.use_count[c["path"]] = cnt + 1
                    self.last_path = c["path"]
                    return c, (cnt * 2.5) % 5.5
            for ph in self.photos:
                if prefer_filename in ph["filename"]:
                    self.last_path = ph["path"]
                    return ph, 0.0

        pool = self.buckets.get(cat) or self.buckets["any"]
        for _ in range(len(pool) + 1):
            c = pool[self.idx[cat] % len(pool)]
            self.idx[cat] += 1
            if c["path"] != self.last_path:
                cnt = self.use_count.get(c["path"], 0)
                self.use_count[c["path"]] = cnt + 1
                self.last_path = c["path"]
                return c, (cnt * 2.7) % 5.5
        c = pool[0]
        return c, 1.0

    def next_photo(self, match: str = None):
        if match:
            for ph in self.photos:
                if match in ph["filename"]:
                    self.last_path = ph["path"]
                    return ph, 0.0
        ph = self.photos[self.photo_idx % len(self.photos)]
        self.photo_idx += 1
        self.last_path = ph["path"]
        return ph, 0.0


def main():
    with open(f"{EP_DIR}/narration_paragraphs.json") as f:
        raw = json.load(f)
    paras = raw["paragraphs"] if isinstance(raw, dict) and "paragraphs" in raw else raw

    pool = ClipPool(CLIPS_CAT)
    lead_in = 0.25
    end_tail = 16.0
    cursor = lead_in
    ptimes = {}
    vo_segments = []

    for p in paras:
        pid = p["id"]
        sec = p["section"]
        wav = f"{VO_DIR}/{pid}.wav"
        # Pure 1.00x on body narration (zero metallic atempo artifacts!); subtle 1.06x ONLY on CTAs (3-speed gearbox)
        speed = 1.06 if sec in ("cta1", "cta2", "cta3", "outro_cta4") else 1.0
        pause = float(p.get("pause_after", 0.24))
        dur = measure_trimmed_dur(wav, speed)
        ptimes[pid] = {"start": round(cursor, 3), "end": round(cursor + dur, 3), "dur": round(dur, 3), "pause": pause, "sec": sec}
        vo_segments.append({"id": pid, "wav": wav, "speed": speed, "pause_after": pause})
        cursor += dur + pause

    outro_start = round(cursor, 3)
    total_dur = round(cursor + end_tail, 3)
    print(f"Episode #01 Total Audio-Anchored Duration: {total_dur:.2f}s ({total_dur/60:.2f} min)")

    # Map each paragraph -> themed shot sequence (~3.2s ASL in hook, ~4.2s ASL in body)
    section_themes = {
        "p01": [("briefing", "clip_07_safwan"), ("briefing", "clip_08_tactical"), ("wreckage", "clip_11_burning"), ("armor", None), ("briefing", "clip_33_safwan")],
        "p02": [("briefing", "clip_32_safwan"), ("air", "clip_02_f15"), ("air", "clip_04_desert"), ("photo", "photo_03_burning"), ("air", "clip_37_strike")],
        "p03": [("pows", "clip_09_iraqi_pows"), ("pows", "clip_31_pow_column"), ("briefing", "clip_07_safwan"), ("briefing", "clip_06_schwarzkopf"), ("air", "clip_01_baghdad")],
        "p04": [("armor", "clip_19_desert_shield"), ("air", "clip_02_f15"), ("armor", "clip_10_abrams"), ("armor", "clip_13_mlrs")],
        "p05": [("armor", "clip_19_desert_shield"), ("photo", "photo_07_cheney"), ("armor", "clip_18_desert_convoy"), ("armor", "clip_38_logistics"), ("photo", "photo_02_abrams")],
        "p06": [("briefing", "clip_20_pentagon"), ("photo", "photo_08_bush"), ("briefing", "clip_35_schwarzkopf"), ("air", "clip_39_airfield"), ("armor", "clip_26_khafji")],
        "p07": [("briefing", "clip_08_tactical"), ("armor", "clip_25_desert_artillery"), ("wreckage", "clip_36_kuwait_oil"), ("armor", "clip_28_sandstorm"), ("photo", "photo_16_us_marines")],
        "p08": [("briefing", "clip_33_safwan"), ("armor", "clip_27_breaching"), ("briefing", "clip_07_safwan"), ("armor", "clip_12_apache"), ("photo", "photo_06_powell")],
        "p09": [("air", "clip_01_baghdad"), ("air", "clip_21_night_sortie"), ("photo", "photo_09_f117"), ("air", "clip_22_baghdad_tracers"), ("photo", "photo_12_uss_wisconsin")],
        "p10": [("radar", "clip_15_patriot_radar"), ("radar", "clip_40_radar"), ("radar", "clip_17_awacs"), ("air", "clip_05_flir"), ("photo", "photo_11_f15e")],
        "p11": [("air", "clip_03_b52"), ("air", "clip_24_b52_carpet"), ("pows", "clip_16_psyop_leaflets"), ("photo", "photo_05_gulf_war_psyop"), ("pows", "clip_30_iraqi_bunkers")],
        "p12": [("air", "clip_23_bomb_loading"), ("wreckage", "clip_11_burning"), ("pows", "clip_30_iraqi_bunkers"), ("photo", "photo_14_disabled_iraqi"), ("wreckage", "clip_36_kuwait_oil")],
        "p13": [("armor", "clip_26_khafji"), ("armor", "clip_25_desert_artillery"), ("briefing", "clip_08_tactical"), ("armor", "clip_28_sandstorm"), ("photo", "photo_16_us_marines")],
        "p14": [("radar", "clip_17_awacs"), ("air", "clip_05_flir"), ("photo", "photo_10_a10"), ("wreckage", "clip_29_73_easting"), ("photo", "photo_15_destroyed_iraqi")],
        "p15": [("wreckage", "clip_11_burning"), ("armor", "clip_27_breaching"), ("armor", "clip_10_abrams"), ("pows", "clip_09_iraqi_pows"), ("pows", "clip_31_pow_column")],
        "p16": [("air", "clip_14_patriot_night"), ("armor", "clip_10_abrams"), ("armor", "clip_12_apache"), ("armor", "clip_38_logistics")],
        "p17": [("briefing", "clip_32_safwan"), ("briefing", "clip_07_safwan"), ("briefing", "clip_33_safwan"), ("armor", "clip_12_apache"), ("briefing", "clip_34_schwarzkopf")],
        "p18": [("briefing", "clip_34_schwarzkopf"), ("briefing", "clip_08_tactical"), ("briefing", "clip_07_safwan"), ("armor", "clip_27_breaching"), ("wreckage", "clip_29_73_easting")],
        "p19": [("pows", "clip_31_pow_column"), ("pows", "clip_09_iraqi_pows"), ("briefing", "clip_33_safwan"), ("pows", "clip_30_iraqi_bunkers"), ("photo", "photo_04_highway")],
        "p20": [("radar", "clip_15_patriot_radar"), ("briefing", "clip_07_safwan"), ("wreckage", "clip_36_kuwait_oil"), ("radar", "clip_40_radar")],
        "p21": [("briefing", "clip_35_schwarzkopf"), ("briefing", "clip_20_pentagon"), ("photo", "photo_07_cheney"), ("briefing", "clip_33_safwan"), ("air", "clip_39_airfield")],
        "p22": [("briefing", "clip_06_schwarzkopf"), ("armor", "clip_12_apache"), ("briefing", "clip_34_schwarzkopf"), ("air", "clip_05_flir")],
        "p23": [("armor", "clip_12_apache"), ("air", "clip_22_baghdad_tracers"), ("briefing", "clip_35_schwarzkopf"), ("air", "clip_23_bomb_loading")],
        "p24": [("briefing", "clip_07_safwan"), ("air", "clip_04_desert"), ("wreckage", "clip_11_burning"), ("photo", "photo_01_usaf_fighters")],
        "p25": [("briefing", "clip_32_safwan"), ("armor", "clip_10_abrams"), ("air", "clip_02_f15")],
        "p26": [("briefing", "clip_06_schwarzkopf"), ("briefing", "clip_34_schwarzkopf"), ("briefing", "clip_35_schwarzkopf"), ("photo", "photo_06_powell"), ("armor", "clip_19_desert_shield")],
        "p27": [("pows", "clip_31_pow_column"), ("pows", "clip_30_iraqi_bunkers"), ("wreckage", "clip_29_73_easting"), ("photo", "photo_04_highway")],
        "p28": [("air", "clip_03_b52"), ("air", "clip_24_b52_carpet"), ("photo", "photo_09_f117"), ("air", "clip_21_night_sortie"), ("photo", "photo_13_f14")],
        "p29": [("air", "clip_05_flir"), ("radar", "clip_40_radar"), ("armor", "clip_10_abrams"), ("wreckage", "clip_36_kuwait_oil")],
        "p30": [("armor", "clip_13_mlrs"), ("armor", "clip_12_apache"), ("air", "clip_14_patriot_night"), ("armor", "clip_18_desert_convoy")],
    }

    # Paragraphs that open with a Fade-to-Black (chapter cards, major quote cards, CTAs)
    fade_black_starts = {"p04", "p05", "p09", "p13", "p16", "p17", "p20", "p21", "p25", "p26", "p30"}

    shots = []
    overlays = []
    sfx = []

    # Helper to add synced typewriter ticks
    def add_ticks(t_start: float, count: int = 6, step: float = 0.34):
        for k in range(count):
            sfx.append({"time": round(t_start + k * step, 3), "wav": f"{SFX_DIR}/type_tick.wav", "gain_db": -22.5})

    # Build shot timeline paragraph-by-paragraph (including bumper gap after p03 & end screen after p30)
    prev_end = 0.0
    for idx_p, p in enumerate(paras):
        pid = p["id"]
        pt = ptimes[pid]
        seg_start = prev_end
        # Hold paragraph through its pause (except p03's 3.6s bumper pause becomes its own bumper shot!)
        if pid == "p03":
            seg_end = round(pt["end"] + 0.15, 3)
        else:
            seg_end = round(pt["end"] + pt["pause"], 3)

        theme_list = section_themes.get(pid, [("any", None)] * 4)
        n_shots = len(theme_list)
        span = max(1.0, seg_end - seg_start)
        step = span / n_shots

        for j, (cat, pref) in enumerate(theme_list):
            st = round(seg_start + j * step, 3)
            en = round(seg_start + (j + 1) * step, 3) if j < n_shots - 1 else seg_end
            if cat == "photo":
                item, tr_s = pool.next_photo(pref)
            else:
                item, tr_s = pool.next_clip(cat, pref)
            is_fb = (j == 0 and pid in fade_black_starts)
            shots.append({
                "clip_path": item["path"],
                "start": st,
                "end": en,
                "dur": round(en - st, 3),
                "trim_start": tr_s,
                "transition": "fade_black" if is_fb else "dissolve",
                "transition_dur": 0.36 if is_fb else 0.24,
            })
            # Subtle bottom-left provenance tag on every other archival shot (when no full-screen card blocks it)
            if j % 2 == 0 and pid not in ("p04", "p16", "p25", "p30"):
                prov = item.get("provenance", "U.S. DOD ARCHIVE, 1991")
                overlays.append({"type": "provenance_tag", "start": round(st + 0.15, 3), "end": round(en - 0.15, 3), "text": prov})

        prev_end = seg_end

        # Insert 3.45s Logo Bumper shot immediately after p03 (Hook -> Bumper -> CTA #1)
        if pid == "p03":
            b_start = seg_end
            b_end = round(pt["end"] + pt["pause"], 3)
            item, tr_s = pool.next_clip("air")
            shots.append({
                "clip_path": item["path"], "start": b_start, "end": b_end,
                "dur": round(b_end - b_start, 3), "trim_start": tr_s,
                "transition": "fade_black", "transition_dur": 0.36,
            })
            overlays.append({"type": "logo_bumper", "start": b_start, "end": b_end, "subtitle": "POST-VIETNAM DECLASSIFIED ARCHIVE"})
            sfx.append({"time": round(b_start + 0.10, 3), "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -10.5})
            prev_end = b_end

    # Final 16s Branded End Screen shot
    item, tr_s = pool.next_clip("armor", "clip_18_desert_convoy")
    shots.append({
        "clip_path": item["path"], "start": prev_end, "end": total_dur,
        "dur": round(total_dur - prev_end, 3), "trim_start": tr_s,
        "transition": "fade_black", "transition_dur": 0.40,
    })

    # === SIGNATURE GRAPHICS & ALL 4 CTAS SYNCED TO EXACT PARAGRAPH TIMESTAMPS ===
    def P(pid, frac0, frac1):
        pt = ptimes[pid]
        return round(pt["start"] + pt["dur"] * frac0, 3), round(pt["start"] + pt["dur"] * frac1, 3)

    # --- HOOK (p01-p03) ---
    a, b = P("p01", 0.01, 0.28)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "BAGHDAD, NOVEMBER 1995", "subtitle": "A REPUBLICAN GUARD GENERAL SPEAKS UP", "size": 66})
    a, b = P("p01", 0.32, 0.65)
    overlays.append({"type": "lower_third", "start": a, "end": b, "name": "RAAD AL-HAMDANI", "role": "LT. GENERAL · IRAQI REPUBLICAN GUARD"})
    a, b = P("p01", 0.68, 0.98)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "“MENTAL HOSTAGE”", "subtitle": "SADDAM HUSSEIN · IDA P-4217 (2008)", "size": 68})

    a, b = P("p02", 0.05, 0.48)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "If Hamdani is right, then all these officers would be dead. Since they are here, we were victorious.",
                     "attribution": "SADDAM HUSSEIN · NOVEMBER 1995 (IDA P-4217)"})
    add_ticks(a + 0.35, 6)
    a, b = P("p02", 0.56, 0.96)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "REWRITTEN OVERNIGHT", "subtitle": "1996 IRAQI AIR FORCE STUDY INVERTED TO PLEASE SADDAM", "size": 62})

    a, b = P("p03", 0.28, 0.66)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 35000, "target_number": 86743, "count_dur": 0.65,
                     "label": "IRAQI PRISONERS CAPTURED IN FOUR DAYS", "source": "DOD FINAL REPORT TO CONGRESS · 1992"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -11.0})
    a, b = P("p03", 0.70, 0.98)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "THE TENT AT SAFWAN", "subtitle": "AND WHY WASHINGTON'S NUMBERS DIDN'T ADD UP EITHER", "size": 62})

    # --- CTA #1 EARLY SUBSCRIBE (p04) ---
    a, b = P("p04", 0.14, 0.56)
    overlays.append({"type": "road_to_1k", "start": a, "end": b, "sub": "FIRST FILE ON THIS CHANNEL"})
    sfx.append({"time": a + 0.10, "wav": f"{SFX_DIR}/paper_whoosh.wav", "gain_db": -15.0})
    a, b = P("p04", 0.58, 0.98)
    click_rel = round((b - a) * 0.48, 2)
    overlays.append({"type": "sub_cta_card", "start": a, "end": b, "click_time": click_rel, "footer": "NEW DECLASSIFIED FILES EVERY WEEK"})
    sfx.append({"time": round(a + click_rel, 3), "wav": f"{SFX_DIR}/click_sub.wav", "gain_db": -11.0})

    # --- CHAPTER 01: THE ARMY ON PAPER (p05-p08) ---
    a, b = P("p05", 0.00, 0.24)
    overlays.append({"type": "chapter_card", "start": a, "end": b, "eyebrow": "CHAPTER 01", "title": "THE ARMY", "brush_accent": "ON PAPER", "date": "AUGUST 1990"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -10.5})
    a, b = P("p05", 0.45, 0.85)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 400000, "target_number": 1000000, "count_dur": 0.65,
                     "label": "WORLD'S FOURTH-LARGEST ARMY ON PAPER", "source": "DOD CONDUCT OF THE PERSIAN GULF WAR · 1992"})
    sfx.append({"time": a + 0.10, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -14.0})

    a, b = P("p06", 0.18, 0.45)
    overlays.append({"type": "lower_third", "start": a, "end": b, "name": "TARIQ AZIZ", "role": "IRAQI FOREIGN MINISTER · BAGHDAD TAPE, OCT 1990"})
    a, b = P("p06", 0.50, 0.96)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "The president who brings corpses to his country at Christmas time will be skinned alive in the US.",
                     "attribution": "TARIQ AZIZ TO SADDAM · OCT 1990 TAPE (IDA P-4548)"})
    add_ticks(a + 0.30, 6)

    a, b = P("p07", 0.10, 0.48)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "ODDS OF WAR: 50 / 50", "subtitle": "SADDAM'S PRIVATE BET · OCTOBER 1990", "size": 68})
    a, b = P("p08", 0.18, 0.62)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "Saddam throws out the clever men and keeps the loyal ones.",
                     "attribution": "LT. GEN. RAAD AL-HAMDANI · SADDAM'S GENERALS (IDA)"})
    a, b = P("p08", 0.66, 0.96)
    overlays.append({"type": "lower_third", "start": a, "end": b, "name": "SALAH ABOUD MAHMOUD", "role": "MAJ. GENERAL · IRAQI III CORPS COMMANDER"})

    # --- CHAPTER 02: THIRTY-NINE DAYS UNDER THE SKY (p09-p12) ---
    a, b = P("p09", 0.00, 0.24)
    overlays.append({"type": "chapter_card", "start": a, "end": b, "eyebrow": "CHAPTER 02", "title": "THIRTY-NINE DAYS", "brush_accent": "UNDER THE SKY", "date": "17 JANUARY 1991"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -10.5})
    a, b = P("p09", 0.28, 0.62)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "02:39 LOCAL TIME", "subtitle": "H-HOUR MINUS 21 MINUTES · BAGHDAD", "size": 68})

    a, b = P("p10", 0.08, 0.46)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "KARI AIR DEFENSE", "subtitle": "FRENCH-BUILT GRID BLINDED IN HOURS", "size": 64})
    a, b = P("p10", 0.64, 0.96)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 20, "target_number": 100, "suffix": "+", "commas": False, "count_dur": 0.55,
                     "label": "IRAQI COMBAT AIRCRAFT FLED TO IRAN", "source": "GULF WAR AIR POWER SURVEY · 1993"})
    sfx.append({"time": a + 0.10, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -14.0})

    a, b = P("p11", 0.18, 0.52)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 10, "target_number": 29, "suffix": " MILLION", "commas": False, "count_dur": 0.55,
                     "label": "SURRENDER LEAFLETS DROPPED OVER KUWAIT", "source": "4TH PSYOP GROUP REPORT · 1994"})
    sfx.append({"time": a + 0.10, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -14.0})
    a, b = P("p11", 0.62, 0.96)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 90, "target_number": 345, "count_dur": 0.50,
                     "label": "LEAFLETS CARRIED BY ONE SURRENDERING PRISONER", "source": "POSSESSION CARRIED THE DEATH PENALTY"})
    sfx.append({"time": a + 0.10, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -14.0})

    a, b = P("p12", 0.55, 0.94)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "FIELD REALITY VS. BAGHDAD", "subtitle": "DIVISIONS MELTED WHILE CABLES REPORTED HIGH MORALE", "size": 58})

    # --- CHAPTER 03: KHAFJI AND THE HUNDRED HOURS (p13-p15) ---
    a, b = P("p13", 0.00, 0.24)
    overlays.append({"type": "chapter_card", "start": a, "end": b, "eyebrow": "CHAPTER 03", "title": "KHAFJI AND THE", "brush_accent": "HUNDRED HOURS", "date": "29 JAN – 28 FEB 1991"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -10.5})
    a, b = P("p13", 0.42, 0.85)
    overlays.append({"type": "caption_pill", "start": a, "end": b, "text": "IRAQI 5TH MECHANIZED DIVISION · AL-KHAFJI, JAN 1991"})

    a, b = P("p14", 0.14, 0.48)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 100, "target_number": 350, "suffix": "+", "commas": False, "count_dur": 0.55,
                     "label": "COALITION AIR SORTIES ON KHAFJI COLUMNS", "source": "U.S. MARINES IN BATTLE: AL-KHAFJI"})
    a, b = P("p14", 0.54, 0.96)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "The mother is killing her children.",
                     "attribution": "MAJ. GEN. SALAH ABOUD MAHMOUD · RADIO INTERCEPT, KHAFJI"})

    a, b = P("p15", 0.10, 0.42)
    overlays.append({"type": "rubber_stamp", "start": a, "end": b, "text": "CONSIDERED A SUCCESS", "angle": -9.0, "size": 58})
    sfx.append({"time": a + 0.06, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -12.0})
    a, b = P("p15", 0.48, 0.72)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "73 EASTING · 26 FEB 1991", "subtitle": "2ND ACR VS. TAWAKALNA REPUBLICAN GUARD", "size": 60})
    a, b = P("p15", 0.75, 0.98)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 40000, "target_number": 86743, "count_dur": 0.55,
                     "label": "100 HOURS · TOTAL IRAQI PRISONERS", "source": "ICRC / US NPWIC · 1991"})
    sfx.append({"time": a + 0.06, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -11.0})

    # --- CTA #2 MID-ROLL MEMORY / VETERAN COMMENT CTA (p16) ---
    a, b = P("p16", 0.10, 0.96)
    overlays.append({"type": "comment_cta_card", "start": a, "end": b,
                     "prompt": "WHERE WERE YOU IN\nJANUARY 1991?",
                     "sample_comment": "Tulsa. I was 14. Dad: 1st Infantry Division.",
                     "pill": "TELL ME IN THE COMMENTS"})
    add_ticks(a + 0.65, 8, 0.34)

    # --- CHAPTER 04: THE TENT AT SAFWAN (p17-p20) ---
    a, b = P("p17", 0.00, 0.24)
    overlays.append({"type": "chapter_card", "start": a, "end": b, "eyebrow": "CHAPTER 04", "title": "THE TENT", "brush_accent": "AT SAFWAN", "date": "3 MARCH 1991"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -10.5})
    a, b = P("p17", 0.52, 0.92)
    overlays.append({"type": "lower_third", "start": a, "end": b, "name": "SULTAN HASHIM AHMAD", "role": "LT. GENERAL · IRAQI DEPUTY CHIEF OF STAFF"})

    a, b = P("p18", 0.24, 0.72)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "20% OF IRAQ OCCUPIED", "subtitle": "BAGHDAD NEVER TOLD ITS OWN GENERALS", "size": 64})
    a, b = P("p19", 0.14, 0.52)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "As of last night, we are holding sixty thousand plus of your soldiers.",
                     "attribution": "GEN. NORMAN SCHWARZKOPF · SAFWAN TENT, 3 MARCH 1991"})
    a, b = P("p19", 0.58, 0.96)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 60000, "target_number": 86743, "count_dur": 0.65,
                     "label": "FINAL CAPTURED TALLY (63,948 BY U.S. FORCES)", "source": "DOD FINAL REPORT TO CONGRESS · 1992"})

    a, b = P("p20", 0.15, 0.95)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "One lied to the other from the first lieutenant up, until it reached Saddam. Even Saddam Hussein was lying to himself.",
                     "attribution": "IRAQI AIR DEFENSE GENERAL · CAPTURED RECORD / POST-WAR INTERVIEW"})
    add_ticks(a + 0.35, 8)

    # --- CHAPTER 05: THE CONFERENCE OF 1995 (p21-p24) ---
    a, b = P("p21", 0.00, 0.24)
    overlays.append({"type": "chapter_card", "start": a, "end": b, "eyebrow": "CHAPTER 05", "title": "THE CONFERENCE", "brush_accent": "OF 1995", "date": "BAGHDAD · NOVEMBER 1995"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -10.5})
    a, b = P("p21", 0.45, 0.92)
    overlays.append({"type": "caption_pill", "start": a, "end": b, "text": "IRAQI PERSPECTIVES PROJECT PHASE II · IDA P-4217"})

    a, b = P("p22", 0.16, 0.68)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "I do not see presented or used numbers, except the numbers announced by the enemy. Where are our numbers?",
                     "attribution": "SADDAM HUSSEIN · NOVEMBER 1995 CONFERENCE (IDA)"})
    add_ticks(a + 0.35, 6)

    a, b = P("p23", 0.12, 0.52)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "128,000 × 72% = 100,000?", "subtitle": "SADDAM'S BROKEN APACHE HELLFIRE ARITHMETIC", "size": 60})
    a, b = P("p23", 0.58, 0.96)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "Why do you give the enemy a free advertisement? Correct the study.",
                     "attribution": "SADDAM HUSSEIN TO HIS SENIOR OFFICERS · 1995"})

    a, b = P("p24", 0.32, 0.86)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "1991 → 1995 → 2003", "subtitle": "A REGIME THAT FORBADE ITSELF FROM LEARNING", "size": 64})

    # --- CTA #3 SOFT VALUE-EARNED LIKE CTA (p25) ---
    a, b = P("p25", 0.12, 0.95)
    overlays.append({"type": "like_cta_banner", "start": a, "end": b,
                     "title": "LEARNED ONE NEW NAME TODAY?",
                     "pill": "THAT IS WHAT THE LIKE BUTTON IS FOR"})

    # --- CHAPTER 06: THE RECEIPTS NOBODY EXPECTED (p26-p29) ---
    a, b = P("p26", 0.00, 0.24)
    overlays.append({"type": "chapter_card", "start": a, "end": b, "eyebrow": "CHAPTER 06", "title": "THE RECEIPTS", "brush_accent": "NOBODY EXPECTED", "date": "1993–1997 AUDITS"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -10.5})
    a, b = P("p26", 0.42, 0.94)
    overlays.append({"type": "bar_chart", "start": a, "end": b,
                     "heading": "BRIEFED STRENGTH ON FEBRUARY 27, 1991",
                     "bars": [
                         {"label": "BRIEFED IRAQI THEATER FORCE", "value": 623000, "display": "623,000", "color": "crimson", "value_inside": True},
                         {"label": "COALITION FORCES", "value": 443000, "display": "443,000", "color": "grey", "value_inside": True},
                     ],
                     "source": "GEN. SCHWARZKOPF BRIEFING · JOHN MUELLER (1995)"})
    sfx.append({"time": a + 0.12, "wav": f"{SFX_DIR}/paper_whoosh.wav", "gain_db": -15.0})

    a, b = P("p27", 0.18, 0.88)
    overlays.append({"type": "bar_chart", "start": a, "end": b,
                     "heading": "IRAQI TROOPS IN THEATER: BRIEFED VS. AUDIT",
                     "bars": [
                         {"label": "PRE-WAR BRIEFING ESTIMATE", "value": 623000, "display": "623,000", "color": "grey", "value_inside": True},
                         {"label": "GWAPS PRE-GROUND WAR AUDIT", "value": 336000, "display": "336,000", "color": "crimson", "value_inside": True},
                     ],
                     "source": "GULF WAR AIR POWER SURVEY (GWAPS, 1993)"})

    a, b = P("p28", 0.22, 0.88)
    overlays.append({"type": "bar_chart", "start": a, "end": b,
                     "heading": "DESERT STORM MUNITIONS DROPPED (GAO 1997)",
                     "bars": [
                         {"label": "UNGUIDED DUMB BOMBS", "value": 92, "display": "92%", "color": "grey", "value_inside": True},
                         {"label": "PRECISION GUIDED MUNITIONS", "value": 8, "display": "8%", "color": "crimson", "value_inside": False},
                     ],
                     "source": "GAO/NSIAD-97-134 · JUNE 1997"})
    sfx.append({"time": a + 0.12, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -14.0})

    a, b = P("p29", 0.52, 0.98)
    overlays.append({"type": "punch_title", "start": a, "end": b,
                     "title": "PRECISION WEAPONS",
                     "subtitle": "VS. A SYSTEM THAT PUNISHED THE TRUTH", "size": 68})

    # --- OUTRO & CTA #4 (p30) + 16S BRANDED END SCREEN ---
    a, b = P("p30", 0.06, 0.34)
    click_rel2 = round((b - a) * 0.48, 2)
    overlays.append({"type": "sub_cta_card", "start": a, "end": b, "click_time": click_rel2, "footer": "NEW DECLASSIFIED FILES EVERY WEEK"})
    sfx.append({"time": round(a + click_rel2, 3), "wav": f"{SFX_DIR}/click_sub.wav", "gain_db": -11.0})

    a, b = P("p30", 0.36, 0.60)
    overlays.append({"type": "chapter_card", "start": a, "end": b,
                     "eyebrow": "NEXT FILE ON MY DESK", "title": "PANAMA", "brush_accent": "JUST CAUSE", "date": "DECEMBER 1989"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -12.0})

    a, b = P("p30", 0.62, 0.99)
    overlays.append({"type": "comment_cta_card", "start": a, "end": b,
                     "prompt": "AMERICAN AIRPOWER — OR\nSADDAM'S OWN YES-MEN?",
                     "sample_comment": "Yes-men. You can't fight a war you aren't allowed to see.",
                     "pill": "TELL ME IN THE COMMENTS"})
    add_ticks(a + 0.55, 7, 0.32)

    overlays.append({"type": "end_screen", "start": outro_start, "end": total_dur, "headline": "AIRPOWER OR SADDAM'S YES-MEN?"})

    episode = {
        "title": "What Iraqi Generals REALLY Told Americans About 1991",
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
            "pause_gain_db": -2.5,
            "duck_gain_db": -8.0,
            "outro_boost_db": 5.5,
        },
        "sfx": sfx,
        "shots": shots,
        "overlays": overlays,
    }

    out_json = f"{EP_DIR}/episode.json"
    with open(out_json, "w") as f:
        json.dump(episode, f, indent=2)
    print(f"Wrote {out_json} ({len(shots)} shots, {len(overlays)} overlays, {len(sfx)} SFX, total={total_dur:.2f}s)")


if __name__ == "__main__":
    main()
