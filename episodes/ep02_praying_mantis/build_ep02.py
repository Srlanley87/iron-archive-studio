#!/usr/bin/env python3
"""Build audio-anchored `episode.json` for 18-20 min Episode #02:
'What Iranian Admirals REALLY Saw When America Sank Their Fleet' (Operation Praying Mantis, 1988)

44 cohesive spoken paragraphs (p01-p44) -> ~215 graded archival shots,
8 Chapter Cards, zero minute-1 subscribe drop-off, mid-roll & late value-earned CTAs,
Quote Cards, Stat Counters, Bar Charts, Rubber Stamps, provenance tags, and clean End Screen.
"""
import json
import os
import subprocess
import numpy as np

SR = 48000
EP_DIR = "/home/antigravity/doc-studio/episodes/ep02_praying_mantis"
VO_DIR = f"{EP_DIR}/vo"
CLIPS_CAT = f"{EP_DIR}/clips/clips_catalog_clean.json"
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
    def __init__(self, catalog_path: str):
        with open(catalog_path) as f:
            cat = json.load(f)
        self.all_vids = cat["video_clips"]
        self.photos = cat["photos"]
        self.buckets = {"ship": [], "carrier": [], "combat": [], "platform": [], "radar": [], "air": [], "briefing": [], "any": []}
        for c in self.all_vids:
            self.buckets["any"].append(c)
            cat_k = c.get("category", "any")
            if cat_k in self.buckets:
                self.buckets[cat_k].append(c)
        self.idx = {k: 0 for k in self.buckets}
        self.photo_idx = 0
        self.use_count = {}
        self.last_path = None

    def next_clip(self, cat: str = "any", prefer: str = None):
        if prefer:
            for c in self.all_vids:
                if prefer in c["filename"]:
                    cnt = self.use_count.get(c["path"], 0)
                    self.use_count[c["path"]] = cnt + 1
                    self.last_path = c["path"]
                    return c, (cnt * 2.3) % 5.0
            for ph in self.photos:
                if prefer in ph["filename"]:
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
                return c, (cnt * 2.4) % 5.0
        return pool[0], 0.5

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


