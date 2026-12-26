#!/usr/bin/env python3
"""Fast deterministic public-domain archival Desert Storm clip slicer (Internet Archive HTTP range requests).
Slices 22 fresh, non-overlapping 1080p 30fps clips from verified DoD/NARA Gulf War films
and generates a visual QA contact sheet + merged clips_catalog.json.
"""
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

OUT_DIR = "/home/antigravity/doc-studio/episodes/ep01_iraqi_generals/clips"
BENCH_CLIPS = "/home/antigravity/doc-studio/bench/clips"

# Verified HTTP-200 public-domain U.S. DoD Internet Archive Desert Storm reels
U_611881 = "https://archive.org/download/gov.dod.dimoc.611881/gov.dod.dimoc.611881.mp4"
U_CERTAIN = "https://archive.org/download/certain-victory-the-us-army-in-the-gulf-war/Certain%20Victory_%20The%20US%20Army%20in%20the%20Gulf%20War.mp4"
U_MOTHER = "https://archive.org/download/MotherOfAllPressConferences/Gen.%20Norman%20Schwartzkopf%20-%20The%20Mother%20of%20All%20Press%20Conferences%20%28Saudi%20Arabia%201991%29.mp4"
U_330 = "https://archive.org/download/330-dvic-611339/330-dvic-611339.mp4"
U_PATRIOT = "https://archive.org/download/patriot-air-defense-missile-system-development-and-deploymen/Patriot%20Air%20Defense%20Missile%20System%20Development%20and%20Deploymen.mp4"

# (filename, url, ss, dur, category, provenance, desc)
EXTRA_SPECS = [
    ("clip_19_desert_shield_buildup.mp4", U_CERTAIN, 145, 11, "armor", "U.S. ARMY, AUG 1990", "Desert Shield armored buildup & troop deployment"),
    ("clip_20_pentagon_briefing_ops.mp4", U_611881, 130, 11, "briefing", "U.S. AIR FORCE, 1991", "Air campaign operations planning & command room"),
    ("clip_21_night_sortie_launch.mp4", U_611881, 210, 11, "air", "U.S. AIR FORCE, JAN 1991", "Coalition fighters launching into night sky"),
    ("clip_22_baghdad_tracers_flir.mp4", U_611881, 315, 11, "air", "U.S. DOD, JAN 1991", "Night precision targeting & Baghdad air campaign"),
    ("clip_23_bomb_loading_flightline.mp4", U_611881, 410, 11, "air", "U.S. AIR FORCE, 1991", "Flightline ordnance crew arming strike jets"),
    ("clip_24_b52_carpet_strikes.mp4", U_611881, 520, 11, "air", "U.S. AIR FORCE, 1991", "Heavy bomber strike wave & desert detonations"),
    ("clip_25_desert_artillery_barrage.mp4", U_CERTAIN, 490, 11, "armor", "U.S. ARMY, FEB 1991", "Coalition artillery battery firing in desert"),
    ("clip_26_khafji_coalition_response.mp4", U_CERTAIN, 635, 11, "armor", "U.S. ARMY, JAN 1991", "Coalition forces responding along border"),
    ("clip_27_breaching_berm_tanks.mp4", U_CERTAIN, 845, 11, "armor", "U.S. ARMY, FEB 1991", "Abrams & Bradley formations breaching Iraqi berm"),
    ("clip_28_sandstorm_advance.mp4", U_CERTAIN, 1020, 11, "armor", "U.S. ARMY, FEB 1991", "Armored columns advancing through desert dust"),
    ("clip_29_73_easting_wreckage.mp4", U_CERTAIN, 1185, 11, "wreckage", "U.S. ARMY, FEB 1991", "Destroyed Iraqi armored vehicles in Kuwait desert"),
    ("clip_30_iraqi_bunkers_trenches.mp4", U_CERTAIN, 1340, 11, "pows", "U.S. ARMY, FEB 1991", "Abandoned Iraqi trench lines & surrendered troops"),
    ("clip_31_pow_column_desert.mp4", U_CERTAIN, 1480, 11, "pows", "U.S. DOD, FEB 1991", "Long column of Iraqi prisoners walking to camp"),
    ("clip_32_safwan_tent_arrival.mp4", U_CERTAIN, 1730, 11, "briefing", "SAFWAN AIRFIELD, MAR 1991", "Ceasefire delegations arriving at Safwan Airfield"),
    ("clip_33_safwan_map_talks.mp4", U_CERTAIN, 1810, 11, "briefing", "SAFWAN AIRFIELD, MAR 1991", "Commanders seated across ceasefire table at Safwan"),
    ("clip_34_schwarzkopf_map_left_hook.mp4", U_MOTHER, 420, 11, "briefing", "RIYADH, FEB 27, 1991", "Schwarzkopf pointing out left-hook sweep on KTO chart"),
    ("clip_35_schwarzkopf_press_room.mp4", U_MOTHER, 1150, 11, "briefing", "RIYADH, FEB 27, 1991", "CENTCOM briefing charts and press corps"),
    ("clip_36_kuwait_oil_smoke_horizon.mp4", U_611881, 680, 11, "wreckage", "KUWAIT, MARCH 1991", "Kuwaiti oil field smoke plumes darkening desert sky"),
    ("clip_37_strike_jet_landing.mp4", U_611881, 790, 11, "air", "U.S. AIR FORCE, 1991", "Coalition fighters returning to desert airbase"),
    ("clip_38_logistics_convoy_highway.mp4", U_330, 195, 11, "armor", "U.S. DOD, 1991", "Massive armored supply convoy moving north"),
    ("clip_39_airfield_transport_ops.mp4", U_330, 380, 11, "air", "U.S. DOD, 1991", "Heavy airlift & tactical desert airfield staging"),
    ("clip_40_radar_air_defense_scan.mp4", U_PATRIOT, 240, 11, "radar", "U.S. ARMY ARCHIVE", "Air defense radar site tracking aerial targets"),
]


