#!/usr/bin/env python3
"""Detect silence and build (or apply) a keep-segments trim plan.

Part of the short-form-clip-system skill. Stdlib only; requires ffmpeg
and ffprobe on PATH. Run this BEFORE captioning: trimming shifts every
timestamp after the first cut.

Uses ffmpeg silencedetect, inverts the silences into keep-segments,
and pads each keep-segment by --padding seconds into the neighbouring
silence so word onsets/tails are not clipped.

Usage:
  # plan only: JSON to stdout, summary to stderr
  python3 silence_trim.py raw.mp4 > trim-plan.json
  # plan to a file, summary to stdout
  python3 silence_trim.py raw.mp4 --plan trim-plan.json
  # apply: write the trimmed media directly (concat filter, re-encode)
  python3 silence_trim.py raw.mp4 --apply trimmed.mp4 --plan trim-plan.json

The plan JSON also carries a clip_cut.py-compatible "clips" list
(one clip per keep-segment) if you would rather cut segments apart.

Exit codes: 0 ok, 1 ffmpeg failed / nothing but silence, 2 bad input.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

SILENCE_START_RE = re.compile(r"silence_start:\s*([-\d.]+)")
SILENCE_END_RE = re.compile(r"silence_end:\s*([-\d.]+)\s*\|\s*silence_duration:\s*([-\d.]+)")


def probe(path):
    """Return {'duration': float, 'has_video': bool, 'has_audio': bool} or None."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type:format=duration", "-of", "json", path],
        capture_output=True, text=True)
    if out.returncode != 0:
        return None
    data = json.loads(out.stdout)
    types = [s.get("codec_type") for s in data.get("streams", [])]
    return {
        "duration": float(data.get("format", {}).get("duration", 0)),
        "has_video": "video" in types,
        "has_audio": "audio" in types,
    }


def detect_silences(path, noise_db, min_duration):
    """Run silencedetect; return [(start, end), ...] in seconds."""
    cmd = ["ffmpeg", "-hide_banner", "-i", path,
           "-af", f"silencedetect=noise={noise_db:g}dB:d={min_duration:g}",
           "-f", "null", "-"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-5:])
        raise RuntimeError(f"ffmpeg silencedetect failed:\n{tail}")
    silences, pending_start = [], None
    for line in result.stderr.splitlines():
        start = SILENCE_START_RE.search(line)
        end = SILENCE_END_RE.search(line)
        if start:
            pending_start = float(start.group(1))
        elif end and pending_start is not None:
            silences.append((max(0.0, pending_start), float(end.group(1))))
            pending_start = None
    return silences, pending_start  # pending = silence running to EOF


def keep_segments(silences, duration, padding):
    """Invert silences into padded, merged keep-segments."""
    keeps, cursor = [], 0.0
    for start, end in silences:
        if start > cursor:
            keeps.append([cursor, start])
        cursor = max(cursor, end)
    if cursor < duration:
        keeps.append([cursor, duration])

    padded = []
    for start, end in keeps:
        start = max(0.0, start - padding)
        end = min(duration, end + padding)
        if padded and start <= padded[-1][1]:  # padding bridged the gap
            padded[-1][1] = max(padded[-1][1], end)
        elif end - start >= 0.05:
            padded.append([start, end])
    return [(round(s, 3), round(e, 3)) for s, e in padded]


