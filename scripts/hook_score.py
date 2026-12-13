#!/usr/bin/env python3
"""Heuristic first-pass scorer for transcript segments.

Part of the short-form-clip-system skill. Stdlib only.

This is a sieve, not the judge: it ranks candidate segments from a long
transcript so a human/agent can apply the full Hook Score rubric
(references/hook-score-rubric.md) to the top candidates. Signals are
text heuristics mapped onto the rubric's criteria; the final score in a
clip package must come from the rubric, with reasons.

Usage:
  python3 hook_score.py "segment text..."
  python3 hook_score.py --file segments.txt     # one segment per line,
                                                # or blank-line separated
  echo "segment text" | python3 hook_score.py -

Output per segment: total (0-100), band, per-criterion points, reasons.
"""

import argparse
import re
import sys

FILLER_OPENERS = ("so ", "um", "uh", "yeah", "well,", "you know", "like,")
CONTRAST_WORDS = (
    "but", "instead", "actually", "wrong", "mistake", "never", "stop",
    "down", "worse", "failed", "killed", "nobody", "everyone thinks",
)
OPEN_LOOP_PHRASES = (
    "here's why", "the reason", "what happened", "turns out", "secret",
    "nobody tells", "the third", "one thing", "before you",
)
EMOTION_WORDS = (
    "burned out", "afraid", "embarrassing", "lost", "fired", "broke",
    "cried", "angry", "relief", "surprised", "shocked", "proud",
    "scared", "panic", "dream", "hate", "love",
)
GENERIC_PHRASES = (
    "consistency is", "provide value", "builds trust", "show up",
    "at the end of the day", "leverage", "synergy", "game changer",
    "in today's world", "it's important to",
)
CALLOUT_PATTERNS = (
    r"\bif you\b", r"\bstop doing\b", r"\byou're\b", r"\byour\b",
)


