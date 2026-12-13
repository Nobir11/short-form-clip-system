#!/usr/bin/env python3
"""Measure and normalize loudness to a LUFS target (two-pass, clip-safe).

Part of the short-form-clip-system skill. Stdlib only; requires ffmpeg
and ffprobe on PATH. Loudness is the LAST step in the pipeline
(select -> silence-trim -> cut/reframe -> captions -> loudness).

Pass 1 measures integrated loudness / true peak / LRA with ffmpeg's
loudnorm analysis (print_format=json). Pass 2 normalizes:

  * Linear loudnorm with the measured_* values, but ONLY when it is
    provably safe: predicted true peak (measured TP + required gain)
    stays at or below the TP ceiling AND source LRA fits the target.
  * Otherwise a plain gain + alimiter=limit=0.89:level=false
    (level=false is mandatory: ffmpeg's alimiter otherwise auto-gains
    back up to 0 dBFS). The limiter catches the peaks the gain pushes
    over, instead of a dynamic loudnorm pass pumping or clipping.

The result is re-measured and before/after LUFS + true peak printed.
Audio is resampled to 48 kHz before encoding (loudnorm works at
192 kHz internally; AAC at high sample rates can clip on decode).
Video streams are stream-copied, never re-encoded.

Usage:
  python3 loudness.py clip.mp4 clip-final.mp4            # -14 LUFS
  python3 loudness.py voice.wav voice-norm.wav --target -16 --tp -1.5
  python3 loudness.py clip.mp4 --measure-only

Exit codes: 0 ok, 1 ffmpeg/verification failed, 2 bad input/usage.
"""

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type:format=duration", "-of", "json", path],
        capture_output=True, text=True)
    if out.returncode != 0:
        return None
    data = json.loads(out.stdout)
    types = [s.get("codec_type") for s in data.get("streams", [])]
    return {"duration": float(data.get("format", {}).get("duration", 0)),
            "has_video": "video" in types, "has_audio": "audio" in types}


def measure(path, target, tp, lra):
    """loudnorm analysis pass -> dict of floats (input_i, input_tp, ...)."""
    af = f"loudnorm=I={target:g}:TP={tp:g}:LRA={lra:g}:print_format=json"
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", af,
         "-f", "null", "-"],
        capture_output=True, text=True)
    blocks = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", result.stderr, re.S)
    if result.returncode != 0 or not blocks:
        tail = "\n".join(result.stderr.strip().splitlines()[-5:])
        raise RuntimeError(f"loudnorm analysis failed for {path}:\n{tail}")
    raw = json.loads(blocks[-1])
    measured = {}
    for key, value in raw.items():
        try:
            measured[key] = float(value)
        except (TypeError, ValueError):
            measured[key] = value  # e.g. normalization_type: "dynamic"
    return measured