def apply_trim(path, out_path, keeps, info):
    """Concat the keep-segments into out_path (re-encode)."""
    filters, labels = [], []
    for i, (start, end) in enumerate(keeps):
        if info["has_video"]:
            filters.append(f"[0:v]trim=start={start:.3f}:end={end:.3f},"
                           f"setpts=PTS-STARTPTS[v{i}]")
        if info["has_audio"]:
            filters.append(f"[0:a]atrim=start={start:.3f}:end={end:.3f},"
                           f"asetpts=PTS-STARTPTS[a{i}]")
        labels.append((f"[v{i}]" if info["has_video"] else "")
                      + (f"[a{i}]" if info["has_audio"] else ""))
    n = len(keeps)
    filters.append("".join(labels)
                   + f"concat=n={n}:v={1 if info['has_video'] else 0}"
                     f":a={1 if info['has_audio'] else 0}"
                   + ("[vout]" if info["has_video"] else "")
                   + ("[aout]" if info["has_audio"] else ""))

    cmd = ["ffmpeg", "-y", "-hide_banner", "-i", path,
           "-filter_complex", ";".join(filters)]
    if info["has_video"]:
        cmd += ["-map", "[vout]", "-c:v", "libx264", "-preset", "medium",
                "-crf", "19", "-pix_fmt", "yuv420p"]
    if info["has_audio"]:
        ext = os.path.splitext(out_path)[1].lower()
        codec = {".wav": ["-c:a", "pcm_s16le"],
                 ".mp3": ["-c:a", "libmp3lame", "-b:a", "192k"],
                 ".flac": ["-c:a", "flac"]}.get(
                     ext, ["-c:a", "aac", "-b:a", "160k"])
        cmd += ["-map", "[aout]"] + codec + ["-ar", "48000"]
    if os.path.splitext(out_path)[1].lower() in (".mp4", ".mov", ".m4a"):
        cmd += ["-movflags", "+faststart"]
    cmd.append(out_path)

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-5:])
        raise RuntimeError(f"ffmpeg concat failed:\n{tail}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="audio or video file to scan")
    parser.add_argument("--noise", type=float, default=-35.0,
                        help="silence threshold in dB (default: -35)")
    parser.add_argument("--min-duration", type=float, default=0.6,
                        help="minimum silence length in seconds (default: 0.6)")
    parser.add_argument("--padding", type=float, default=0.15,
                        help="seconds kept into each silence edge (default: 0.15)")
    parser.add_argument("--plan", help="write trim plan JSON to this file")
    parser.add_argument("--apply", metavar="OUTPUT",
                        help="also write the trimmed media to OUTPUT")
    args = parser.parse_args(argv)

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            print(f"error: {tool} not found on PATH", file=sys.stderr)
            return 2
    if not os.path.isfile(args.input):
        print(f"error: input file not found: {args.input}", file=sys.stderr)
        return 2
    if args.min_duration <= 0 or args.padding < 0:
        parser.error("--min-duration must be > 0 and --padding >= 0")

    info = probe(args.input)
    if not info or info["duration"] <= 0:
        print(f"error: ffprobe could not read {args.input}", file=sys.stderr)
        return 2
    if not info["has_audio"]:
        print("error: input has no audio stream to scan for silence",
              file=sys.stderr)
        return 2

    try:
        silences, open_start = detect_silences(
            args.input, args.noise, args.min_duration)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if open_start is not None:  # silence runs to end of file
        silences.append((max(0.0, open_start), info["duration"]))

    keeps = keep_segments(silences, info["duration"], args.padding)
    kept = sum(e - s for s, e in keeps)
    plan = {
        "input": args.input,
        "duration": round(info["duration"], 3),
        "noise_db": args.noise,
        "min_duration": args.min_duration,
        "padding": args.padding,
        "silences": [{"start": round(s, 3), "end": round(e, 3),
                      "duration": round(e - s, 3)} for s, e in silences],
        "keep": [{"start": s, "end": e, "duration": round(e - s, 3)}
                 for s, e in keeps],
        "kept_seconds": round(kept, 3),
        "removed_seconds": round(info["duration"] - kept, 3),
        "clips": [{"name": f"keep-{i:02d}", "start": s, "end": e,
                   "vertical": False}
                  for i, (s, e) in enumerate(keeps, 1)],
    }

    # Summary goes to stderr when stdout is carrying the plan JSON.
    summary_out = sys.stderr if not (args.plan or args.apply) else sys.stdout
    print(f"input: {args.input} ({info['duration']:.2f}s)", file=summary_out)
    print(f"silences >= {args.min_duration:g}s below {args.noise:g} dB: "
          f"{len(silences)}", file=summary_out)
    for s, e in silences:
        print(f"  silence {s:8.3f} -> {e:8.3f}  ({e - s:.2f}s)", file=summary_out)
    print(f"keep-segments: {len(keeps)} totalling {kept:.2f}s "
          f"(removed {info['duration'] - kept:.2f}s, padding {args.padding:g}s)",
          file=summary_out)

    if not keeps:
        print("error: entire file is silence at this threshold; "
              "raise --noise (e.g. -45) or check the input", file=sys.stderr)
        return 1

    if args.plan:
        try:
            with open(args.plan, "w", encoding="utf-8") as fh:
                json.dump(plan, fh, indent=2)
                fh.write("\n")
        except OSError as exc:
            print(f"error: cannot write plan: {exc}", file=sys.stderr)
            return 2
        print(f"plan written: {args.plan}")
    elif not args.apply:
        json.dump(plan, sys.stdout, indent=2)
        print()

    if args.apply:
        try:
            apply_trim(args.input, args.apply, keeps, info)
        except RuntimeError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        after = probe(args.apply)
        after_dur = after["duration"] if after else kept
        print(f"trimmed: {args.apply}")
        print(f"duration before: {info['duration']:.2f}s")
        print(f"duration after:  {after_dur:.2f}s "
              f"(removed {info['duration'] - after_dur:.2f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
