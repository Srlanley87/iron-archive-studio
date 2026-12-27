#!/usr/bin/env python3
"""DocStudio Master Compositor v2 — Scalable 1080p 30fps documentary engine (1 min to 25+ min).

Upgrades in v2:
  - Seamless paragraph-flow vocal mastering (NO per-chunk RMS jumping, NO metallic atempo distortion,
    24ms cosine edge fades, warm baritone EQ + 4.2 kHz TTS de-harshing + global broadcast glue compression).
  - Seamless 4-second equal-power overlap-crossfaded BGM looping for arbitrary 12-25 min runtimes.
  - Chunked batch xfade video assembly (handles 150-300 shots cleanly without hitting FFmpeg decoder limits).
  - Frame-cached 1080p RGBA overlay streaming (4-6x faster compositing on long-form documentaries).
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, List, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlays import OverlayRenderer, W, H

SR = 48000


def run_cmd(cmd: List[str], desc: str = ""):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"Command failed ({desc}): {' '.join(cmd)}\nSTDERR:\n{p.stderr[-1500:]}")
    return p


def load_audio_48k_stereo(path: str) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-acodec", "pcm_f32le", "-ar", str(SR), "-ac", "2", "pipe:1"]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"Failed reading audio {path}: {p.stderr.decode(errors='ignore')}")
    return np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, 2).copy()


def loop_bgm_seamless(bgm: np.ndarray, total_samples: int, xfade_sec: float = 4.0) -> np.ndarray:
    """Loop an ambient underscore track seamlessly using equal-power cosine crossfades."""
    if len(bgm) >= total_samples:
        return bgm[:total_samples].copy()
    # Trim 1.8s fade-in and 2.6s fade-out from loop body so splice has steady ambient energy
    trim_l = int(2.0 * SR)
    trim_r = int(12.5 * SR)  # Stay inside body before outro swell
    body = bgm[trim_l:max(trim_l + SR * 10, len(bgm) - trim_r)]
    xf = min(int(xfade_sec * SR), len(body) // 4)
    t_xf = np.linspace(0.0, math.pi / 2.0, xf, dtype=np.float32)[:, None]
    fade_out = np.cos(t_xf)
    fade_in = np.sin(t_xf)

    out = bgm[:max(SR * 10, len(bgm) - trim_r)].copy()
    while len(out) < total_samples:
        # Equal-power crossfade tail of `out` with head of `body`
        overlap = out[-xf:] * fade_out + body[:xf] * fade_in
        out = np.concatenate([out[:-xf], overlap, body[xf:]], axis=0)
    return out[:total_samples]


def mix_and_master_audio(ep: Dict[str, Any], work_dir: str) -> Tuple[str, float, List[Dict[str, Any]]]:
    """Assemble seamless paragraph-flow VO track, overlap-looped sidechain BGM, SFX, and -14 LUFS master."""
    vo_entries = ep["vo_segments"]
    vo_chunks = []
    timeline = []
    cursor = float(ep.get("lead_in_sec", 0.25))
    if cursor > 0:
        vo_chunks.append(np.zeros((int(cursor * SR), 2), dtype=np.float32))

    # Pre-measure median RMS across all paragraphs so leveling is gentle & cohesive (max ±3 dB nudge)
    raw_arrs = []
    rms_vals = []
    for seg in vo_entries:
        arr = load_audio_48k_stereo(seg["wav"])
        mono = np.abs(arr).mean(axis=1)
        nz = np.where(mono > 0.0035)[0]
        if len(nz) > 0:
            s0 = max(0, nz[0] - int(0.045 * SR))
            s1 = min(len(arr), nz[-1] + int(0.080 * SR))
            arr = arr[s0:s1]
        # Smooth 24ms cosine edge fades to eliminate any click/cut harshness
        ef = min(int(0.024 * SR), len(arr) // 6)
        if ef > 4:
            ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, ef, dtype=np.float32)))[:, None]
            arr[:ef] *= ramp
            arr[-ef:] *= ramp[::-1]
        raw_arrs.append(arr)
        active = arr[np.abs(arr).mean(axis=1) > 0.01]
        rms_vals.append(float(np.sqrt(np.mean(active ** 2)) + 1e-9) if len(active) > 100 else 0.10)

    median_rms = float(np.median(rms_vals)) if rms_vals else 0.12
    target_rms = 0.140  # ~ -17.1 dBFS

    for seg, arr, seg_rms in zip(vo_entries, raw_arrs, rms_vals):
        # Optional subtle CTA speed-up ONLY if explicitly requested (never warp body narration)
        speed = float(seg.get("speed", 1.0))
        if abs(speed - 1.0) > 0.008:
            tmp_in = os.path.join(work_dir, f"_tmp_{seg['id']}_in.wav")
            tmp_out = os.path.join(work_dir, f"_tmp_{seg['id']}_sp.wav")
            sf.write(tmp_in, arr, SR, subtype="PCM_24")
            run_cmd(["ffmpeg", "-y", "-i", tmp_in, "-af", f"atempo={speed:.4f}", "-ar", str(SR), "-ac", "2", tmp_out], f"atempo {seg['id']}")
            arr = load_audio_48k_stereo(tmp_out)

        # Gentle cohesive gain (clamp deviation so voice keeps natural dynamic expression!)
        ratio = np.clip(median_rms / seg_rms, 0.78, 1.28)
        gain = (target_rms / median_rms) * ratio
        arr = np.clip(arr * gain, -0.95, 0.95)

        dur = len(arr) / SR
        timeline.append({"id": seg["id"], "start": round(cursor, 3), "end": round(cursor + dur, 3), "dur": round(dur, 3)})
        vo_chunks.append(arr)
        cursor += dur

        pause = float(seg.get("pause_after", 0.22))
        if pause > 0:
            vo_chunks.append(np.zeros((int(pause * SR), 2), dtype=np.float32))
            cursor += pause

    end_tail = float(ep.get("end_screen_tail_sec", 14.0))
    if end_tail > 0:
        vo_chunks.append(np.zeros((int(end_tail * SR), 2), dtype=np.float32))
        cursor += end_tail

    vo_raw = np.concatenate(vo_chunks, axis=0)
    total_samples = len(vo_raw)
    total_dur = total_samples / SR

    # Global Warm Broadcast Vocal Chain (de-harshs TTS 4.2kHz/7.2kHz + adds warm 135Hz chest + glue compression)
    vo_raw_path = os.path.join(work_dir, "vo_raw.wav")
    vo_proc_path = os.path.join(work_dir, "vo_proc.wav")
    sf.write(vo_raw_path, vo_raw, SR, subtype="PCM_24")
    vo_filter = (
        "highpass=f=76,"
        "equalizer=f=138:t=q:w=1.1:g=2.4,"
        "equalizer=f=420:t=q:w=1.3:g=-1.2,"
        "equalizer=f=4200:t=q:w=1.4:g=-2.2,"
        "equalizer=f=7400:t=q:w=1.5:g=-1.5,"
        "acompressor=threshold=-19dB:ratio=2.2:attack=15:release=160:makeup=2.2,"
        "alimiter=limit=0.92:release=40"
    )
    run_cmd(["ffmpeg", "-y", "-i", vo_raw_path, "-af", vo_filter, "-ar", str(SR), "-ac", "2", vo_proc_path], "vo warm master")
    vo = load_audio_48k_stereo(vo_proc_path)
    if len(vo) > total_samples:
        vo = vo[:total_samples]
    elif len(vo) < total_samples:
        vo = np.pad(vo, ((0, total_samples - len(vo)), (0, 0)))

    # Smooth speech activity envelope (420ms window so ducking breathes organically like a real human mixer)
    vo_abs = np.abs(vo).mean(axis=1)
    env_smooth = uniform_filter1d(vo_abs, size=int(0.42 * SR))
    speech_active = np.clip((env_smooth - 0.007) / 0.025, 0.0, 1.0)

    bgm_cfg = ep["bgm"]
    bgm_src = load_audio_48k_stereo(bgm_cfg["wav"])
    bgm = loop_bgm_seamless(bgm_src, total_samples, xfade_sec=4.0)

    pause_gain = 10.0 ** (float(bgm_cfg.get("pause_gain_db", -2.5)) / 20.0)
    duck_gain = 10.0 ** (float(bgm_cfg.get("duck_gain_db", -8.0)) / 20.0)
    gain_curve = pause_gain * (1.0 - speech_active) + duck_gain * speech_active

    # Smooth outro music swell during End Screen
    outro_t = total_dur - end_tail - 0.5
    t_axis = np.arange(total_samples, dtype=np.float32) / SR
    swell = np.clip((t_axis - outro_t) / 2.2, 0.0, 1.0)
    swell_mult = 1.0 + swell * (10.0 ** (float(bgm_cfg.get("outro_boost_db", 5.5)) / 20.0) - 1.0)
    gain_curve = gain_curve * swell_mult

    # Clean fade-in (0.8s) & fade-out (2.0s)
    fi = min(int(0.8 * SR), total_samples // 4)
    fo = min(int(2.0 * SR), total_samples // 4)
    fade_curve = np.ones(total_samples, dtype=np.float32)
    fade_curve[:fi] = np.linspace(0.0, 1.0, fi)
    fade_curve[-fo:] = np.linspace(1.0, 0.0, fo)
    bgm_mixed = bgm * (gain_curve * fade_curve)[:, None]

    mix = vo + bgm_mixed

    for sfx in ep.get("sfx", []):
        s_arr = load_audio_48k_stereo(sfx["wav"])
        g = 10.0 ** (float(sfx.get("gain_db", -12.0)) / 20.0)
        s_arr = s_arr * g
        idx0 = int(float(sfx["time"]) * SR)
        if 0 <= idx0 < total_samples:
            idx1 = min(total_samples, idx0 + len(s_arr))
            mix[idx0:idx1] += s_arr[:idx1 - idx0]

    mix = np.clip(mix, -0.98, 0.98)
    pre_master = os.path.join(work_dir, "audio_premaster.wav")
    sf.write(pre_master, mix, SR, subtype="PCM_24")

    # 2-pass FFmpeg loudnorm to -14.0 LUFS / -1.4 dBTP
    p1 = run_cmd([
        "ffmpeg", "-y", "-i", pre_master,
        "-af", "loudnorm=I=-14.0:TP=-1.4:LRA=3.0:print_format=json",
        "-f", "null", "-"
    ], "loudnorm pass 1")
    jtxt = p1.stderr[p1.stderr.rfind("{"):p1.stderr.rfind("}") + 1]
    st = json.loads(jtxt)
    master_wav = os.path.join(work_dir, "audio_master.wav")
    af2 = (
        f"loudnorm=I=-14.0:TP=-1.4:LRA=3.0:linear=true:"
        f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
        f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
        f"offset={st['target_offset']}"
    )
    run_cmd(["ffmpeg", "-y", "-i", pre_master, "-af", af2, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", master_wav], "loudnorm pass 2")
    return master_wav, total_dur, timeline


def _xfade_group(paths: List[str], durs: List[float], xf_durs: List[float], xf_types: List[str], out_mp4: str, fps: int):
    if len(paths) == 1:
        run_cmd(["ffmpeg", "-y", "-i", paths[0], "-c", "copy", out_mp4], "copy single")
        return
    cmd = ["ffmpeg", "-y"]
    for p in paths:
        cmd += ["-i", p]
    fc_parts = []
    cur = "[0:v]"
    offset = 0.0
    for i in range(1, len(paths)):
        xd = max(1.0 / fps, xf_durs[i - 1])
        xt = xf_types[i - 1]
        offset += durs[i - 1] - xd
        out_l = f"[v{i}]" if i < len(paths) - 1 else "[vout]"
        fc_parts.append(f"{cur}[{i}:v]xfade=transition={xt}:duration={xd:.3f}:offset={offset:.3f}{out_l}")
        cur = out_l
    cmd += [
        "-filter_complex", ";".join(fc_parts),
        "-map", "[vout]",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", out_mp4
    ]
    run_cmd(cmd, f"xfade group -> {os.path.basename(out_mp4)}")


def _prep_single_shot(args: Tuple) -> Tuple[int, str, float]:
    i, sh, next_xf, fps, work_dir, grade_vf = args
    dur = float(sh["dur"])
    req_dur = dur + next_xf
    out_sh = os.path.join(work_dir, f"shot_{i:03d}.mp4")
    if os.path.exists(out_sh) and os.path.getsize(out_sh) > 20_000:
        return i, out_sh, req_dur

    src = sh["clip_path"]
    is_image = src.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    if is_image:
        frames = int(math.ceil(req_dur * fps))
        zoom_expr = f"1.0+0.08*on/{max(1, frames)}"
        vf = (
            f"scale=2080:-2,zoompan=z='{zoom_expr}':x='iw/2-(iw/zoom/2)+on*0.25':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={W}x{H}:fps={fps},{grade_vf}"
        )
        run_cmd(["ffmpeg", "-y", "-loop", "1", "-i", src, "-vf", vf, "-t", f"{req_dur:.3f}",
                 "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", out_sh], f"prep img {i}")
    else:
        trim_s = float(sh.get("trim_start", 0.0))
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps},setpts=PTS-STARTPTS,{grade_vf}"
        run_cmd([
            "ffmpeg", "-y", "-stream_loop", "-1", "-ss", f"{trim_s:.3f}", "-i", src,
            "-t", f"{req_dur:.3f}", "-an", "-vf", vf,
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", out_sh
        ], f"prep clip {i}")
    return i, out_sh, req_dur


def build_base_video(ep: Dict[str, Any], total_dur: float, work_dir: str, workers: int = 4) -> str:
    """Prepare graded 1080p shots in parallel & join via hierarchical chunked xfade (scales to 300+ shots!)."""
    fps = int(ep.get("fps", 30))
    shots = ep["shots"]
    grade_vf = (
        "eq=saturation=0.45:contrast=1.10:brightness=-0.035,"
        "colorchannelmixer=rr=1.08:gg=0.97:bb=0.72,"
        "vignette=angle=PI/3.05,"
        "noise=alls=5:allf=t+u,"
        "format=yuv420p"
    )

    tasks = []
    for i, sh in enumerate(shots):
        next_xf = float(shots[i + 1].get("transition_dur", 0.24)) if i + 1 < len(shots) else 0.0
        tasks.append((i, sh, next_xf, fps, work_dir, grade_vf))

    results = [None] * len(shots)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=min(workers, 4)) as ex:
        for done_cnt, (idx, out_sh, req_dur) in enumerate(ex.map(_prep_single_shot, tasks), 1):
            results[idx] = (out_sh, req_dur)
            if done_cnt % 25 == 0 or done_cnt == len(shots):
                print(f"  Graded {done_cnt}/{len(shots)} shots ({time.time()-t0:.1f}s)", flush=True)

    prep_paths = [r[0] for r in results]
    shot_durs = [r[1] for r in results]
    xf_durs = [float(shots[i].get("transition_dur", 0.24)) for i in range(1, len(shots))]
    xf_types = ["fadeblack" if shots[i].get("transition") == "fade_black" else "fade" for i in range(1, len(shots))]

    batch_size = 12
    cur_paths, cur_durs, cur_xfs, cur_types = prep_paths, shot_durs, xf_durs, xf_types
    level = 0
    while len(cur_paths) > batch_size:
        next_paths, next_durs, next_xfs, next_types = [], [], [], []
        for b_idx, start in enumerate(range(0, len(cur_paths), batch_size)):
            end = min(len(cur_paths), start + batch_size)
            bp = cur_paths[start:end]
            bd = cur_durs[start:end]
            bx = cur_xfs[start:end - 1]
            bt = cur_types[start:end - 1]
            out_b = os.path.join(work_dir, f"batch_L{level}_{b_idx:02d}.mp4")
            if not (os.path.exists(out_b) and os.path.getsize(out_b) > 200_000):
                _xfade_group(bp, bd, bx, bt, out_b, fps)
            eff_dur = sum(bd) - sum(bx)
            next_paths.append(out_b)
            next_durs.append(eff_dur)
            if end < len(cur_paths):
                next_xfs.append(cur_xfs[end - 1])
                next_types.append(cur_types[end - 1])
        print(f"  Merged xfade level {level} -> {len(next_paths)} batches", flush=True)
        cur_paths, cur_durs, cur_xfs, cur_types = next_paths, next_durs, next_xfs, next_types
        level += 1

    base_mp4 = os.path.join(work_dir, "base_graded.mp4")
    _xfade_group(cur_paths, cur_durs, cur_xfs, cur_types, base_mp4, fps)
    return base_mp4


_WORKER_RENDERER = None
_WORKER_OVERLAYS = None
_WORKER_SHOW_WM = True


def _init_worker(badge_path: str, channel_name: str, overlays: List[Dict[str, Any]], show_watermark: bool = True):
    global _WORKER_RENDERER, _WORKER_OVERLAYS, _WORKER_SHOW_WM
    _WORKER_RENDERER = OverlayRenderer(badge_path, channel_name=channel_name)
    _WORKER_OVERLAYS = overlays
    _WORKER_SHOW_WM = show_watermark


def _render_chunk(frame_times: List[float]) -> List[bytes]:
    return [_WORKER_RENDERER.render_frame_bytes(t, _WORKER_OVERLAYS, show_watermark=_WORKER_SHOW_WM) for t in frame_times]


def composite_final(ep: Dict[str, Any], base_mp4: str, master_wav: str, total_dur: float, out_mp4: str, workers: int = 4, time_range: Tuple[float, float] = None, show_watermark: bool = True):
    """Stream frame-cached 1080p RGBA overlays in parallel chunks directly into FFmpeg composite."""
    fps = int(ep.get("fps", 30))
    t_start = 0.0 if time_range is None else float(time_range[0])
    t_end = total_dur if time_range is None else min(total_dur, float(time_range[1]))
    f_start = int(round(t_start * fps))
    f_end = int(round(t_end * fps))
    total_frames = max(1, f_end - f_start)
    chunk_sz = 30
    chunks = [[(f / fps) for f in range(s, min(f_end, s + chunk_sz))] for s in range(f_start, f_end, chunk_sz)]

    if time_range is not None:
        seg_dur = total_frames / float(fps)
        cmd = [
            "ffmpeg", "-y",
            "-ss", f"{t_start:.6f}", "-t", f"{seg_dur:.6f}", "-i", base_mp4,
            "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "pipe:0",
            "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
            "-map", "[v]", "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-maxrate", "2500k", "-bufsize", "5000k", "-pix_fmt", "yuv420p",
            out_mp4,
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-i", base_mp4,
            "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "pipe:0",
            "-i", master_wav,
            "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
            "-map", "[v]", "-map", "2:a",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-maxrate", "2500k", "-bufsize", "5000k", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", str(SR),
            "-movflags", "+faststart",
            "-shortest",
            out_mp4,
        ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    t0 = time.time()
    written = 0
    try:
        with ProcessPoolExecutor(
            max_workers=workers,
            initializer=_init_worker,
            initargs=(ep["badge_path"], ep.get("channel_name", "IRON DOSSIER"), ep["overlays"], show_watermark),
        ) as ex:
            for raw_list in ex.map(_render_chunk, chunks):
                for raw_bytes in raw_list:
                    proc.stdin.write(raw_bytes)
                    written += 1
                if written % 900 == 0 or written == total_frames:
                    print(f"  Composited {written}/{total_frames} frames ({time.time()-t0:.1f}s)", flush=True)
    finally:
        if proc.stdin:
            proc.stdin.close()
    stderr = proc.stderr.read().decode(errors="ignore")
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"Final composite failed (exit {ret}):\n{stderr[-1500:]}")


def run_qa(out_mp4: str, qa_dir: str):
    os.makedirs(qa_dir, exist_ok=True)
    p = run_cmd(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", out_mp4], "ffprobe qa")
    info = json.loads(p.stdout)
    vdur = next(float(s["duration"]) for s in info["streams"] if s["codec_type"] == "video")
    adur = next(float(s["duration"]) for s in info["streams"] if s["codec_type"] == "audio")
    skew = abs(vdur - adur)

    pe = run_cmd(["ffmpeg", "-i", out_mp4, "-af", "ebur128=peak=true", "-f", "null", "-"], "ebur128 qa")
    eb_tail = "\n".join(pe.stderr.splitlines()[-12:])

    step = max(1.0, vdur / 36.0)
    sheet_path = os.path.join(qa_dir, "qa_contact_sheet.jpg")
    vf = (
        f"fps=1/{step:.3f},scale=384:216,"
        "drawbox=x=0:y=0:w=96:h=24:color=black@0.78:t=fill,"
        "drawtext=text='%{pts\\:gmtime\\:0\\:%M\\\\\\:%S}':x=6:y=4:fontsize=17:fontcolor=yellow,"
        "tile=6x6:padding=2:margin=2"
    )
    run_cmd(["ffmpeg", "-y", "-i", out_mp4, "-vf", vf, "-frames:v", "1", "-q:v", "2", sheet_path], "qa sheet")

    report = {
        "video_dur": round(vdur, 3),
        "audio_dur": round(adur, 3),
        "av_skew_sec": round(skew, 3),
        "size_mb": round(os.path.getsize(out_mp4) / (1024 * 1024), 2),
        "qa_sheet": sheet_path,
        "ebur128": eb_tail,
    }
    with open(os.path.join(qa_dir, "qa_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work-dir", default="/home/antigravity/doc-studio/render_work")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--reuse-base", action="store_true")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--base-only", action="store_true")
    ap.add_argument("--no-watermark", action="store_true", help="Remove top-right corner channel badge watermark")
    ap.add_argument("--time-range", default="", help="Optional start:end in seconds for chunked long-form rendering")
    args = ap.parse_args()

    os.makedirs(args.work_dir, exist_ok=True)
    with open(args.episode) as f:
        ep = json.load(f)

    master_wav = os.path.join(args.work_dir, "audio_master.wav")
    base_mp4 = os.path.join(args.work_dir, "base_graded.mp4")
    tl_json = os.path.join(args.work_dir, "vo_timeline.json")

    if args.reuse_base and os.path.exists(master_wav) and os.path.exists(base_mp4) and os.path.exists(tl_json):
        with open(tl_json) as f:
            total_dur = float(json.load(f)["total_dur"])
        print(f"[1-2/4] Reusing audio_master.wav & base_graded.mp4 (total_dur={total_dur:.2f}s)", flush=True)
    else:
        print("[1/4] Mastering seamless vocal flow + sidechain BGM + SFX (-14.0 LUFS)...", flush=True)
        master_wav, total_dur, timeline = mix_and_master_audio(ep, args.work_dir)
        with open(tl_json, "w") as f:
            json.dump({"total_dur": round(total_dur, 3), "segments": timeline}, f, indent=2)
        print(f"  Total audio-anchored duration: {total_dur:.2f}s", flush=True)
        if args.audio_only:
            return

        print("[2/4] Grading archival shots & building hierarchical xfade base track...", flush=True)
        base_mp4 = build_base_video(ep, total_dur, args.work_dir, workers=args.workers)
        if args.base_only:
            print(f"BASE READY -> {base_mp4} + {master_wav}")
            return

    show_wm = not args.no_watermark
    tr = None
    if args.time_range:
        s_str, e_str = args.time_range.split(":")
        tr = (float(s_str), float(e_str))
        print(f"[3/4] Compositing segment {tr[0]:.2f}s -> {tr[1]:.2f}s (watermark={show_wm}) -> {args.out}", flush=True)
        composite_final(ep, base_mp4, master_wav, total_dur, args.out, workers=args.workers, time_range=tr, show_watermark=show_wm)
        print(f"SEGMENT READY -> {args.out}")
        return

    print(f"[3/4] Compositing frame-cached 1080p overlays (watermark={show_wm})...", flush=True)
    composite_final(ep, base_mp4, master_wav, total_dur, args.out, workers=args.workers, show_watermark=show_wm)

    print("[4/4] Running automated visual & audio QA...", flush=True)
    run_qa(args.out, os.path.join(args.work_dir, "qa"))
    print(f"SUCCESS -> {args.out}")


if __name__ == "__main__":
    main()
