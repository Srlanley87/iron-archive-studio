#!/usr/bin/env python3
"""
Reusable CPU-optimized CLI for Alibaba Qwen3-TTS local voice cloning.

Creates the reference `voice_clone_prompt` ONCE via `create_voice_clone_prompt()`
and reuses it across all target segments for consistent speaker identity and speed.

Examples:
  # Clone from a JSON list of segments: [{"id": "seg_01", "text": "..."}, ...]
  /home/antigravity/doc-studio/venv-qwen/bin/python /home/antigravity/doc-studio/scripts/qwen_clone.py \
      --ref-audio ref.wav \
      --ref-text "Exact transcript of the reference audio." \
      --segments-json segments.json \
      --out-dir out_audio/

  # Clone from a single text file
  /home/antigravity/doc-studio/venv-qwen/bin/python /home/antigravity/doc-studio/scripts/qwen_clone.py \
      --ref-audio ref.wav \
      --ref-text "Exact transcript of the reference audio." \
      --text-file narration.txt \
      --out-dir out_audio/
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional


def _configure_cpu_env(threads: int) -> None:
    """Configure OpenMP / MKL / PyTorch thread counts before heavy compute."""
    t_str = str(max(1, threads))
    os.environ.setdefault("OMP_NUM_THREADS", t_str)
    os.environ.setdefault("MKL_NUM_THREADS", t_str)
    os.environ.setdefault("OPENBLAS_NUM_THREADS", t_str)
    os.environ.setdefault("NUMEXPR_NUM_THREADS", t_str)


def _sanitize_id(seg_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", str(seg_id).strip())
    return cleaned.strip("._") or "segment"


def _load_segments(args: argparse.Namespace) -> List[Dict[str, Any]]:
    if args.segments_json:
        raw = json.loads(Path(args.segments_json).read_text(encoding="utf-8"))
        if isinstance(raw, dict) and "segments" in raw:
            items = raw["segments"]
        elif isinstance(raw, list):
            items = raw
        else:
            raise ValueError(
                "--segments-json must be a JSON list of {id, text} objects "
                "or an object containing a 'segments' list."
            )
        segments: List[Dict[str, Any]] = []
        for idx, item in enumerate(items):
            if not isinstance(item, dict) or "text" not in item:
                raise ValueError(f"Segment at index {idx} must be an object with a 'text' field.")
            text = str(item["text"]).strip()
            if not text:
                continue
            seg_id = _sanitize_id(item.get("id", f"seg_{idx + 1:03d}"))
            segments.append(
                {
                    "id": seg_id,
                    "text": text,
                    "language": item.get("language") or args.language,
                }
            )
        if not segments:
            raise ValueError("No non-empty segments found in --segments-json.")
        return segments

    if args.text_file:
        p = Path(args.text_file)
        text = p.read_text(encoding="utf-8").strip()
        if not text:
            raise ValueError(f"--text-file is empty: {p}")
        return [{"id": _sanitize_id(p.stem), "text": text, "language": args.language}]

    if args.text:
        text = args.text.strip()
        if not text:
            raise ValueError("--text is empty.")
        return [{"id": "output", "text": text, "language": args.language}]

    raise ValueError("Provide one of --segments-json, --text-file, or --text.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Local CPU voice cloning CLI using Alibaba Qwen3-TTS."
    )
    parser.add_argument(
        "--ref-audio",
        required=True,
        help="Path to reference WAV/audio file for voice cloning.",
    )
    parser.add_argument(
        "--ref-text",
        default=None,
        help="Exact transcript of --ref-audio (required unless --x-vector-only is set).",
    )
    parser.add_argument(
        "--ref-text-file",
        default=None,
        help="Optional path to a UTF-8 text file containing the transcript of --ref-audio.",
    )
    parser.add_argument(
        "--x-vector-only",
        action="store_true",
        help="Use speaker embedding only (does not require --ref-text; lower cloning fidelity).",
    )

    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument(
        "--text-file",
        help="Path to a UTF-8 text file to synthesize.",
    )
    src_group.add_argument(
        "--segments-json",
        help="Path to a JSON file containing a list of {id, text} (and optional language) segments.",
    )
    src_group.add_argument(
        "--text",
        help="Inline text string to synthesize (saves to <out-dir>/output.wav).",
    )

    parser.add_argument(
        "--out-dir",
        required=True,
        help="Output directory for generated WAV files and manifest.json.",
    )
    parser.add_argument(
        "--model",
        default="Qwen/Qwen3-TTS-12Hz-0.6B-Base",
        help="Hugging Face model ID or local path (default: Qwen/Qwen3-TTS-12Hz-0.6B-Base).",
    )
    parser.add_argument(
        "--language",
        default="English",
        help="Default synthesis language (e.g. English, Auto, Chinese, etc.; default: English).",
    )
    parser.add_argument(
        "--dtype",
        choices=["float32", "bfloat16"],
        default="float32",
        help="Model compute dtype on CPU (default: float32; fastest on AVX2 CPUs without AVX512-BF16).",
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=os.cpu_count() or 4,
        help="Number of CPU intra-op threads (default: all logical cores).",
    )
    parser.add_argument(
        "--attn-implementation",
        default="sdpa",
        choices=["sdpa", "eager"],
        help="Attention backend for CPU inference (default: sdpa).",
    )
    parser.add_argument(
        "--max-new-tokens",
        type=int,
        default=2048,
        help="Max codec tokens per segment (12Hz ~= 12 tokens/sec; default: 2048).",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.9,
        help="Sampling temperature (default: 0.9).",
    )
    parser.add_argument(
        "--top-p",
        type=float,
        default=1.0,
        help="Nucleus sampling top_p (default: 1.0).",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=50,
        help="Top-k sampling (default: 50).",
    )
    parser.add_argument(
        "--repetition-penalty",
        type=float,
        default=1.05,
        help="Repetition penalty (default: 1.05).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional random seed for reproducible generation.",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip segments whose output WAV already exists in --out-dir.",
    )
    parser.add_argument(
        "--concat",
        action="store_true",
        help="Also write a concatenated combined.wav of all segments in order.",
    )
    parser.add_argument(
        "--pause-ms",
        type=int,
        default=250,
        help="Silence gap in milliseconds between segments when --concat is set (default: 250).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    ref_audio_path = Path(args.ref_audio)
    if not ref_audio_path.is_file():
        print(f"ERROR: Reference audio file not found: {ref_audio_path}", file=sys.stderr)
        return 1

    ref_text: Optional[str] = args.ref_text
    if ref_text is None and args.ref_text_file:
        ref_text = Path(args.ref_text_file).read_text(encoding="utf-8").strip()

    if not args.x_vector_only and not (ref_text and ref_text.strip()):
        print(
            "ERROR: --ref-text (or --ref-text-file) is required unless --x-vector-only is specified.",
            file=sys.stderr,
        )
        return 1

    segments = _load_segments(args)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    _configure_cpu_env(args.threads)

    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel

    torch.set_num_threads(max(1, args.threads))
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass

    dtype = torch.float32 if args.dtype == "float32" else torch.bfloat16

    print(
        f"[qwen_clone] Loading model={args.model} device=cpu dtype={args.dtype} "
        f"threads={torch.get_num_threads()} attn={args.attn_implementation}",
        flush=True,
    )
    t_load_start = time.perf_counter()
    model = Qwen3TTSModel.from_pretrained(
        args.model,
        device_map="cpu",
        dtype=dtype,
        attn_implementation=args.attn_implementation,
    )
    load_time = time.perf_counter() - t_load_start
    print(f"[qwen_clone] Model loaded in {load_time:.2f}s", flush=True)

    print(
        f"[qwen_clone] Creating reusable voice_clone_prompt from {ref_audio_path} "
        f"(x_vector_only={args.x_vector_only})",
        flush=True,
    )
    t_prompt_start = time.perf_counter()
    voice_clone_prompt = model.create_voice_clone_prompt(
        ref_audio=str(ref_audio_path),
        ref_text=None if args.x_vector_only else ref_text,
        x_vector_only_mode=args.x_vector_only,
    )
    prompt_time = time.perf_counter() - t_prompt_start
    print(f"[qwen_clone] Prompt created in {prompt_time:.2f}s", flush=True)

    gen_kwargs: Dict[str, Any] = {
        "max_new_tokens": args.max_new_tokens,
        "do_sample": True,
        "temperature": args.temperature,
        "top_p": args.top_p,
        "top_k": args.top_k,
        "repetition_penalty": args.repetition_penalty,
    }

    manifest_segments: List[Dict[str, Any]] = []
    combined_chunks: List[np.ndarray] = []
    output_sr: Optional[int] = None
    total_audio_sec = 0.0
    total_gen_sec = 0.0

    for idx, seg in enumerate(segments, start=1):
        seg_id = seg["id"]
        seg_text = seg["text"]
        seg_lang = seg["language"]
        out_wav = out_dir / f"{seg_id}.wav"

        if args.skip_existing and out_wav.is_file():
            existing_wav, existing_sr = sf.read(str(out_wav), dtype="float32")
            dur = len(existing_wav) / float(existing_sr)
            output_sr = output_sr or existing_sr
            if args.concat:
                combined_chunks.append(existing_wav)
            print(
                f"[qwen_clone] ({idx}/{len(segments)}) Skipping existing {out_wav.name} ({dur:.2f}s)",
                flush=True,
            )
            manifest_segments.append(
                {
                    "id": seg_id,
                    "text": seg_text,
                    "language": seg_lang,
                    "wav_path": str(out_wav.resolve()),
                    "sample_rate": existing_sr,
                    "duration_sec": round(dur, 3),
                    "gen_time_sec": 0.0,
                    "rtf": None,
                    "skipped": True,
                }
            )
            continue

        if args.seed is not None:
            seg_seed = args.seed + idx - 1
            torch.manual_seed(seg_seed)
            np.random.seed(seg_seed)

        print(
            f"[qwen_clone] ({idx}/{len(segments)}) Generating {seg_id} "
            f"({len(seg_text)} chars, lang={seg_lang})...",
            flush=True,
        )
        t_gen_start = time.perf_counter()
        wavs, sr = model.generate_voice_clone(
            text=seg_text,
            language=seg_lang,
            voice_clone_prompt=voice_clone_prompt,
            **gen_kwargs,
        )
        gen_time = time.perf_counter() - t_gen_start

        wav = np.asarray(wavs[0], dtype=np.float32)
        dur = len(wav) / float(sr)
        rtf = gen_time / dur if dur > 0 else float("inf")
        output_sr = output_sr or sr
        total_audio_sec += dur
        total_gen_sec += gen_time

        sf.write(str(out_wav), wav, sr)
        if args.concat:
            combined_chunks.append(wav)

        print(
            f"[qwen_clone] ({idx}/{len(segments)}) Wrote {out_wav.name} | "
            f"dur={dur:.2f}s | gen={gen_time:.2f}s | RTF={rtf:.2f}x",
            flush=True,
        )
        manifest_segments.append(
            {
                "id": seg_id,
                "text": seg_text,
                "language": seg_lang,
                "wav_path": str(out_wav.resolve()),
                "sample_rate": sr,
                "duration_sec": round(dur, 3),
                "gen_time_sec": round(gen_time, 3),
                "rtf": round(rtf, 3),
                "skipped": False,
            }
        )

    combined_path: Optional[str] = None
    if args.concat and combined_chunks and output_sr is not None:
        pause_samples = int(output_sr * max(0, args.pause_ms) / 1000.0)
        pieces: List[np.ndarray] = []
        for i, chunk in enumerate(combined_chunks):
            pieces.append(chunk)
            if i < len(combined_chunks) - 1 and pause_samples > 0:
                pieces.append(np.zeros(pause_samples, dtype=np.float32))
        merged = np.concatenate(pieces)
        combined_file = out_dir / "combined.wav"
        sf.write(str(combined_file), merged, output_sr)
        combined_path = str(combined_file.resolve())
        print(
            f"[qwen_clone] Wrote concatenated audio: {combined_file} "
            f"({len(merged) / output_sr:.2f}s)",
            flush=True,
        )

    overall_rtf = (total_gen_sec / total_audio_sec) if total_audio_sec > 0 else None
    manifest = {
        "model": args.model,
        "dtype": args.dtype,
        "threads": torch.get_num_threads(),
        "ref_audio": str(ref_audio_path.resolve()),
        "x_vector_only": args.x_vector_only,
        "load_time_sec": round(load_time, 3),
        "prompt_time_sec": round(prompt_time, 3),
        "total_audio_sec": round(total_audio_sec, 3),
        "total_gen_sec": round(total_gen_sec, 3),
        "overall_rtf": round(overall_rtf, 3) if overall_rtf is not None else None,
        "combined_wav": combined_path,
        "segments": manifest_segments,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(
        f"[qwen_clone] Done. Total audio={total_audio_sec:.2f}s, gen={total_gen_sec:.2f}s, "
        f"overall RTF={overall_rtf:.2f}x" if overall_rtf is not None else "[qwen_clone] Done.",
        flush=True,
    )
    print(f"[qwen_clone] Manifest: {manifest_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
