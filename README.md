# Short-Form Clip System

![License: MIT](https://img.shields.io/badge/license-MIT-orange.svg)
![Format: Agent Skill](https://img.shields.io/badge/format-Agent%20Skill-111111.svg)
![Python: stdlib only](https://img.shields.io/badge/python-stdlib%20only-blue.svg)

**One long recording in. A week of publish-ready short-form clips out.**

An agent skill (Claude Code, Codex, Cursor, and other skill-compatible
agents) that turns a podcast, interview, webinar, or talk into a
complete short-form clip package: scored moment mining, exact-timestamp
clip plans, hook rewrites, caption scripts, per-platform variants, a
posting cadence — and ffmpeg scripts that cut the actual vertical files.

## The problem

Every creator with long-form content hits the same wall:

- A 60-minute podcast should become 5–10 vertical clips. Doing it by
  hand takes **3–6 hours** of skilled editing — and most of that time
  is *deciding*: scrubbing, re-listening, guessing which moment will
  perform.
- Outsourcing costs **$50–150 per clip** and still needs your judgment
  on selection.
- One-click AI clippers cut on volume and keywords. They slice
  sentence starts, keep the setup and drop the payoff, write identical
  captions for every platform, and can't tell a narrative peak from a
  loud moment.
- Meanwhile the cadence bar keeps rising: consistent short-form
  presence means multiple posts a week, every week.

The bottleneck is not editing speed. It is **selection judgment** —
which 40 seconds, opened how, captioned how, posted where, in what
order. This skill encodes that judgment as a repeatable system.

## What you get

Give the agent one recording or transcript; get back a clip package:

- **Moment mining with a transparent Hook Score (0–100)** — every
  candidate moment scored on hook, standalone clarity, payoff density,
  emotion, specificity, and shareability, with reasons. Rejected
  moments listed too, so selection is defensible.
- **Clip architecture** — each clip built as hook (0–3s) → context →
  payoff → loop/CTA, with exact start/end timestamps and a rewritten
  on-screen text hook.
- **Caption system** — 3–6 word chunks, phrase-boundary breaks,
  keyword emphasis, safe-zone placement, multilingual and
  mixed-language rules (including Bangla-English content).
- **Platform variants** — TikTok, Reels, Shorts, LinkedIn, and X
  versions with their own copy, CTA, length, and cover guidance.
  No identical cross-posts, no watermark leaks.
- **Cadence plan** — a posting calendar from the package, ordered so
  the account never has two weak days in a row, plus a 48-hour review
  loop that recalibrates the rubric to your audience.
- **Runnable cutting scripts** — `clip_cut.py` cuts frame-accurate
  clips, reframes to 1080×1920 with blurred-background fill, and burns
  in captions from `.srt`. `hook_score.py` pre-ranks transcript
  segments. Pure Python stdlib + ffmpeg; nothing to pip install.

## Install

With the skills CLI:

```bash
npx skills add Nobir11/short-form-clip-system
```

Or manually — clone into your agent's skills directory:

```bash
# Claude Code (personal skills)
git clone https://github.com/Nobir11/short-form-clip-system ~/.claude/skills/short-form-clip-system

# Project-local (agents that read .agents/skills)
git clone https://github.com/Nobir11/short-form-clip-system .agents/skills/short-form-clip-system
```

Requirements for the cutting scripts: Python 3.9+ and `ffmpeg` on PATH.
The planning workflow (mining, scoring, captions, variants, cadence)
works from a transcript alone.

## Usage

Three prompts to start:

```text
Find the best clips in this podcast transcript and build me a
5-clip package for TikTok, Reels, and Shorts.
```

```text
Here's a 45-minute interview recording. Score the moments, pick the
top 5, write hooks and caption scripts, and plan a week of posts.
```

```text
Cut these clips vertically with captions burned in, using the plan
in plan.json.
```

## How it works

```mermaid
flowchart LR
    A[Long recording<br/>or transcript] --> B[1. Ingest &<br/>segment]
    B --> C[2. Moment mining<br/>Hook Score 0-100]
    C --> D[3. Clip architecture<br/>hook-context-payoff-loop]
    D --> E[4. Caption system]
    E --> F[5. Platform variants]
    F --> G[6. Cadence plan]
    G --> H[ffmpeg cuts<br/>1080x1920 + captions]
    G --> I[48h review →<br/>recalibrate rubric]
```

1. **Ingest & transcribe** — word-level timestamps, segmented into
   idea units.
2. **Moment mining** — every unit scored; 75+ leads, below 45 is cut.
   Diversity rules stop five clips making the same point.
3. **Clip architecture** — open on the strongest sentence, protect the
   payoff line, end on a loop or one soft CTA.
4. **Caption system** — chunked, emphasized, safe-zone placed,
   audience-language first.
5. **Platform variants** — same core cut, different wrapper per
   platform, staggered publishing.
6. **Cadence & review** — calendar out, results back in; the rubric
   drifts toward what your audience actually rewards.

See [examples/example-clip-package.md](examples/example-clip-package.md)
for a full worked package: 45-minute podcast → 5 clips, scores,
variants, calendar, and the rejected list.

## Repo structure

```text
short-form-clip-system/
├── SKILL.md                        # The operating system (agent entry point)
├── references/
│   ├── hook-score-rubric.md        # 0-100 scoring rubric + worked examples
│   ├── platform-matrix.md          # TikTok/Reels/Shorts/LinkedIn/X specs
│   └── caption-system.md           # Chunking, emphasis, multilingual rules
├── scripts/
│   ├── clip_cut.py                 # ffmpeg cutting, reframe, caption burn-in
│   └── hook_score.py               # Heuristic first-pass segment scorer
└── examples/
    └── example-clip-package.md     # Full worked example
```

## Who it's for

- **Podcasters and interviewers** sitting on hours of unclipped gold.
- **Founders, coaches, and consultants** who record talks/webinars and
  need a week of content from each one.
- **Editors and social media managers** who want selection decisions
  they can show a client, not vibes.
- **Agencies** productizing repurposing as a service.

## Honest limits

- The Hook Score is a judgment aid, not a virality guarantee. It makes
  selection consistent and explainable; your account's data calibrates
  it over time.
- Platform specs are documented as of December 2026 and change often —
  verify before a large campaign.
- Moment mining needs spoken narrative. Pure b-roll needs a different
  workflow.

## Author

Built by **Nobir Hossen** — Social Media Marketing Strategist, founder
of Growthy Social. I build content systems that turn attention into
trust and client conversations.

- Directory: [nobirhossen.xyz](https://nobirhossen.xyz)
- Website: [nobirstrategy.online](https://nobirstrategy.online)
- Threads: [@nobir.smm](https://www.threads.net/@nobir.smm)

## License

[MIT](LICENSE) — use it, fork it, ship clips with it.
