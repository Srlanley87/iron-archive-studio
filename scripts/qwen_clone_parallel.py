#!/usr/bin/env python3
"""Parallel CPU Qwen3-TTS paragraph voice cloner (2 concurrent workers x 2 threads).
Splits cohesive spoken paragraphs across N worker processes so 12-minute documentaries
synthesize ~2x faster on multi-core CPUs with automatic --skip-existing checkpointing.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor


def run_worker(worker_id: int, segs: list, args, tmp_dir: str):
    if not segs:
        return 0
    sub_json = os.path.join(tmp_dir, f"worker_{worker_id}_segs.json")
    with open(sub_json, "w") as f:
        json.dump({"segments": segs}, f, indent=2)

    cmd = [
        sys.executable,
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "qwen_clone.py"),
        "--ref-audio", args.ref_audio,
        "--ref-text", args.ref_text,
        "--segments-json", sub_json,
        "--out-dir", args.out_dir,
        "--model", args.model,
        "--dtype", "float32",
        "--threads", str(args.threads_per_worker),
        "--max-new-tokens", str(args.max_new_tokens),
        "--temperature", str(args.temperature),
        "--top-p", str(args.top_p),
        "--repetition-penalty", str(args.repetition_penalty),
        "--seed", str(args.seed + worker_id),
        "--skip-existing",
    ]
    log_path = os.path.join(tmp_dir, f"worker_{worker_id}.log")
    print(f"[parallel] Worker {worker_id}: {len(segs)} paragraphs -> {log_path}", flush=True)
    with open(log_path, "w") as lf:
        p = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT)
    return p.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref-audio", required=True)
    ap.add_argument("--ref-text", required=True)
    ap.add_argument("--segments-json", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--model", default="Qwen/Qwen3-TTS-12Hz-0.6B-Base")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--threads-per-worker", type=int, default=2)
    ap.add_argument("--max-new-tokens", type=int, default=2048)
    ap.add_argument("--temperature", type=float, default=0.72)
    ap.add_argument("--top-p", type=float, default=0.92)
    ap.add_argument("--repetition-penalty", type=float, default=1.06)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    tmp_dir = os.path.join(args.out_dir, "_workers")
    os.makedirs(tmp_dir, exist_ok=True)

    with open(args.segments_json) as f:
        raw = json.load(f)
    segs = raw["segments"] if isinstance(raw, dict) and "segments" in raw else raw

    # Round-robin balance by text length so both workers finish together
    buckets = [[] for _ in range(args.workers)]
    for i, s in enumerate(segs):
        buckets[i % args.workers].append({"id": s["id"], "text": s["text"], "language": s.get("language", "English")})

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(run_worker, wid, b, args, tmp_dir) for wid, b in enumerate(buckets)]
        codes = [f.result() for f in futs]

    print(f"[parallel] Finished in {time.time()-t0:.1f}s | exit codes={codes}", flush=True)
    if any(c != 0 for c in codes):
        sys.exit(1)


if __name__ == "__main__":
    main()
