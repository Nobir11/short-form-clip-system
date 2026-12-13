#!/usr/bin/env python3
"""Mine ranked clip moments from a timestamped transcript.

Part of the short-form-clip-system skill. Stdlib only; no ffmpeg needed.

Parses .srt, .vtt, or plain timestamped transcripts:

  [00:12:31] We stopped posting daily and sales went up.
  00:12:31 We stopped posting daily and sales went up.

Cues are merged into 20-90s idea units, splitting on long gaps,
topic-shift cue phrases ("moving on", "next question", ...), and
sentence boundaries once a unit is long enough. Each unit is scored
with hook_score.score_segment (same directory) and the top moments
are written as a clip plan JSON that clip_cut.py can cut directly.
Extra fields (score, band, hook, breakdown) are ignored by clip_cut.py.

Usage:
  python3 transcript_moments.py episode.srt --input episode.mp4 \
      --top 8 --min-score 45 --out plan.json
  python3 clip_cut.py plan.json --outdir clips/

Exit codes: 0 ok, 1 no moment passed the filters, 2 bad input/usage.
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from hook_score import band, score_segment
except ImportError as exc:  # pragma: no cover - broken install
    print(f"error: cannot import hook_score.py next to this script: {exc}",
          file=sys.stderr)
    raise SystemExit(2)

TOPIC_CUES = (
    "moving on", "next question", "next topic", "another thing",
    "let's talk about", "lets talk about", "switching gears",
    "on a different note", "new topic", "question from",
    "let me ask you", "talk about", "back to",
)
TAG_RE = re.compile(r"<[^>]+>")
TIMING_RE = re.compile(
    r"(\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d{1,3})?)\s*-->\s*"
    r"(\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d{1,3})?)")
PLAIN_RE = re.compile(
    r"^\[?(\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d{1,3})?)\]?\s*[-:]?\s+(.*)$")


def parse_timestamp(value):
    """'HH:MM:SS.mmm' / 'MM:SS,mmm' -> seconds (float)."""
    parts = value.strip().replace(",", ".").split(":")
    nums = [float(p) for p in parts]
    if len(nums) == 2:
        return nums[0] * 60 + nums[1]
    if len(nums) == 3:
        return nums[0] * 3600 + nums[1] * 60 + nums[2]
    raise ValueError(f"invalid timestamp: {value!r}")


def format_timestamp(seconds):
    seconds = max(0.0, seconds)
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{int(hours):02d}:{int(minutes):02d}:{secs:06.3f}"


def clean_text(text):
    text = TAG_RE.sub("", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&")
    return " ".join(text.split())


def parse_cued(text):
    """Parse SRT/VTT cue blocks into [{start, end, text}]."""
    cues = []
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n"))
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines or lines[0].startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            continue
        timing_at = next((i for i, ln in enumerate(lines) if "-->" in ln), None)
        if timing_at is None:
            continue
        match = TIMING_RE.search(lines[timing_at])
        if not match:
            continue
        body = clean_text(" ".join(lines[timing_at + 1:]))
        if not body:
            continue
        cues.append({
            "start": parse_timestamp(match.group(1)),
            "end": parse_timestamp(match.group(2)),
            "text": body,
        })
    return cues


def parse_plain(text):
    """Parse '[00:12:31] text' / '00:12:31 text' lines into cues."""
    cues = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        match = PLAIN_RE.match(line)
        if match:
            cues.append({"start": parse_timestamp(match.group(1)),
                         "end": None, "text": clean_text(match.group(2))})
        elif cues:  # continuation line belongs to the previous cue
            cues[-1]["text"] = clean_text(cues[-1]["text"] + " " + line)
    for i, cue in enumerate(cues):
        if i + 1 < len(cues):
            cue["end"] = cues[i + 1]["start"]
        else:  # estimate last cue: ~2.5 words/sec, at least 2s
            cue["end"] = cue["start"] + max(2.0, len(cue["text"].split()) / 2.5)
    return [c for c in cues if c["text"]]


def parse_transcript(path):
    with open(path, encoding="utf-8-sig") as fh:
        text = fh.read()
    ext = os.path.splitext(path)[1].lower()
    if ext in (".srt", ".vtt") or "-->" in text:
        cues = parse_cued(text)
    else:
        cues = parse_plain(text)
    cues.sort(key=lambda c: c["start"])
    for cue in cues:
        if cue["end"] is None or cue["end"] <= cue["start"]:
            cue["end"] = cue["start"] + 2.0
    return cues


def is_topic_shift(text):
    lower = text.lower().lstrip(" -")
    return any(lower.startswith(cue) for cue in TOPIC_CUES)


def segment_cues(cues, min_len=20.0, max_len=90.0, gap=2.5):
    """Merge cues into idea units of roughly min_len..max_len seconds."""
    segments, current = [], []

    def duration(group):
        return group[-1]["end"] - group[0]["start"] if group else 0.0

    def flush():
        nonlocal current
        if current:
            segments.append(current)
            current = []

    for cue in cues:
        if current:
            cur_dur = duration(current)
            silence_gap = cue["start"] - current[-1]["end"]
            would_be = cue["end"] - current[0]["start"]
            sentence_end = current[-1]["text"].rstrip().endswith((".", "?", "!"))
            if would_be > max_len and cur_dur >= min_len:
                flush()  # hard cap: never exceed max_len if avoidable
            elif silence_gap >= gap and cur_dur >= min_len:
                flush()  # long pause after a complete unit
            elif silence_gap >= max(gap * 2, 5.0) and cur_dur >= 8.0:
                flush()  # very long pause = topic break even if short
            elif is_topic_shift(cue["text"]) and cur_dur >= min_len:
                flush()
            elif cur_dur >= 45.0 and sentence_end and silence_gap >= 1.0:
                flush()  # long enough; prefer a clean sentence boundary
        current.append(cue)
    flush()

    # Merge a too-short tail/segment into a neighbour when it fits.
    merged = []
    for group in segments:
        if (merged and duration(group) < min_len
                and group[-1]["end"] - merged[-1][0]["start"] <= max_len):
            merged[-1].extend(group)
        else:
            merged.append(group)
    if len(merged) >= 2 and duration(merged[0]) < min_len:
        combined = merged[0][-1]["end"]  # try folding a short head forward
        if merged[1][-1]["end"] - merged[0][0]["start"] <= max_len and combined:
            merged[1] = merged[0] + merged[1]
            merged.pop(0)

    moments = []
    for group in merged:
        text = " ".join(c["text"] for c in group)
        first = re.split(r"(?<=[.!?])\s+", text.strip())[0]
        moments.append({
            "start": group[0]["start"],
            "end": group[-1]["end"],
            "text": text,
            "hook": first,
        })
    return moments


def slugify(text, max_words=5):
    words = re.findall(r"[a-z0-9]+", text.lower())[:max_words]
    return "-".join(words) or "moment"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("transcript", help=".srt, .vtt, or plain timestamped transcript")
    parser.add_argument("--input", dest="media",
                        help="media file the plan will cut (required with --out)")
    parser.add_argument("--top", type=int, default=10, help="max moments to keep (default: 10)")
    parser.add_argument("--min-score", type=float, default=0,
                        help="drop moments scoring below this (default: 0)")
    parser.add_argument("--out", help="write clip plan JSON here (clip_cut.py compatible)")
    parser.add_argument("--min-len", type=float, default=20.0, help="min moment seconds (default: 20)")
    parser.add_argument("--max-len", type=float, default=90.0, help="max moment seconds (default: 90)")
    parser.add_argument("--gap", type=float, default=2.5,
                        help="silence gap (s) that splits units (default: 2.5)")
    parser.add_argument("--no-vertical", action="store_true",
                        help="plan clips without the 1080x1920 vertical reframe")
    args = parser.parse_args(argv)

    if args.out and not args.media:
        parser.error("--input MEDIA is required when --out is used "
                     "(clip_cut.py needs to know what to cut)")
    if args.top < 1 or args.min_len <= 0 or args.max_len < args.min_len:
        parser.error("--top must be >= 1 and 0 < --min-len <= --max-len")

    try:
        cues = parse_transcript(args.transcript)
    except OSError as exc:
        print(f"error: cannot read transcript: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"error: cannot parse transcript: {exc}", file=sys.stderr)
        return 2
    if not cues:
        print("error: no timestamped cues found in transcript", file=sys.stderr)
        return 2

    moments = segment_cues(cues, args.min_len, args.max_len, args.gap)
    for moment in moments:
        total, breakdown = score_segment(moment["text"])
        moment["score"] = total
        moment["band"] = band(total)
        moment["breakdown"] = {k: v[0] for k, v in breakdown.items()}
        moment["reasons"] = [r for v in breakdown.values() for r in v[2]]

    ranked = sorted((m for m in moments if m["score"] >= args.min_score),
                    key=lambda m: (-m["score"], m["start"]))[:args.top]
    print(f"{len(cues)} cues -> {len(moments)} moments; "
          f"{len(ranked)} kept (top {args.top}, min-score {args.min_score:g})")
    print(f"{'#':>3} {'score':>5}  {'start':>12} {'end':>12} {'dur':>6}  hook candidate")
    for i, m in enumerate(ranked, 1):
        hook = m["hook"] if len(m["hook"]) <= 72 else m["hook"][:69] + "..."
        print(f"{i:>3} {m['score']:>5}  {format_timestamp(m['start']):>12} "
              f"{format_timestamp(m['end']):>12} {m['end'] - m['start']:>5.1f}s  {hook}")

    if not ranked:
        print("error: no moment passed the filters; lower --min-score",
              file=sys.stderr)
        return 1

    if args.out:
        plan = {
            "input": args.media,
            "clips": [
                {
                    "name": f"clip-{i:02d}-{slugify(m['hook'])}",
                    "start": format_timestamp(m["start"]),
                    "end": format_timestamp(m["end"]),
                    "vertical": not args.no_vertical,
                    "score": m["score"],
                    "band": m["band"],
                    "hook": m["hook"],
                    "breakdown": m["breakdown"],
                    "reasons": m["reasons"],
                }
                for i, m in enumerate(ranked, 1)
            ],
        }
        try:
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump(plan, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
        except OSError as exc:
            print(f"error: cannot write plan: {exc}", file=sys.stderr)
            return 2
        print(f"plan written: {args.out} ({len(ranked)} clips) "
              f"-> cut with: python3 clip_cut.py {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