def audio_codec_args(out_path):
    ext = os.path.splitext(out_path)[1].lower()
    return {".wav": ["-c:a", "pcm_s16le"],
            ".mp3": ["-c:a", "libmp3lame", "-b:a", "192k"],
            ".flac": ["-c:a", "flac"],
            ".ogg": ["-c:a", "libvorbis", "-b:a", "192k"]}.get(
                ext, ["-c:a", "aac", "-b:a", "192k"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="audio or video file")
    parser.add_argument("output", nargs="?", help="normalized output file")
    parser.add_argument("--target", type=float, default=-14.0,
                        help="integrated loudness target LUFS (default: -14)")
    parser.add_argument("--tp", type=float, default=-1.0,
                        help="true-peak ceiling dBTP (default: -1.0)")
    parser.add_argument("--lra", type=float, default=11.0,
                        help="loudness range target LU (default: 11)")
    parser.add_argument("--measure-only", action="store_true",
                        help="only measure and print, write nothing")
    args = parser.parse_args(argv)

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            print(f"error: {tool} not found on PATH", file=sys.stderr)
            return 2
    if not os.path.isfile(args.input):
        print(f"error: input file not found: {args.input}", file=sys.stderr)
        return 2
    if not args.measure_only and not args.output:
        parser.error("OUTPUT is required unless --measure-only is given")
    if args.output and os.path.abspath(args.output) == os.path.abspath(args.input):
        parser.error("OUTPUT must differ from INPUT (source media is read-only)")

    info = probe(args.input)
    if not info or not info["has_audio"]:
        print(f"error: no audio stream found in {args.input}", file=sys.stderr)
        return 2

    try:
        before = measure(args.input, args.target, args.tp, args.lra)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"before: {before['input_i']:.2f} LUFS integrated, "
          f"{before['input_tp']:.2f} dBTP true peak, "
          f"LRA {before['input_lra']:.2f} LU")
    if not math.isfinite(before["input_i"]):
        print("error: input measures as silence (-inf LUFS); nothing to normalize",
              file=sys.stderr)
        return 1
    if args.measure_only:
        return 0

    gain = args.target - before["input_i"]
    predicted_tp = before["input_tp"] + gain
    linear_safe = predicted_tp <= args.tp and before["input_lra"] <= args.lra
    if linear_safe:
        af = (f"loudnorm=I={args.target:g}:TP={args.tp:g}:LRA={args.lra:g}"
              f":measured_I={before['input_i']:.2f}"
              f":measured_TP={before['input_tp']:.2f}"
              f":measured_LRA={before['input_lra']:.2f}"
              f":measured_thresh={before['input_thresh']:.2f}"
              f":offset={before['target_offset']:.2f}:linear=true"
              f",aresample=48000")
        mode = (f"linear loudnorm (gain {gain:+.2f} dB, predicted TP "
                f"{predicted_tp:.2f} dBTP <= {args.tp:g})")
    else:
        limit = min(0.89, 10 ** (args.tp / 20))
        af = (f"volume={gain:.2f}dB,aresample=48000,"
              f"alimiter=limit={limit:.4f}:level=false")
        why = (f"predicted TP {predicted_tp:.2f} dBTP > {args.tp:g}"
               if predicted_tp > args.tp
               else f"source LRA {before['input_lra']:.2f} > target {args.lra:g}")
        mode = (f"gain+alimiter fallback (gain {gain:+.2f} dB, {why}; "
                f"linear loudnorm would clip/pump)")
    print(f"mode: {mode}")

    cmd = ["ffmpeg", "-y", "-hide_banner", "-i", args.input]
    if info["has_video"]:
        cmd += ["-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy"]
    else:
        cmd += ["-map", "0:a:0"]
    cmd += ["-af", af] + audio_codec_args(args.output) + ["-ar", "48000"]
    if os.path.splitext(args.output)[1].lower() in (".mp4", ".mov", ".m4a"):
        cmd += ["-movflags", "+faststart"]
    cmd.append(args.output)

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-5:])
        print(f"error: ffmpeg normalize failed:\n{tail}", file=sys.stderr)
        return 1

    try:
        after = measure(args.output, args.target, args.tp, args.lra)
    except RuntimeError as exc:
        print(f"error: verification measure failed: {exc}", file=sys.stderr)
        return 1
    print(f"after:  {after['input_i']:.2f} LUFS integrated, "
          f"{after['input_tp']:.2f} dBTP true peak, "
          f"LRA {after['input_lra']:.2f} LU")
    print(f"output: {args.output} ({os.path.getsize(args.output)} bytes)")
    if after["input_tp"] > args.tp + 0.5:
        print(f"error: verification failed: true peak {after['input_tp']:.2f} "
              f"dBTP exceeds ceiling {args.tp:g} by >0.5 dB", file=sys.stderr)
        return 1
    if abs(after["input_i"] - args.target) > 1.5:
        print(f"warning: integrated loudness {after['input_i']:.2f} LUFS is "
              f">1.5 LU from target {args.target:g} (limiter held peaks down)",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