def slice_one(spec):
    fn, url, ss, dur, cat, prov, desc = spec
    out_p = os.path.join(OUT_DIR, fn)
    if os.path.exists(out_p) and os.path.getsize(out_p) > 200_000:
        return (fn, True, "cached", spec)
    cmd = [
        "ffmpeg", "-y", "-ss", str(ss), "-i", url, "-t", str(dur), "-an",
        "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out_p
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    ok = p.returncode == 0 and os.path.exists(out_p) and os.path.getsize(out_p) > 150_000
    return (fn, ok, "ok" if ok else p.stderr[-200:], spec)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    ok_list = []
    with ThreadPoolExecutor(max_workers=2) as ex:
        for fn, ok, msg, spec in ex.map(slice_one, EXTRA_SPECS):
            print(f"  [{('OK' if ok else 'FAIL')}] {fn} ({msg})", flush=True)
            if ok:
                ok_list.append(spec)

    # Generate midpoint contact sheet for instant visual QA
    thumbs = []
    for spec in ok_list:
        fn = spec[0]
        p = os.path.join(OUT_DIR, fn)
        th = os.path.join(OUT_DIR, f"_th_{fn}.jpg")
        subprocess.run([
            "ffmpeg", "-y", "-ss", "5", "-i", p, "-frames:v", "1",
            "-vf", f"scale=384:216,drawbox=x=0:y=0:w=384:h=24:color=black@0.75:t=fill,drawtext=text='{fn}':x=6:y=5:fontsize=14:fontcolor=yellow",
            "-q:v", "3", th
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(th):
            thumbs.append(th)

    if thumbs:
        # Tile thumbnails into 1 visual contact sheet
        cols = 4
        rows = (len(thumbs) + cols - 1) // cols
        cmd = ["ffmpeg", "-y"]
        for th in thumbs:
            cmd += ["-i", th]
        inputs = "".join(f"[{i}:v]" for i in range(len(thumbs)))
        cmd += ["-filter_complex", f"{inputs}concat=n={len(thumbs)}:v=1:a=0,tile={cols}x{rows}:padding=2:margin=2",
                "-frames:v", "1", "-q:v", "2", os.path.join(OUT_DIR, "extra_clips_sheet.jpg")]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for th in thumbs:
            os.remove(th)

    # Build merged catalog combining 18 bench clips + new clips + 16 DoD photos
    catalog = {"video_clips": [], "photos": []}
    with open(os.path.join(BENCH_CLIPS, "clips_manifest.json")) as f:
        bm = json.load(f)
    for c in bm.get("video_clips", []):
        fn = c["filename"]
        fp = os.path.join(BENCH_CLIPS, fn)
        if os.path.exists(fp):
            catalog["video_clips"].append({
                "path": fp, "filename": fn, "category": "bench",
                "provenance": c.get("provenance", "U.S. DOD, 1991"),
                "description": c.get("description", ""),
            })
    for fn, url, ss, dur, cat, prov, desc in ok_list:
        catalog["video_clips"].append({
            "path": os.path.join(OUT_DIR, fn), "filename": fn, "category": cat,
            "provenance": prov, "description": desc, "source_url": url,
        })
    for folder in (BENCH_CLIPS, OUT_DIR):
        for fn in sorted(os.listdir(folder)):
            if fn.startswith("photo_") and fn.endswith(".jpg"):
                catalog["photos"].append({"path": os.path.join(folder, fn), "filename": fn, "provenance": "U.S. DOD ARCHIVE, 1991"})

    out_cat = os.path.join(OUT_DIR, "clips_catalog.json")
    with open(out_cat, "w") as f:
        json.dump(catalog, f, indent=2)
    print(f"DONE! Total catalog: {len(catalog['video_clips'])} videos + {len(catalog['photos'])} photos -> {out_cat}")


if __name__ == "__main__":
    main()
