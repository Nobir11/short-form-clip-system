#!/usr/bin/env python3
"""Convert .srt captions to styled .ass for 1080x1920 short-form video.

Part of the short-form-clip-system skill. Stdlib only; no ffmpeg needed
to convert (a burn-in command is printed as a hint).

Platform presets keep captions inside each app's safe zone on a
1080x1920 canvas (bottom-center alignment, so MarginV is the distance
from the frame bottom to the caption block's bottom edge):

  preset     top  bottom  right  left   MarginV  MarginL  MarginR
  universal  250    480    150    60       520       60      150
  tiktok     260    500    170    50       540       50      170
  reels      280    560    160    50       600       50      160
  shorts     240    460    150    60       500       60      150

Universal puts the caption band at roughly y 1190-1400: clear of the
bottom description/CTA overlay and the right-hand action rail.
Safe zones are approximations of current app UI; verify on a device.

Style: bold sans, white fill, black outline + soft shadow.
--karaoke adds per-word \\k timing (words split evenly across the cue;
the sweep fills white -> orange). --highlight-words colors named words
orange #FF6A00 (ASS BGR &H00006AFF).

Caption AFTER silence-trimming/cutting, or timestamps will drift.

Usage:
  python3 caption_style.py clip.srt --platform universal
  python3 caption_style.py clip.srt --platform tiktok --karaoke \
      --highlight-words "never,3x,sales" --out clip.ass

Exit codes: 0 ok, 2 bad input/usage.
"""

import argparse
import os
import re
import sys

# top/bottom/right/left = protected UI bands (px on 1080x1920);
# MarginV/L/R are the ASS style margins that respect them.
PRESETS = {
    "universal": {"top": 250, "bottom": 480, "right": 150, "left": 60,
                  "margin_v": 520, "margin_l": 60, "margin_r": 150},
    "tiktok":    {"top": 260, "bottom": 500, "right": 170, "left": 50,
                  "margin_v": 540, "margin_l": 50, "margin_r": 170},
    "reels":     {"top": 280, "bottom": 560, "right": 160, "left": 50,
                  "margin_v": 600, "margin_l": 50, "margin_r": 160},
    "shorts":    {"top": 240, "bottom": 460, "right": 150, "left": 60,
                  "margin_v": 500, "margin_l": 60, "margin_r": 150},
}
ORANGE_ASS = "&H00006AFF"   # #FF6A00 in ASS &HAABBGGRR byte order
WHITE_ASS = "&H00FFFFFF"
TIMING_RE = re.compile(
    r"(\d{1,2}:\d{2}:\d{2}[.,]\d{1,3})\s*-->\s*(\d{1,2}:\d{2}:\d{2}[.,]\d{1,3})")
TAG_RE = re.compile(r"<[^>]+>")


def parse_srt_time(value):
    hours, minutes, rest = value.replace(",", ".").split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(rest)


def format_ass_time(seconds):
    """ASS timestamps are H:MM:SS.cc (centiseconds)."""
    seconds = max(0.0, seconds)
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{int(hours)}:{int(minutes):02d}:{secs:05.2f}"


def parse_srt(text):
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        timing_at = next((i for i, ln in enumerate(lines) if "-->" in ln), None)
        if timing_at is None:
            continue
        match = TIMING_RE.search(lines[timing_at])
        if not match:
            continue
        body_lines = [TAG_RE.sub("", ln).strip()
                      for ln in lines[timing_at + 1:]]
        body_lines = [ln for ln in body_lines if ln]
        if not body_lines:
            continue
        cues.append({"start": parse_srt_time(match.group(1)),
                     "end": parse_srt_time(match.group(2)),
                     "lines": body_lines})
    cues.sort(key=lambda c: c["start"])
    return cues