def fmt_ts(sec: float) -> str:
    m = int(sec // 60)
    s = int(round(sec % 60))
    if s == 60:
        m += 1
        s = 0
    return f"{m:02d}:{s:02d}"


def main():
    with open(f"{EP_DIR}/narration_paragraphs.json") as f:
        paras = json.load(f)["segments"]

    pool = ClipPool(CLIPS_CAT)

    # Pause & speed mapping (1.00x body for zero metallic distortion; 1.05x brisk on CTAs)
    chapter_starts = {
        "p04": ("CHAPTER 01", "THE TWO", "NAVIES", "1979 – 1987"),
        "p09": ("CHAPTER 02", "THE MINE THAT", "CRACKED A KEEL", "14 APRIL 1988"),
        "p14": ("CHAPTER 03", "MEASURED", "RESPONSE", "18 APRIL 1988 · 08:00"),
        "p19": ("CHAPTER 04", "THE FIRST", "MISSILE DUEL", "18 APRIL 1988 · 12:15"),
        "p26": ("CHAPTER 05", "SAHAND & THE BOMB", "DOWN THE STACK", "18 APRIL 1988 · 15:00"),
        "p32": ("CHAPTER 06", "WHAT WASHINGTON", "KEPT QUIET", "SILKWORMS · COBRA · FLIGHT 655"),
        "p38": ("CHAPTER 07", "THE HAGUE", "FILE", "ICJ OIL PLATFORMS · 1992–2003"),
        "p41": ("CHAPTER 08", "THE NAVY", "1988 INVENTED", "ASYMMETRIC SEA DENIAL"),
    }
    cta_ids = {"p25", "p37", "p44"}

    lead_in = 0.25
    end_tail = 16.0
    cursor = lead_in
    ptimes = {}
    vo_segments = []

    for p in paras:
        pid = p["id"]
        wav = f"{VO_DIR}/{pid}.wav"
        speed = 1.05 if pid in cta_ids else 1.0
        # p03 gets a crisp 2.6s pause for the IRON DOSSIER logo bumper (NO minute-1 subscribe card!)
        if pid == "p03":
            pause = 2.65
        elif pid in {"p08", "p13", "p18", "p24", "p31", "p36", "p40", "p43"}:
            pause = 0.55
        elif pid in cta_ids:
            pause = 0.45
        else:
            pause = 0.28
        dur = measure_trimmed_dur(wav, speed)
        ptimes[pid] = {"start": round(cursor, 3), "end": round(cursor + dur, 3), "dur": round(dur, 3), "pause": pause}
        vo_segments.append({"id": pid, "wav": wav, "speed": speed, "pause_after": pause})
        cursor += dur + pause

    outro_start = round(cursor, 3)
    total_dur = round(cursor + end_tail, 3)
    print(f"Episode #02 Total Duration: {total_dur:.2f}s ({total_dur/60:.2f} min)")

    # Print exact clickable chapter timestamps & save vo_timeline.json
    chapters_ts = {"00:00": "Hook — Eight Hours in the Persian Gulf"}
    for pid, (ey, t1, t2, dt) in chapter_starts.items():
        ts = fmt_ts(ptimes[pid]["start"])
        chapters_ts[ts] = f"{t1.title()} {t2.title()}"
    chapters_ts[fmt_ts(ptimes["p44"]["start"])] = "The File & Final Verdict"
    with open(f"{EP_DIR}/vo_timeline.json", "w") as f:
        json.dump({"total_dur": total_dur, "outro_start": outro_start, "chapters": chapters_ts, "paragraphs": ptimes}, f, indent=2)
    print("Chapters:", json.dumps(chapters_ts, indent=2))

    # Themed archival shot plan for every single paragraph (5 shots in hook, 4-5 in body)
    themes = {
        "p01": [("ship", "clip_pm_08_frigate_haze"), ("ship", "clip_n88_01"), ("photo", "photo_05"), ("platform", "clip_pm_03_platform_smoke"), ("combat", "clip_pm_09_splashes_battle")],
        "p02": [("combat", "clip_n88_02"), ("photo", "photo_07"), ("photo", "photo_05"), ("photo", "photo_06"), ("carrier", "clip_pm_07_a6_catapult")],
        "p03": [("briefing", "clip_pm_04_cno_brief"), ("radar", "clip_n88_04"), ("briefing", "clip_20_pentagon"), ("ship", "clip_pm_01_ship_gulf"), ("platform", "clip_36_kuwait_oil")],
        # Ch 1: The Two Navies
        "p04": [("ship", "clip_pm_01_ship_gulf"), ("photo", "photo_06"), ("air", "clip_gulf_01"), ("ship", "clip_n88_06"), ("carrier", "clip_ent_01")],
        "p05": [("ship", "clip_pm_08_frigate_haze"), ("ship", "clip_n88_10"), ("photo", "photo_01"), ("combat", "clip_pm_09_splashes_battle")],
        "p06": [("platform", "clip_36_kuwait_oil"), ("photo", "photo_13"), ("air", "clip_21_night_sortie"), ("ship", "clip_pm_02_horizon")],
        "p07": [("ship", "clip_n88_01"), ("photo", "photo_11"), ("briefing", "clip_20_pentagon"), ("photo", "photo_08")],
        "p08": [("photo", "photo_17_stark_damage"), ("ship", "clip_pm_06_deck_view"), ("photo", "photo_10"), ("photo", "photo_12")],
        # Ch 2: The Mine That Cracked a Keel
        "p09": [("ship", "clip_pm_02_horizon"), ("photo", "photo_18_iran_ajr"), ("radar", "clip_n88_04"), ("ship", "clip_n88_06")],
        "p10": [("carrier", "clip_n88_12"), ("combat", "clip_n88_05"), ("photo", "photo_18_iran_ajr"), ("briefing", "clip_pm_04_cno_brief")],
        "p11": [("photo", "photo_13"), ("combat", "clip_n88_02"), ("platform", "clip_pm_03_platform_smoke"), ("ship", "clip_pm_01_ship_gulf")],
        "p12": [("ship", "clip_n88_10"), ("ship", "clip_pm_06_deck_view"), ("photo", "photo_15_roberts_hole"), ("combat", "clip_pm_09_splashes_battle")],
        "p13": [("photo", "photo_15_roberts_hole"), ("ship", "clip_ent_04"), ("photo", "photo_18_iran_ajr"), ("briefing", "clip_20_pentagon")],
        # Ch 3: Measured Response 08:00
        "p14": [("briefing", "clip_20_pentagon"), ("photo", "photo_07"), ("photo", "photo_06"), ("ship", "clip_n88_01")],
        "p15": [("photo", "photo_53"), ("carrier", "clip_ent_01"), ("ship", "clip_n88_01"), ("radar", "clip_n88_04")],
        "p16": [("ship", "clip_pm_01_ship_gulf"), ("photo", "photo_01"), ("ship", "clip_n88_06"), ("platform", "clip_pm_03_platform_smoke")],
        "p17": [("combat", "clip_n88_02"), ("photo", "photo_07"), ("platform", "clip_pm_03_platform_smoke"), ("combat", "clip_n88_05"), ("photo", "photo_01")],
        "p18": [("platform", "clip_36_kuwait_oil"), ("ship", "clip_pm_02_horizon"), ("combat", "clip_pm_09_splashes_battle"), ("radar", "clip_40_radar")],
        # Ch 4: First Missile Duel
        "p19": [("carrier", "clip_pm_07_a6_catapult"), ("photo", "photo_02"), ("photo", "photo_03"), ("combat", "clip_pm_09_splashes_battle")],
        "p20": [("ship", "clip_pm_08_frigate_haze"), ("ship", "clip_n88_01"), ("radar", "clip_n88_04"), ("ship", "clip_pm_06_deck_view")],
        "p21": [("ship", "clip_n88_06"), ("radar", "clip_n88_04"), ("combat", "clip_05_flir"), ("ship", "clip_n88_10")],
        "p22": [("radar", "clip_15_patriot_radar"), ("combat", "clip_n88_02"), ("combat", "clip_pm_09_splashes_battle"), ("radar", "clip_n88_04")],
        "p23": [("combat", "clip_pm_09_splashes_battle"), ("combat", "clip_n88_02"), ("platform", "clip_36_kuwait_oil"), ("ship", "clip_pm_02_horizon")],
        "p24": [("radar", "clip_17_awacs"), ("air", "clip_gulf_01"), ("radar", "clip_15_patriot_radar"), ("air", "clip_37_strike")],
        # Mid-roll Engagement Beat (p25)
        "p25": [("ship", "clip_n88_01"), ("photo", "photo_11"), ("carrier", "clip_pm_07_a6_catapult")],
        # Ch 5: Sahand & Sabalan
        "p26": [("ship", "clip_pm_08_frigate_haze"), ("photo", "photo_06"), ("ship", "clip_pm_01_ship_gulf"), ("carrier", "clip_ent_01")],
        "p27": [("photo", "photo_04"), ("carrier", "clip_pm_07_a6_catapult"), ("photo", "photo_02"), ("air", "clip_23_bomb_loading")],
        "p28": [("photo", "photo_05"), ("combat", "clip_05_flir"), ("combat", "clip_pm_09_splashes_battle"), ("photo", "photo_05"), ("platform", "clip_36_kuwait_oil")],
        "p29": [("radar", "clip_17_awacs"), ("photo", "photo_06"), ("air", "clip_21_night_sortie"), ("photo", "photo_02")],
        "p30": [("photo", "photo_03"), ("combat", "clip_05_flir"), ("combat", "clip_pm_09_splashes_battle"), ("photo", "photo_06")],
        "p31": [("air", "clip_37_strike"), ("briefing", "clip_pm_05_admiral_brief"), ("briefing", "clip_20_pentagon"), ("ship", "clip_pm_08_frigate_haze")],
        # Ch 6: What Washington Kept Quiet
        "p32": [("radar", "clip_40_radar"), ("radar", "clip_n88_04"), ("combat", "clip_n88_02"), ("ship", "clip_n88_06")],
        "p33": [("briefing", "clip_pm_04_cno_brief"), ("briefing", "clip_20_pentagon"), ("radar", "clip_15_patriot_radar"), ("ship", "clip_pm_02_horizon")],
        "p34": [("radar", "clip_n88_04"), ("ship", "clip_pm_06_deck_view"), ("ship", "clip_n88_10"), ("radar", "clip_17_awacs")],
        "p35": [("carrier", "clip_n88_12"), ("ship", "clip_pm_02_horizon"), ("ship", "clip_ent_04"), ("photo", "photo_09")],
        "p36": [("photo", "photo_15_roberts_hole"), ("photo", "photo_21_vincennes_cg49"), ("radar", "clip_n88_04"), ("air", "clip_21_night_sortie")],
        # Late Soft Like Beat (p37)
        "p37": [("briefing", "clip_pm_05_admiral_brief"), ("ship", "clip_n88_01"), ("photo", "photo_53")],
        # Ch 7: The Hague File
        "p38": [("briefing", "clip_20_pentagon"), ("briefing", "clip_pm_04_cno_brief"), ("platform", "clip_36_kuwait_oil"), ("ship", "clip_pm_01_ship_gulf")],
        "p39": [("photo", "photo_07"), ("photo", "photo_01"), ("photo", "photo_18_iran_ajr"), ("photo", "photo_15_roberts_hole")],
        "p40": [("briefing", "clip_pm_05_admiral_brief"), ("photo", "photo_05"), ("platform", "clip_pm_03_platform_smoke"), ("ship", "clip_pm_02_horizon")],
        # Ch 8: The Navy 1988 Invented
        "p41": [("photo", "photo_53"), ("carrier", "clip_pm_07_a6_catapult"), ("photo", "photo_05"), ("ship", "clip_pm_08_frigate_haze")],
        "p42": [("photo", "photo_15_roberts_hole"), ("photo", "photo_18_iran_ajr"), ("photo", "photo_05"), ("photo", "photo_02")],
        "p43": [("ship", "clip_pm_02_horizon"), ("radar", "clip_40_radar"), ("combat", "clip_pm_09_splashes_battle"), ("platform", "clip_36_kuwait_oil")],
        # Outro (p44)
        "p44": [("photo", "photo_05"), ("ship", "clip_n88_01"), ("carrier", "clip_ent_01"), ("platform", "clip_pm_03_platform_smoke")],
    }

    fade_black_starts = set(chapter_starts.keys()) | {"p25", "p37", "p44"}
    shots, overlays, sfx = [], [], []

    def add_ticks(t_start: float, count: int = 6, step: float = 0.34):
        for k in range(count):
            sfx.append({"time": round(t_start + k * step, 3), "wav": f"{SFX_DIR}/type_tick.wav", "gain_db": -22.5})

    prev_end = 0.0
    for p in paras:
        pid = p["id"]
        pt = ptimes[pid]
        seg_start = prev_end
        seg_end = round(pt["end"] + 0.15, 3) if pid == "p03" else round(pt["end"] + pt["pause"], 3)

        tlist = themes.get(pid, [("ship", None)] * 4)
        n_shots = len(tlist)
        step = max(1.0, seg_end - seg_start) / n_shots

        for j, (cat, pref) in enumerate(tlist):
            st = round(seg_start + j * step, 3)
            en = round(seg_start + (j + 1) * step, 3) if j < n_shots - 1 else seg_end
            item, tr_s = pool.next_photo(pref) if cat == "photo" else pool.next_clip(cat, pref)
            is_fb = (j == 0 and pid in fade_black_starts)
            shots.append({
                "clip_path": item["path"], "start": st, "end": en, "dur": round(en - st, 3),
                "trim_start": tr_s, "transition": "fade_black" if is_fb else "dissolve",
                "transition_dur": 0.36 if is_fb else 0.24,
            })
            if j % 2 == 0 and pid not in cta_ids:
                overlays.append({"type": "provenance_tag", "start": round(st + 0.15, 3), "end": round(en - 0.15, 3),
                                 "text": item.get("provenance", "U.S. NAVY ARCHIVE, 1988")})

        prev_end = seg_end

        # Brisk 2.5s IRON DOSSIER logo sting right after Cold Open (NO early subscribe interruption!)
        if pid == "p03":
            b_start = seg_end
            b_end = round(pt["end"] + pt["pause"], 3)
            item, tr_s = pool.next_clip("carrier", "clip_pm_07_a6_catapult")
            shots.append({"clip_path": item["path"], "start": b_start, "end": b_end, "dur": round(b_end - b_start, 3),
                          "trim_start": tr_s, "transition": "fade_black", "transition_dur": 0.32})
            overlays.append({"type": "logo_bumper", "start": b_start, "end": b_end, "subtitle": "POST-VIETNAM DECLASSIFIED ARCHIVE"})
            sfx.append({"time": round(b_start + 0.08, 3), "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -10.5})
            prev_end = b_end

    # Clean 16s Branded End Screen shot
    item, tr_s = pool.next_clip("ship", "clip_n88_01")
    shots.append({"clip_path": item["path"], "start": prev_end, "end": total_dur, "dur": round(total_dur - prev_end, 3),
                  "trim_start": tr_s, "transition": "fade_black", "transition_dur": 0.40})

    def P(pid, f0, f1):
        pt = ptimes[pid]
        return round(pt["start"] + pt["dur"] * f0, 3), round(pt["start"] + pt["dur"] * f1, 3)

    # === CHAPTER CARDS (all 8) ===
    for pid, (ey, t1, t2, dt) in chapter_starts.items():
        a, b = P(pid, 0.00, 0.22)
        overlays.append({"type": "chapter_card", "start": a, "end": b, "eyebrow": ey, "title": t1, "brush_accent": t2, "date": dt})
        sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -10.5})

    # === HOOK OVERLAYS (p01-p03) ===
    a, b = P("p01", 0.02, 0.30)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "STRAIT OF HORMUZ · 15:00", "subtitle": "18 APRIL 1988 · FRIGATE IRIS SAHAND DEPARTS PORT", "size": 62})
    a, b = P("p01", 0.34, 0.68)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 5, "target_number": 27, "commas": False, "count_dur": 0.55,
                     "label": "U.S. NAVY WARSHIPS DEPLOYED IN THE PERSIAN GULF", "source": "NHHC H-GRAM 018-1 · OPERATION PRAYING MANTIS"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -13.5})

    a, b = P("p02", 0.52, 0.96)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "8 HOURS · HALF A FLEET", "subtitle": "LARGEST U.S. NAVY SURFACE BATTLE SINCE WORLD WAR II", "size": 64})
    a, b = P("p03", 0.55, 0.98)
    overlays.append({"type": "caption_pill", "start": a, "end": b, "text": "SOURCES: NHHC H-GRAM 018-1 · ICJ OIL PLATFORMS (2003)"})

    # === CH 1 OVERLAYS ===
    a, b = P("p05", 0.35, 0.85)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "IRIN VS. IRGC NAVY", "subtitle": "TWO RIVAL NAVIES · ZERO SHARED COMMAND NET", "size": 60})
    a, b = P("p06", 0.45, 0.96)
    overlays.append({"type": "bar_chart", "start": a, "end": b,
                     "heading": "PERSIAN GULF TANKER WAR ATTACKS (THROUGH 1987)",
                     "bars": [
                         {"label": "IRAQI AIR STRIKES ON SHIPPING", "value": 283, "display": "283 SHIPS", "color": "grey", "value_inside": True},
                         {"label": "IRANIAN ATTACKS ON SHIPPING", "value": 168, "display": "168 SHIPS", "color": "crimson", "value_inside": True},
                     ],
                     "source": "NAVAL HISTORY & HERITAGE COMMAND · H-GRAM 018-1"})
    sfx.append({"time": a + 0.10, "wav": f"{SFX_DIR}/paper_whoosh.wav", "gain_db": -15.0})
    a, b = P("p08", 0.32, 0.64)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 0, "target_number": 37, "commas": False, "count_dur": 0.55,
                     "label": "U.S. SAILORS KILLED ABOARD USS STARK (17 MAY 1987)", "source": "NHHC · IRAQI MIRAGE F-1 EXOCET STRIKE"})
    a, b = P("p08", 0.68, 0.98)
    overlays.append({"type": "caption_pill", "start": a, "end": b, "text": "24 JULY 1987 · SUPERTANKER BRIDGETON STRIKES IRANIAN MINE"})

    # === CH 2 OVERLAYS ===
    a, b = P("p09", 0.30, 0.62)
    overlays.append({"type": "rubber_stamp", "start": a, "end": b, "text": "CAUGHT RED-HANDED", "angle": -8.0, "size": 62})
    sfx.append({"time": a + 0.06, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -12.0})
    a, b = P("p10", 0.52, 0.98)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "That's the biggest load of groceries I've ever seen.",
                     "attribution": "SECDEF CASPAR WEINBERGER · AFTER IRAN AJR CAPTURE (SEP 1987)"})
    add_ticks(a + 0.30, 5)
    a, b = P("p12", 0.28, 0.62)
    overlays.append({"type": "lower_third", "start": a, "end": b, "name": "CAPT. PAUL RINN", "role": "COMMANDING OFFICER · USS SAMUEL B. ROBERTS (FFG-58)"})
    a, b = P("p13", 0.12, 0.50)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 1, "target_number": 15, "suffix": " FT HOLE", "commas": False, "count_dur": 0.50,
                     "label": "KEEL CRACKED · GAS TURBINES SHEARED · ZERO SAILORS LOST", "source": "USS SAMUEL B. ROBERTS · 14 APRIL 1988"})
    a, b = P("p13", 0.62, 0.98)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "MATCHING SERIAL NUMBERS", "subtitle": "LINKED DIRECTLY TO MINES SEIZED ON IRAN AJR", "size": 60})

    # === CH 3 OVERLAYS ===
    a, b = P("p14", 0.52, 0.92)
    overlays.append({"type": "lower_third", "start": a, "end": b, "name": "IRIS SABALAN · 'CAPTAIN NASTY'", "role": "CMDR. ABDOLLAH MANAVI · TARGETED BY PENTAGON"})
    a, b = P("p16", 0.34, 0.78)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "You have five minutes to abandon the platform.",
                     "attribution": "USS MERRILL (DD-976) · VHF WARNING TO SASSAN, 07:55 LOCAL"})
    a, b = P("p17", 0.55, 0.95)
    overlays.append({"type": "caption_pill", "start": a, "end": b, "text": "SASSAN & SIRRI PLATFORMS DESTROYED · 08:04 – 09:30"})

    # === CH 4 OVERLAYS ===
    a, b = P("p19", 0.32, 0.76)
    overlays.append({"type": "caption_pill", "start": a, "end": b, "text": "VA-95 A-6E INTRUDERS (USS ENTERPRISE) VS. IRGC BOGHAMMARS"})
    a, b = P("p21", 0.08, 0.38)
    overlays.append({"type": "lower_third", "start": a, "end": b, "name": "CAPT. DAVE CHANDLER", "role": "SURFACE ACTION GROUP CHARLIE · USS WAINWRIGHT (CG-28)"})
    a, b = P("p21", 0.42, 0.86)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "Stop your engines, abandon ship, I intend to sink you.",
                     "attribution": "USS WAINWRIGHT TO IRIS JOSHAN · 18 APRIL 1988 (NHHC)"})
    add_ticks(a + 0.30, 5)
    a, b = P("p22", 0.48, 0.96)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "5 STANDARD MISSILES · 5 HITS", "subtitle": "FIRST SHIP-TO-SHIP MISSILE DUEL IN U.S. NAVY HISTORY", "size": 58})
    a, b = P("p23", 0.65, 0.98)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 0, "target_number": 11, "commas": False, "count_dur": 0.45,
                     "label": "IRANIAN SAILORS LOST ABOARD IRIS JOSHAN", "source": "NHHC · SUNK BY SAG CHARLIE"})

    # === MID-ROLL ENGAGEMENT BEAT (p25, ~10:00 — AFTER 4 ACTION PAYOFFS!) ===
    a, b = P("p25", 0.06, 0.56)
    overlays.append({"type": "comment_cta_card", "start": a, "end": b,
                     "prompt": "SERVED IN THE PERSIAN GULF\nIN 1988 OR 1991?",
                     "sample_comment": "USS Wainwright CG-28. Still remember the chaff clouds.",
                     "pill": "DROP YOUR SHIP OR UNIT BELOW"})
    add_ticks(a + 0.50, 6, 0.32)
    a, b = P("p25", 0.58, 0.98)
    click_m = round((b - a) * 0.48, 2)
    overlays.append({"type": "sub_cta_card", "start": a, "end": b, "click_time": click_m, "footer": "PRIMARY-RECORD MILITARY DOCUMENTARIES"})
    sfx.append({"time": round(a + click_m, 3), "wav": f"{SFX_DIR}/click_sub.wav", "gain_db": -11.0})

    # === CH 5 OVERLAYS ===
    a, b = P("p28", 0.48, 0.96)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 0, "target_number": 45, "commas": False, "count_dur": 0.55,
                     "label": "IRANIAN SAILORS KILLED ABOARD FRIGATE SAHAND", "source": "LARGEST WARSHIP SUNK BY U.S. NAVY SINCE 1945"})
    sfx.append({"time": a + 0.08, "wav": f"{SFX_DIR}/sub_boom.wav", "gain_db": -11.0})
    a, b = P("p29", 0.30, 0.68)
    overlays.append({"type": "lower_third", "start": a, "end": b, "name": "LT. CMDR. JAMES ENGLER", "role": "A-6E INTRUDER PILOT · VA-95 GREEN LIZARDS (USS ENTERPRISE)"})
    a, b = P("p30", 0.45, 0.92)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "1 × 500-LB MK-82 LGB", "subtitle": "DIRECT HIT INTO IRIS SABALAN'S ENGINEERING SPACE", "size": 60})
    a, b = P("p31", 0.32, 0.66)
    overlays.append({"type": "rubber_stamp", "start": a, "end": b, "text": "HOLD FIRE", "angle": -9.0, "size": 76})
    sfx.append({"time": a + 0.06, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -12.0})

    # === CH 6 OVERLAYS ===
    a, b = P("p33", 0.16, 0.54)
    overlays.append({"type": "rubber_stamp", "start": a, "end": b, "text": "DENIED BY PENTAGON", "angle": -8.0, "size": 60})
    sfx.append({"time": a + 0.06, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -12.0})
    a, b = P("p34", 0.36, 0.85)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "SOVIET DESTROYER MISIDENTIFIED", "subtitle": "CAUGHT SECONDS BEFORE ENGAGEMENT (NHHC H-GRAM 018-1)", "size": 54})
    a, b = P("p35", 0.28, 0.68)
    overlays.append({"type": "lower_third", "start": a, "end": b, "name": "CAPTS. STEPHEN LESLIE & KENNETH HILL", "role": "USMC AH-1T SEA COBRA · LOST OFF ABU MUSA, 18 APR 1988"})
    a, b = P("p36", 0.54, 0.98)
    overlays.append({"type": "stat_counter", "start": a, "end": b, "start_number": 50, "target_number": 290, "commas": False, "count_dur": 0.60,
                     "label": "CIVILIANS KILLED · IRAN AIR FLIGHT 655 (3 JULY 1988)", "source": "USS VINCENNES (CG-49) · 11 WEEKS LATER"})

    # === LATE SOFT LIKE BEAT (p37) ===
    a, b = P("p37", 0.10, 0.95)
    overlays.append({"type": "like_cta_banner", "start": a, "end": b,
                     "title": "WANT PRIMARY RECORDS OVER MYTH?",
                     "pill": "HIT LIKE TO SIGNAL THE ALGORITHM"})

    # === CH 7 OVERLAYS (THE HAGUE FILE) ===
    a, b = P("p38", 0.34, 0.78)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "Meet as scheduled rather than burn the only bridge between our countries.",
                     "attribution": "DR. EFTHEKAR JAROMI · IRANIAN FOREIGN MINISTRY (APRIL 1988)"})
    add_ticks(a + 0.30, 5)
    a, b = P("p40", 0.44, 0.96)
    overlays.append({"type": "quote_card", "start": a, "end": b,
                     "quote": "Operation Praying Mantis cannot be justified as a proportionate measure of self-defense.",
                     "attribution": "INTERNATIONAL COURT OF JUSTICE · OIL PLATFORMS JUDGMENT (6 NOV 2003)"})
    add_ticks(a + 0.30, 6)

    # === CH 8 OVERLAYS (THE ASYMMETRIC TWIST) ===
    a, b = P("p42", 0.14, 0.88)
    overlays.append({"type": "bar_chart", "start": a, "end": b,
                     "heading": "THE ASYMMETRIC LEDGER OF APRIL 1988",
                     "bars": [
                         {"label": "USS SAMUEL B. ROBERTS REPAIR COST", "value": 90000, "display": "$90,000,000", "color": "crimson", "value_inside": True},
                         {"label": "SOVIET-DESIGN M-08 CONTACT MINE", "value": 1500, "display": "$1,500", "color": "grey", "value_inside": False},
                     ],
                     "source": "U.S. NAVY REPAIR AUDIT · 13 MONTHS OUT OF SERVICE"})
    sfx.append({"time": a + 0.10, "wav": f"{SFX_DIR}/stat_hit.wav", "gain_db": -13.5})
    a, b = P("p43", 0.42, 0.92)
    overlays.append({"type": "punch_title", "start": a, "end": b, "title": "21 MILES WIDE", "subtitle": "STRAIT OF HORMUZ · IRGC ASYMMETRIC SEA DENIAL DOCTRINE", "size": 64})

    # === OUTRO (p44) + CLEAN 16S END SCREEN (NO HARDCODED UNVETTED NEXT FILE!) ===
    a, b = P("p44", 0.46, 0.72)
    click_o = round((b - a) * 0.45, 2)
    overlays.append({"type": "sub_cta_card", "start": a, "end": b, "click_time": click_o, "footer": "NEW DECLASSIFIED FILES EVERY WEEK"})
    sfx.append({"time": round(a + click_o, 3), "wav": f"{SFX_DIR}/click_sub.wav", "gain_db": -11.0})
    a, b = P("p44", 0.74, 0.99)
    overlays.append({"type": "comment_cta_card", "start": a, "end": b,
                     "prompt": "DETERRED IRAN — OR BUILT\nITS ASYMMETRIC NAVY?",
                     "sample_comment": "Built it. A $1,500 mine changed naval warfare in the Gulf.",
                     "pill": "PICK A SIDE IN THE COMMENTS"})
    add_ticks(a + 0.45, 6, 0.30)

    overlays.append({"type": "end_screen", "start": outro_start, "end": total_dur, "headline": "DETERRED IRAN — OR BUILT ITS NEW NAVY?"})

    episode = {
        "title": "What Iranian Admirals REALLY Saw When America Sank Their Fleet",
        "channel_name": "IRON DOSSIER",
        "badge_path": "/home/antigravity/doc-studio/assets/iron_dossier_badge.png",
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