def first_sentence(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return parts[0] if parts else text.strip()


def score_segment(text):
    """Return (total, breakdown dict criterion -> (points, max, reasons))."""
    text = " ".join(text.split())
    lower = text.lower()
    first = first_sentence(text)
    first_lower = first.lower()
    words = text.split()
    breakdown = {}

    # --- Hook strength (25) ---
    pts, reasons = 6, []
    if first_lower.startswith(FILLER_OPENERS):
        pts -= 3
        reasons.append("filler opener")
    if any(w in first_lower for w in CONTRAST_WORDS):
        pts += 7
        reasons.append("contrast/negation in first sentence")
    if re.search(r"\d", first):
        pts += 5
        reasons.append("number in first sentence")
    if "?" in first:
        pts += 4
        reasons.append("question hook")
    if any(p in lower for p in OPEN_LOOP_PHRASES):
        pts += 4
        reasons.append("open-loop phrase")
    if any(re.search(p, first_lower) for p in CALLOUT_PATTERNS):
        pts += 3
        reasons.append("direct audience call-out")
    if len(first.split()) > 22:
        pts -= 3
        reasons.append("first sentence too long to land in 3s")
    breakdown["hook"] = (max(0, min(25, pts)), 25, reasons)

    # --- Standalone clarity (20) ---
    pts, reasons = 14, []
    if re.search(r"\b(like i said|as i mentioned|earlier|that thing)\b", lower):
        pts -= 6
        reasons.append("references prior context")
    if re.match(r"^(he|she|they|it|that)\b", first_lower):
        pts -= 4
        reasons.append("opens with unresolved pronoun")
    if 25 <= len(words) <= 140:
        pts += 4
        reasons.append("clip-length word count")
    elif len(words) > 220:
        pts -= 4
        reasons.append("too long for one clip")
    breakdown["clarity"] = (max(0, min(20, pts)), 20, reasons)

    # --- Payoff density (20) ---
    pts, reasons = 8, []
    numbers = re.findall(r"\$?\d[\d,]*\.?\d*\s*(?:%|x|k|orders|days|weeks|months|years|hours|clients|followers|views)?", lower)
    if len(numbers) >= 2:
        pts += 6
        reasons.append(f"{len(numbers)} concrete figures")
    elif numbers:
        pts += 3
        reasons.append("one concrete figure")
    if re.search(r"\b(because|so we|that's why|the result|doubled|tripled|grew|dropped)\b", lower):
        pts += 4
        reasons.append("cause/result structure")
    generic_hits = [g for g in GENERIC_PHRASES if g in lower]
    if generic_hits:
        pts -= 3 * len(generic_hits)
        reasons.append(f"generic phrasing: {', '.join(generic_hits)}")
    breakdown["payoff"] = (max(0, min(20, pts)), 20, reasons)

    # --- Emotion / tension (15) ---
    pts, reasons = 5, []
    hits = [w for w in EMOTION_WORDS if w in lower]
    if hits:
        pts += min(8, 3 * len(hits))
        reasons.append(f"emotion words: {', '.join(hits)}")
    if "!" in text:
        pts += 2
        reasons.append("exclamatory delivery marker")
    breakdown["emotion"] = (max(0, min(15, pts)), 15, reasons)

    # --- Specificity (10) ---
    pts, reasons = 2, []
    if re.search(r"\$\s?\d", text):
        pts += 3
        reasons.append("money figure")
    if re.search(r"\b\d+\s*(days|weeks|months|years|hours|minutes)\b", lower):
        pts += 3
        reasons.append("timeframe")
    if re.search(r"\b\d+(\.\d+)?%", text):
        pts += 2
        reasons.append("percentage")
    if re.search(r"\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)?\b", text[1:]):
        pts += 2
        reasons.append("named entity")
    breakdown["specificity"] = (max(0, min(10, pts)), 10, reasons)

    # --- Shareability (10), capped by payoff ---
    pts, reasons = 4, []
    if any(re.search(p, lower) for p in CALLOUT_PATTERNS):
        pts += 3
        reasons.append("speaks to a specific viewer")
    if re.search(r"\b(every|most|nobody|no one)\b.*\b(creator|founder|coach|marketer|business|seller)s?\b", lower):
        pts += 3
        reasons.append("identity group named")
    payoff_pts = breakdown["payoff"][0]
    if payoff_pts < 6 and pts > 4:
        pts = 4
        reasons.append("capped: weak payoff rarely gets shared")
    breakdown["shareability"] = (max(0, min(10, pts)), 10, reasons)

    total = sum(v[0] for v in breakdown.values())
    return total, breakdown


def band(total):
    if total >= 75:
        return "CLIP IT (lead material)"
    if total >= 60:
        return "CLIP IT (volume; strengthen hook)"
    if total >= 45:
        return "BORDERLINE (series/rescue only)"
    return "SKIP"


def report(text, index=None):
    total, breakdown = score_segment(text)
    label = f"Segment {index}: " if index is not None else ""
    preview = " ".join(text.split())[:90]
    print(f"{label}{total}/100 — {band(total)}")
    print(f'  "{preview}..."' if len(text) > 90 else f'  "{preview}"')
    for name, (pts, maximum, reasons) in breakdown.items():
        why = "; ".join(reasons) if reasons else "no strong signals"
        print(f"  {name:<13} {pts:>2}/{maximum}  {why}")
    print()
    return total


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("text", nargs="*", help="segment text (or '-' for stdin)")
    parser.add_argument("--file", help="file with segments separated by blank lines")
    args = parser.parse_args(argv)

    segments = []
    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            segments = [s.strip() for s in fh.read().split("\n\n") if s.strip()]
    elif args.text == ["-"] or not args.text:
        data = sys.stdin.read().strip()
        if data:
            segments = [data]
    else:
        segments = [" ".join(args.text)]

    if not segments:
        parser.error("no segment text given")

    totals = [report(seg, i + 1 if len(segments) > 1 else None)
              for i, seg in enumerate(segments)]
    if len(segments) > 1:
        ranked = sorted(range(len(totals)), key=lambda i: -totals[i])
        print("Ranking: " + " > ".join(
            f"#{i + 1} ({totals[i]})" for i in ranked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
