#!/usr/bin/env python3
"""Cut short-form clips from a long recording using a clip plan JSON.

Part of the short-form-clip-system skill. Stdlib only; requires ffmpeg
(and ffprobe for verification output) on PATH.

Plan format:
{
  "input": "podcast-ep42.mp4",
  "clips": [
    {
      "name": "clip-01-posting-daily",
      "start": "00:12:31.200",   // HH:MM:SS.mmm or seconds (float)
      "end":   "00:13:14.800",
      "vertical": true,          // optional: 1080x1920 blurred-bg reframe
      "captions": "clip-01.srt"  // optional: burn in subtitles
    }
  ]
}

Usage:
  python3 clip_cut.py plan.json [--outdir clips/] [--dry-run]

Each clip is cut frame-accurately (re-encoded), optionally reframed to
1080x1920 with a blurred background fill (never stretched), optionally
with .srt captions burned in. Output: <outdir>/<name>.mp4
(H.264 + AAC, faststart).
"""

import argparse
import json
import os
import shutil
import subprocess
import sys


def parse_time(value):
    """Accept seconds (number) or 'HH:MM:SS.mmm' / 'MM:SS.mmm' strings."""
    if isinstance(value, (int, float)):
        return float(value)
    parts = str(value).strip().split(":")
    try:
        nums = [float(p) for p in parts]
    except ValueError:
        raise ValueError(f"invalid timestamp: {value!r}")
    if len(nums) == 1:
        return nums[0]
    if len(nums) == 2:
        return nums[0] * 60 + nums[1]
    if len(nums) == 3:
        return nums[0] * 3600 + nums[1] * 60 + nums[2]
    raise ValueError(f"invalid timestamp: {value!r}")


def escape_filter_path(path):
    """Escape a path for use inside an ffmpeg filter argument."""
    return (
        os.path.abspath(path)
        .replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
    )


def build_command(input_path, clip, out_path):
    start = parse_time(clip["start"])
    end = parse_time(clip["end"])
    if end <= start:
        raise ValueError(
            f"clip {clip.get('name', '?')}: end ({end}) must be after start ({start})"
        )
    duration = end - start

    filters = []
    if clip.get("vertical"):
        # Blurred-background fill to 1080x1920: background = scaled+cropped
        # + blurred copy; foreground = scaled to fit width, centered.
        filters.append(
            "[0:v]split=2[bg][fg];"
            "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,boxblur=20:5[bgb];"
            "[fg]scale=1080:-2[fgs];"
            "[bgb][fgs]overlay=(W-w)/2:(H-h)/2[v]"
        )
        video_label = "[v]"
    else:
        video_label = "[0:v]"

    if clip.get("captions"):
        sub = escape_filter_path(clip["captions"])
        style = (
            "FontName=DejaVu Sans,FontSize=16,Bold=1,"
            "PrimaryColour=&HFFFFFF,OutlineColour=&H000000,Outline=2,"
            "Alignment=2,MarginV=140"
        )
        filters.append(f"{video_label}subtitles='{sub}':force_style='{style}'[vout]")
        video_label = "[vout]"

    cmd = [
        "ffmpeg", "-y",
        "-ss", f"{start:.3f}",
        "-i", input_path,
        "-t", f"{duration:.3f}",
    ]
    if filters:
        cmd += ["-filter_complex", ";".join(filters), "-map", video_label, "-map", "0:a?"]
    cmd += [
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-movflags", "+faststart",
        out_path,
    ]
    return cmd, duration


def probe(path):
    """Return (duration_seconds, width, height) via ffprobe, or None."""
    if not shutil.which("ffprobe"):
        return None
    out = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height:format=duration",
            "-of", "json", path,
        ],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        return None
    data = json.loads(out.stdout)
    stream = (data.get("streams") or [{}])[0]
    duration = float(data.get("format", {}).get("duration", 0))
    return duration, stream.get("width"), stream.get("height")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plan", help="clip plan JSON file")
    parser.add_argument("--outdir", default="clips", help="output directory (default: clips)")
    parser.add_argument("--dry-run", action="store_true", help="print ffmpeg commands, do not run")
    args = parser.parse_args(argv)

    if not shutil.which("ffmpeg"):
        print("error: ffmpeg not found on PATH", file=sys.stderr)
        return 2

    try:
        with open(args.plan, encoding="utf-8") as fh:
            plan = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read plan: {exc}", file=sys.stderr)
        return 2

    input_path = plan.get("input")
    clips = plan.get("clips") or []
    if not input_path or not clips:
        print("error: plan needs 'input' and a non-empty 'clips' list", file=sys.stderr)
        return 2
    if not args.dry_run and not os.path.isfile(input_path):
        print(f"error: input file not found: {input_path}", file=sys.stderr)
        return 2

    os.makedirs(args.outdir, exist_ok=True)
    failures = 0
    for clip in clips:
        name = clip.get("name") or "clip"
        out_path = os.path.join(args.outdir, f"{name}.mp4")
        if clip.get("captions") and not args.dry_run and not os.path.isfile(clip["captions"]):
            print(f"[{name}] error: captions file not found: {clip['captions']}", file=sys.stderr)
            failures += 1
            continue
        try:
            cmd, duration = build_command(input_path, clip, out_path)
        except (KeyError, ValueError) as exc:
            print(f"[{name}] error: {exc}", file=sys.stderr)
            failures += 1
            continue
        if args.dry_run:
            print(f"[{name}] " + " ".join(cmd))
            continue
        print(f"[{name}] cutting {duration:.1f}s -> {out_path}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            tail = "\n".join(result.stderr.strip().splitlines()[-5:])
            print(f"[{name}] ffmpeg failed:\n{tail}", file=sys.stderr)
            failures += 1
            continue
        info = probe(out_path)
        if info:
            dur, width, height = info
            print(f"[{name}] done: {dur:.2f}s, {width}x{height}, {os.path.getsize(out_path)} bytes")
        else:
            print(f"[{name}] done: {os.path.getsize(out_path)} bytes")

    if failures:
        print(f"{failures} clip(s) failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
