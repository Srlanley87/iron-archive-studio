#!/usr/bin/env python3
"""Fetch 100% public-domain 1988 Operation Praying Mantis / U.S. Navy archival video clips
and high-res DoD/NARA photographs from Wikimedia Commons + Internet Archive.
"""
import json
import os
import subprocess
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

EP_DIR = "/home/antigravity/doc-studio/episodes/ep02_praying_mantis"
CLIPS_DIR = f"{EP_DIR}/clips"
RAW_DIR = f"{CLIPS_DIR}/raw"
os.makedirs(RAW_DIR, exist_ok=True)

UA = {"User-Agent": "IronDossierDocBot/1.0 (https://github.com/Srlanley87/iron-archive-studio)"}


def download_file(url: str, dst: str, min_bytes: int = 20000) -> bool:
    if os.path.exists(dst) and os.path.getsize(dst) >= min_bytes:
        return True
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=45) as r:
            data = r.read()
        if len(data) >= min_bytes:
            with open(dst, "wb") as f:
                f.write(data)
            return True
    except Exception as e:
        print(f"  [DL ERR] {os.path.basename(dst)}: {e}", flush=True)
    return False


def fetch_wm_photos():
    """Download curated high-res public-domain U.S. Navy DoD photos from Wikimedia Commons."""
    categories = [
        ("Operation_Praying_Mantis", "U.S. NAVY, APR 18, 1988", 12),
        ("Operation_Earnest_Will", "U.S. NAVY, 1987-1988", 10),
        ("USS_Samuel_B._Roberts_(FFG-58)", "U.S. NAVY, APR 1988", 14),
        ("USS_Wainwright_(CG-28)", "U.S. NAVY, 1988", 8),
        ("USS_Simpson_(FFG-56)", "U.S. NAVY ARCHIVE", 8),
        ("USS_Enterprise_(CVN-65)", "U.S. NAVY, CVN-65", 10),
        ("USS_Stark_(FFG-31)", "U.S. NAVY, MAY 1987", 8),
        ("USS_Vincennes_(CG-49)", "U.S. NAVY, 1988", 6),
        ("AGM-84_Harpoon", "U.S. NAVY ARCHIVE", 8),
        ("Grumman_A-6_Intruder", "U.S. NAVY, VA-95 / CVW-11", 6),
    ]
    seen_titles = set()
    candidates = []
    for cat, prov, limit in categories:
        u = (
            "https://commons.wikimedia.org/w/api.php?action=query&generator=categorymembers"
            f"&gcmtitle=Category:{urllib.parse.quote(cat)}&gcmtype=file&gcmlimit=40"
            "&prop=imageinfo&iiprop=url|size|mime&format=json"
        )
        try:
            req = urllib.request.Request(u, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                pages = json.loads(r.read()).get("query", {}).get("pages", {})
        except Exception as e:
            print(f"[WM CAT ERR] {cat}: {e}", flush=True)
            continue

        picked = 0
        for p in sorted(pages.values(), key=lambda x: x.get("title", "")):
            title = p.get("title", "")
            if title in seen_titles:
                continue
            ii = (p.get("imageinfo") or [{}])[0]
            mime = ii.get("mime", "")
            w = ii.get("width", 0) or 0
            h = ii.get("height", 0) or 0
            url = ii.get("url", "")
            low = title.lower()
            # Filter out diagrams, maps, portraits of unrelated people, playboy/ceremony junk, vertical tiny images
            if not mime.startswith("image/jpeg"):
                continue
            if w < 800 or h < 500 or w < h * 0.95:
                continue
            bad = ("playboy", "commissioning", "drill team", "quintuplets", "jardim", "botanico", "2010", "2012", "2011", "2008", "2009", "2013", "2014", "2015", "2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023", "medal", "plaque", "emblem", "crest", "patch", "ribbon", "grave", "memorial")
            if any(b in low for b in bad):
                continue
            seen_titles.add(title)
            candidates.append((title, url, prov, w, h))
            picked += 1
            if picked >= limit:
                break

    print(f"[WM] Found {len(candidates)} candidate high-res Navy photos", flush=True)
    photos = []

    def dl_one(item):
        idx, (title, url, prov, w, h) = item
        dst = os.path.join(CLIPS_DIR, f"photo_{idx:02d}.jpg")
        ok = download_file(url, dst, min_bytes=30000)
        return (idx, ok, dst, title, prov, w, h)

    with ThreadPoolExecutor(max_workers=4) as ex:
        for idx, ok, dst, title, prov, w, h in ex.map(dl_one, enumerate(candidates, 1)):
            if ok:
                photos.append({
                    "path": dst,
                    "filename": os.path.basename(dst),
                    "provenance": prov,
                    "description": title.replace("File:", "").rsplit(".", 1)[0][:90],
                    "width": w,
                    "height": h,
                })
    print(f"[WM] Downloaded {len(photos)} photos", flush=True)
    return photos


def slice_video_clips():
    """Download 1988 Praying Mantis Navy Newsreel & slice archival Navy video clips."""
    # 1. Download the actual April 30, 1988 Operation Praying Mantis Navy Newsreel from Wikimedia Commons
    pm_url = "https://upload.wikimedia.org/wikipedia/commons/a/a2/Navy_News_This_Week_-_30_April_1988_-_Operation_Praying_Mantis.webm"
    pm_raw = os.path.join(RAW_DIR, "navy_news_1988_praying_mantis.webm")
    print("[DL] Downloading 1988 Navy News Operation Praying Mantis newsreel...", flush=True)
    pm_ok = download_file(pm_url, pm_raw, min_bytes=5_000_000)
    print(f"[DL] Praying Mantis newsreel ok={pm_ok}", flush=True)

    # Also download USS Stark Memorial Reagan reel (first few seconds / b-roll)
    U_NAVY88 = "https://archive.org/download/gov.dod.dimoc.804615/gov.dod.dimoc.804615_512kb.mp4"
    U_F14 = "https://archive.org/download/80534F14OneOfAKind/80534%20F14%20One%20Of%20A%20Kind.mp4"
    U_NUC = "https://archive.org/download/gov.dod.dimoc.25027/gov.dod.dimoc.25027_512kb.mp4"
    U_CARRIER = "https://archive.org/download/gov.dod.dimoc.25082/gov.dod.dimoc.25082_512kb.mp4"
    U_STORM = "https://archive.org/download/gov.dod.dimoc.611881/gov.dod.dimoc.611881.mp4"

    # Build specs: (filename, source, ss, dur, cat, prov, desc)
    specs = []
    if pm_ok:
        # Slice non-overlapping 10s segments across the 284s 1988 Praying Mantis newsreel
        # We'll audit every slice on a contact sheet and keep only clean B-roll (dropping news anchors!)
        for idx, ss in enumerate([12, 26, 40, 56, 72, 88, 105, 122, 140, 158, 176, 194, 212, 232, 250], 1):
            specs.append((f"clip_pm_{idx:02d}.mp4", pm_raw, ss, 10, "praying_mantis", "U.S. NAVY, APR 1988", f"Navy News Apr 30 1988 Praying Mantis @{ss}s"))

    # U.S. Navy 1988: Around the Clock and Across the Globe (gov.dod.dimoc.804615)
    for idx, ss in enumerate([35, 80, 130, 190, 255, 320, 390, 460, 535, 610, 690, 770], 1):
        specs.append((f"clip_n88_{idx:02d}.mp4", U_NAVY88, ss, 10, "navy88", "U.S. NAVY, 1988", f"U.S. Navy 1988 Fleet Ops @{ss}s"))

    # F-14 Tomcat Air-to-Air Combat Film (carrier catapults, radar, missiles)
    for idx, ss in enumerate([40, 110, 185, 270, 360, 450, 540, 630], 1):
        specs.append((f"clip_f14_{idx:02d}.mp4", U_F14, ss, 10, "air", "U.S. NAVY ARCHIVE", f"Carrier aviation & missile launch @{ss}s"))

    # USS Enterprise / Nuclear Navy & Attack Carrier
    for idx, ss in enumerate([95, 220, 380, 560], 1):
        specs.append((f"clip_ent_{idx:02d}.mp4", U_NUC, ss, 10, "carrier", "USS ENTERPRISE ARCHIVE", f"USS Enterprise carrier ops @{ss}s"))
    for idx, ss in enumerate([140, 310, 480], 1):
        specs.append((f"clip_atk_{idx:02d}.mp4", U_CARRIER, ss, 10, "carrier", "U.S. NAVY ARCHIVE", f"Carrier flight deck & launch @{ss}s"))

    # Winds of the Storm (Persian Gulf night ops, carrier air, radar/briefings)
    for idx, ss in enumerate([160, 260, 355, 450, 610], 1):
        specs.append((f"clip_gulf_{idx:02d}.mp4", U_STORM, ss, 10, "gulf", "U.S. DOD, PERSIAN GULF", f"Persian Gulf night & air ops @{ss}s"))

    def slice_one(spec):
        fn, src, ss, dur, cat, prov, desc = spec
        out_p = os.path.join(CLIPS_DIR, fn)
        if os.path.exists(out_p) and os.path.getsize(out_p) > 150_000:
            return (fn, True, "cached", spec)
        cmd = [
            "ffmpeg", "-y", "-ss", str(ss), "-i", src, "-t", str(dur), "-an",
            "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out_p
        ]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        ok = p.returncode == 0 and os.path.exists(out_p) and os.path.getsize(out_p) > 120_000
        return (fn, ok, "ok" if ok else p.stderr[-160:], spec)

    clips = []
    with ThreadPoolExecutor(max_workers=2) as ex:
        for fn, ok, msg, spec in ex.map(slice_one, specs):
            print(f"  [{'OK' if ok else 'FAIL'}] {fn} ({msg})", flush=True)
            if ok:
                clips.append({
                    "path": os.path.join(CLIPS_DIR, fn),
                    "filename": fn,
                    "category": spec[4],
                    "provenance": spec[5],
                    "description": spec[6],
                })
    return clips


def make_sheet(items, out_jpg, is_video=True):
    thumbs = []
    for it in items:
        p = it["path"]
        lbl = it["filename"].replace(".mp4", "").replace(".jpg", "")
        th = os.path.join(RAW_DIR, f"_th_{lbl}.jpg")
        if is_video:
            cmd = [
                "ffmpeg", "-y", "-ss", "4", "-i", p, "-frames:v", "1",
                "-vf", f"scale=320:180,drawbox=x=0:y=0:w=320:h=22:color=black@0.75:t=fill,drawtext=text='{lbl}':x=5:y=4:fontsize=14:fontcolor=yellow",
                "-q:v", "3", th
            ]
        else:
            cmd = [
                "ffmpeg", "-y", "-i", p, "-frames:v", "1",
                "-vf", f"scale=320:180:force_original_aspect_ratio=increase,crop=320:180,drawbox=x=0:y=0:w=320:h=22:color=black@0.75:t=fill,drawtext=text='{lbl}':x=5:y=4:fontsize=14:fontcolor=yellow",
                "-q:v", "3", th
            ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(th):
            thumbs.append(th)
    if not thumbs:
        return
    cols = 5
    rows = (len(thumbs) + cols - 1) // cols
    cmd = ["ffmpeg", "-y"]
    for th in thumbs:
        cmd += ["-i", th]
    ins = "".join(f"[{i}:v]" for i in range(len(thumbs)))
    cmd += ["-filter_complex", f"{ins}concat=n={len(thumbs)}:v=1:a=0,tile={cols}x{rows}:padding=2:margin=2", "-frames:v", "1", "-q:v", "3", out_jpg]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for th in thumbs:
        os.remove(th)


def main():
    photos = fetch_wm_photos()
    clips = slice_video_clips()
    make_sheet(clips, os.path.join(CLIPS_DIR, "clips_contact_sheet.jpg"), is_video=True)
    make_sheet(photos, os.path.join(CLIPS_DIR, "photos_contact_sheet.jpg"), is_video=False)
    cat = {"video_clips": clips, "photos": photos}
    with open(os.path.join(CLIPS_DIR, "clips_catalog.json"), "w") as f:
        json.dump(cat, f, indent=2)
    print(f"DONE -> {len(clips)} video clips + {len(photos)} photos cataloged.", flush=True)


if __name__ == "__main__":
    main()