def escape_ass(text):
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def style_cue(cue, karaoke, highlight):
    """Build the ASS dialogue text for one cue."""
    words = " ".join(cue["lines"]).split()
    if not words:
        return ""
    duration_cs = max(1, round((cue["end"] - cue["start"]) * 100))
    base, remainder = divmod(duration_cs, len(words))
    parts = []
    for i, word in enumerate(words):
        tags = ""
        if karaoke:
            tags += f"\\k{base + (1 if i < remainder else 0)}"
        bare = re.sub(r"^[^\w]+|[^\w]+$", "", word).lower()
        if bare and bare in highlight:
            tags += f"\\c{ORANGE_ASS}"
            reset = f"{{\\c{ORANGE_ASS if karaoke else WHITE_ASS}}}"
        else:
            reset = ""
        prefix = f"{{{tags}}}" if tags else ""
        parts.append(prefix + escape_ass(word) + reset)
    return " ".join(parts)


def build_ass(cues, preset_name, font, font_size, karaoke, highlight):
    preset = PRESETS[preset_name]
    # Karaoke sweep: SecondaryColour (unsung) -> PrimaryColour (sung).
    # Plain captions just use PrimaryColour, so keep it white there.
    primary = ORANGE_ASS if karaoke else WHITE_ASS
    secondary = WHITE_ASS if karaoke else ORANGE_ASS
    header = f"""[Script Info]
Title: short-form captions ({preset_name})
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,{font},{font_size},{primary},{secondary},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,{preset['margin_l']},{preset['margin_r']},{preset['margin_v']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for cue in cues:
        text = style_cue(cue, karaoke, highlight)
        events.append(
            f"Dialogue: 0,{format_ass_time(cue['start'])},"
            f"{format_ass_time(cue['end'])},Caption,,0,0,0,,{text}")
    return header + "\n".join(events) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="input .srt file")
    parser.add_argument("--platform", choices=sorted(PRESETS), default="universal",
                        help="safe-zone preset (default: universal)")
    parser.add_argument("--out", help="output .ass path (default: input name, .ass)")
    parser.add_argument("--font", default="DejaVu Sans",
                        help="font family name (default: DejaVu Sans)")
    parser.add_argument("--font-size", type=int, default=64,
                        help="font size on the 1080x1920 canvas (default: 64)")
    parser.add_argument("--karaoke", action="store_true",
                        help="per-word \\k emphasis sweep (white -> orange)")
    parser.add_argument("--highlight-words", default="",
                        help="comma-separated words to color orange #FF6A00")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.input):
        print(f"error: input file not found: {args.input}", file=sys.stderr)
        return 2
    if args.font_size < 24:
        parser.error("--font-size below 24 is unreadable on 1080x1920")

    try:
        with open(args.input, encoding="utf-8-sig") as fh:
            cues = parse_srt(fh.read())
    except OSError as exc:
        print(f"error: cannot read captions: {exc}", file=sys.stderr)
        return 2
    if not cues:
        print("error: no cues found; is this a valid .srt file?", file=sys.stderr)
        return 2

    highlight = {w.strip().lower() for w in args.highlight_words.split(",")
                 if w.strip()}
    out_path = args.out or os.path.splitext(args.input)[0] + ".ass"
    ass = build_ass(cues, args.platform, args.font, args.font_size,
                    args.karaoke, highlight)
    try:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(ass)
    except OSError as exc:
        print(f"error: cannot write .ass: {exc}", file=sys.stderr)
        return 2

    preset = PRESETS[args.platform]
    print(f"wrote {out_path}: {len(cues)} cues, platform={args.platform}, "
          f"PlayRes 1080x1920, MarginV={preset['margin_v']} "
          f"MarginL={preset['margin_l']} MarginR={preset['margin_r']}"
          + (", karaoke on" if args.karaoke else "")
          + (f", highlight={sorted(highlight)}" if highlight else ""))
    print("burn in with:")
    print(f"  ffmpeg -i input.mp4 -vf \"ass='{out_path}'\" "
          f"-c:a copy output.mp4")
    return 0


if __name__ == "__main__":
    sys.exit(main())
