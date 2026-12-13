# Short-Form Clip System

**One long recording in. A week of publish-ready short-form clips out.**
An AI agent skill that mines, scores, architects, captions, mixes, and
cuts TikTok / Reels / Shorts clips from podcasts, interviews, webinars,
and tutorials — optimized for Claude, usable by every agent.

![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Version](https://img.shields.io/badge/version-2.0.0-orange)
![Skill format](https://img.shields.io/badge/agent--skill-SKILL.md-blue)
![Scripts](https://img.shields.io/badge/scripts-6%20tested-brightgreen)

```bash
npx skills add Nobir11/short-form-clip-system
```

Then ask your agent: *"Find the best clips in this podcast and cut
them vertically with captions."*

---

## Why this exists

Turning one hour of podcast into 5–10 vertical clips takes roughly
3–6 hours of skilled editing — or $50–150 per outsourced clip. Most of
that time is *deciding*: which moment, where exactly, what hook, what
caption, which platform variant.

One-click AI clippers automate the cutting and skip the deciding. They
slice sentence starts, keep the setup and drop the payoff, and ship
the same caption everywhere.

This skill gives your agent the deciding system **and** the cutting
tools: a transparent Hook Score rubric, per-second retention
architecture, caption and sound standards, platform variants — plus
six tested scripts that do the mechanical work with ffmpeg and verify
their own output.

## How is this free?

Because the expensive part of editing was never the export button. It
was judgment, and judgment written down as a system scales to everyone
at zero marginal cost. You get the full system — the same workflow
used to plan real clip packages — under MIT. Use it, fork it, ship
with it. If it saves you a week of editing, a star helps other
creators find it.

## What you get

| Piece | What it does |
|---|---|
| **SKILL.md** | The operating system: 5 editing modes, 7-stage workflow, retention spine (0–2s hook → loop), quality gates, agent execution protocol |
| **Hook Score rubric** | Score any moment 0–100 across 6 weighted criteria, with worked examples |
| **Hook library** | 30+ fill-in hook formulas, when each works and when it dies |
| **Retention editing** | Pattern interrupts, the 8–10s cliff, re-hooks, seamless loops, pacing rules |
| **Caption system** | Safe zones per platform, word emphasis, karaoke captions, whisper workflow |
| **Sound design** | −14 LUFS targets, music ducking numbers, SFX placement, voice chain |
| **B-roll & visuals** | Punch-ins, reframing without cutting faces, cover-safe composition |
| **Title & thumbnail** | Titles, cover text, first-frame rules, 3:4 grid survival |
| **Platform matrix** | TikTok / Reels / Shorts / LinkedIn / X specs and variant rules |
| **Troubleshooting** | Caption drift, choppy FPS, clipping, reframe failures — diagnosed |
| **Templates** | Clip plan JSON, caption presets, posting calendar, client brief |
| **Examples** | Two full worked packages: podcast → 5 clips, tutorial → 3 clips |
| **Evals** | Prompts + checklists to verify the skill behaves in your agent |

### Six tested scripts (stdlib Python + ffmpeg, no pip installs)

| Script | Job |
|---|---|
| `transcript_moments.py` | Transcript (.srt/.vtt/timestamped) → ranked candidate moments → clip-plan JSON |
| `hook_score.py` | First-pass heuristic scorer for candidate segments |
| `clip_cut.py` | Frame-accurate cuts, 1080×1920 blurred-bg reframe, caption burn-in, ffprobe-verified |
| `silence_trim.py` | Detect dead air, emit trim plan or trimmed file |
| `loudness.py` | Measure + two-pass normalize to −14 LUFS / −1 dBTP, verified after |
| `caption_style.py` | SRT → styled ASS with platform safe-zone presets + karaoke emphasis |

Every script was run against generated test media before shipping;
outputs are verified (duration, resolution, LUFS), not assumed.

## Honest comparison

| | Manual editing | One-click AI clipper | This skill |
|---|---|---|---|
| Moment selection | Your taste, hours of scrubbing | Volume/keyword heuristics | Rubric-scored, reasons shown, you approve |
| Hook | You rewrite it | First sentence as-is | 30+ formulas, payoff-first restructure |
| Captions | Manual styling | Same style everywhere | Safe-zone presets per platform, karaoke |
| Sound | Your DAW skills | Untouched | Silence trim + −14 LUFS verified |
| Cost | 3–6 hrs or $50–150/clip | Subscription | Free, MIT, runs locally |
| Weakness | Slow | No judgment | Needs an agent + ffmpeg; taste still yours |

No tool guarantees reach. This one guarantees a defensible process:
every clip selected for stated reasons, edited to stated standards,
verified with stated numbers.

## Install

**Any agent (skills.sh):**
```bash
npx skills add Nobir11/short-form-clip-system
```

**Claude Code:**
```bash
git clone https://github.com/Nobir11/short-form-clip-system ~/.claude/skills/short-form-clip-system
```
Then `/short-form-clip-system` or just describe the task — the
description triggers it. Project-local: clone into `.claude/skills/`
instead. Full guide: `references/claude-code-guide.md`.

**Codex / Cursor / Gemini CLI / others:** clone into your agent's
skills directory, or drop the repo in your project — `AGENTS.md` at
the root routes any agent to `SKILL.md`. Per-agent instructions:
`references/other-agents-guide.md`.

**ChatGPT (custom GPT):** upload `SKILL.md` + the references you need
as knowledge files; the adaptation notes are in the other-agents guide.

**Requirements:** an AI agent; `ffmpeg` + `ffprobe` on PATH for the
scripts (plan-only mode works without them); Python 3.8+.

## Quickstart (60 seconds)

1. Install (above).
2. Give your agent a recording or transcript:
   > "Use the short-form clip system on podcast-ep42.mp4. Five clips,
   > TikTok + Reels + Shorts, goal is leads. Show me the scored table
   > before cutting."
3. Approve the table. The agent writes a plan JSON, cuts, captions,
   trims silences, normalizes loudness, and reports verified numbers
   per clip.
4. Post from the calendar it generates. Feed results back; the rubric
   calibration loop in `references/hook-score-rubric.md` sharpens
   selection for your audience.

More prompts: "This clip dies at 8 seconds — diagnose and fix it."
"Score these five moments and tell me which to post first."
"Turn this webinar transcript into two weeks of posts."

## How it works

```mermaid
flowchart LR
  A[Long recording] --> B[Transcribe<br/>word timestamps]
  B --> C[Mine moments<br/>Hook Score]
  C --> D[Architect clips<br/>hook→payoff→loop]
  D --> E[Trim silences<br/>cut + reframe]
  E --> F[Captions<br/>safe-zone styled]
  F --> G[Loudness<br/>-14 LUFS verified]
  G --> H[Platform variants<br/>+ posting calendar]
```

The agent decides; deterministic tools render. Plans are JSON files
you can diff, edit, and re-render. Source media is never modified.

## Repository structure

```
short-form-clip-system/
├── SKILL.md                  # operating system (start here)
├── AGENTS.md                 # routing for non-Claude agents
├── README.md  CHANGELOG.md  LICENSE
├── references/               # depth, loaded on demand
│   ├── hook-score-rubric.md  ├── hook-library.md
│   ├── retention-editing.md  ├── caption-system.md
│   ├── transcription-and-captions-advanced.md
│   ├── sound-design.md       ├── broll-and-visuals.md
│   ├── title-and-thumbnail.md├── platform-matrix.md
│   ├── troubleshooting.md    ├── claude-code-guide.md
│   ├── other-agents-guide.md └── sources.md
├── scripts/                  # 6 tested tools, stdlib + ffmpeg
├── templates/                # clip plan, presets, calendar, brief
├── examples/                 # 2 full worked packages
└── evals/                    # verify-it-works prompts
```

## FAQ

**Does it work without Claude?** Yes — the format is the open Agent
Skills standard. Codex, Cursor, Gemini CLI and others read the same
folder; see the other-agents guide.

**Do I need to code?** No. You talk to your agent; it runs the scripts.
The scripts also run standalone if you prefer the terminal.

**Will it make me viral?** Nobody honest can promise that. It removes
the known failure modes — weak hooks, dead air, buried captions,
clipping audio, context-free clips — and makes selection defensible.

**What languages?** Caption guidance covers multilingual and
mixed-language (e.g. Bangla-English) content; scripts are
language-agnostic.

**Can I use it commercially?** Yes, MIT. Client work included.

## Roadmap

- Face-tracking reframe helper (OpenCV optional path)
- Beat-sync cut suggestions from music analysis
- Retention-curve feedback template (paste analytics, get fix list)
- More editing modes: webinar, livestream VOD, interview series

## Contributing

Issues and PRs welcome: hook formulas with evidence, platform spec
updates (with dates), script fixes with a failing test case. Keep the
house rules: no invented stats, heuristics labeled, scripts tested.

## Author

Built by **Nobir Hossen** — social media marketing strategist,
founder of Growthy Social. Content systems that turn attention into
trust and client conversations.

- Website: [nobirhossen.xyz](https://nobirhossen.xyz)
- Strategy: [nobirstrategy.online](https://nobirstrategy.online)
- Threads: [@nobir.smm](https://www.threads.net/@nobir.smm)

MIT © 2026 Nobir Hossen
