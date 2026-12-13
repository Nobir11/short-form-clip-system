---
name: short-form-clip-system
description: Turn one long video, podcast, webinar, tutorial, or transcript into publish-ready short-form clips with retention editing. Use when the user asks to find clips in long content, repurpose into TikTok/Reels/Shorts, score moments, write hooks/captions/titles, fix retention or pacing, trim silences, normalize loudness, style captions, plan a posting cadence, or cut vertical clips with ffmpeg. Provides hook-scored moment mining, per-second retention architecture, caption and sound systems, platform variants, and six tested scripts. Do not use for original long-form scripts or footage with no spoken narrative.
license: MIT
metadata:
  version: 2.0.0
  author: Nobir Hossen
---

# Short-Form Clip System

One long recording in. A week of publish-ready short-form clips out —
edited for retention, captioned for muted viewing, mixed to platform
loudness, and cut by scripts you actually run and verify.

**Version 2.0.0** · MIT · by [Nobir Hossen](https://nobirhossen.xyz)

This skill exists because the alternatives fail creators:

- **Manual editing** of a 60-minute podcast into 5–10 vertical clips
  takes roughly 3–6 hours of skilled work, most of it *deciding* —
  scrubbing, re-listening, guessing which moment performs.
- **One-click AI clippers** cut on volume and keywords. They slice
  sentence starts, keep the setup and drop the payoff, ship the same
  caption to every platform, and cannot tell a narrative peak from a
  loud moment.

The system keeps judgment where it matters (selection, hook, payoff)
and automates everything mechanical (timestamps, silence trim, reframe,
captions, loudness, variants, cadence). The agent decides; deterministic
tools render. Never ask a model to "edit video" in the abstract — plan
in JSON, render with ffmpeg/Remotion/HyperFrames, verify with ffprobe.

## How to use this skill (progressive disclosure)

This file is the operating system. Depth lives in `references/` — read
a reference only when the task reaches that stage:

| Stage | Read |
|---|---|
| Scoring moments | `references/hook-score-rubric.md` |
| Writing/repairing hooks | `references/hook-library.md` |
| Pacing, interrupts, loops | `references/retention-editing.md` |
| Captions (basic / karaoke / whisper) | `references/caption-system.md`, `references/transcription-and-captions-advanced.md` |
| Music, SFX, loudness | `references/sound-design.md` |
| B-roll, punch-ins, reframing | `references/broll-and-visuals.md` |
| Titles, covers, first frame | `references/title-and-thumbnail.md` |
| Per-platform specs | `references/platform-matrix.md` |
| Something broke | `references/troubleshooting.md` |
| Installing/invoking per agent | `references/claude-code-guide.md`, `references/other-agents-guide.md` |

Templates in `templates/`, worked examples in `examples/`, verification
prompts in `evals/`. Sources and evidence notes: `references/sources.md`.

## When to use / when not to

Use for: "find the best clips in this podcast", "turn this into
Reels/Shorts/TikToks", "which parts should I post", "write hooks and
captions", "this clip dies at 8 seconds, fix it", "trim the silences",
"make it louder/cleaner", "cut these vertically with captions",
"plan two weeks of posts from one recording".

Do not use for: writing an original long-form script from scratch;
footage with no spoken narrative (pure b-roll, music video); live
clipping during a stream; third-party copyrighted content the user has
no right to repurpose — if ownership is unclear, ask before cutting.

## Inputs to collect first

Ask only for what is missing; infer the rest and state assumptions.
`templates/client-brief.md` is the full question set.

| Input | Why | Default |
|---|---|---|
| Source file or transcript (timed if possible) | Cut vs plan-only | Plan-only |
| Editing mode (below) | Changes every rule | Podcast clip |
| Goal: reach / followers / leads / sales / authority | Which moments win | Reach + authority |
| Platforms | Variant matrix | TikTok + Reels + Shorts |
| Clips wanted / cadence | Selection depth | 5 clips, 1/day |
| Caption language | Caption system | Same as speech |
| Brand constraints, CTA, handle | Copy | Follow CTA only |

No timestamps? Work plan-only, mark times `~` (estimated from word
position). Never invent precise timestamps you cannot derive.

## Editing modes — pick one first

| Mode | Source | Clip shape | Hook style | Watch-out |
|---|---|---|---|---|
| Podcast clip | Interview, 2+ voices | One exchange, question optional | Contradiction, confession, number | Keep reaction beats; don't cut the other speaker's gasp/laugh if it sells the line |
| Talking head | Solo to camera | One claim + proof | Bold claim / mistake callout | Punch-ins replace b-roll; eye-line to lens |
| Tutorial | Screen + voice | One step, result first | "Here's the result, now the step" | Show outcome in frame 1; zoom to UI detail |
| UGC ad | Creator + product | Problem → demo → proof → CTA | Pain callout in viewer's words | Disclosure rules; CTA inside safe zone |
| Faceless | Voiceover + visuals | One idea per beat | Question / list promise | Visual change every beat; captions carry it |

Decision tree: two voices → podcast. Screen visible >50% → tutorial.
Product in hand + selling intent → UGC ad. No face → faceless.
Otherwise talking head. Mixed source: mode per clip, not per video.

## The 7-stage workflow

### Stage 1 — Ingest & transcribe
Transcribe with word-level timestamps (faster-whisper locally, or any
STT returning word times; see transcription reference). Keep speaker
labels. Segment into idea units (one claim/story/answer, ~20–90s),
boundaries at topic shifts and story beats. Note production facts:
aspect, resolution, speaker position, audio quality, slides worth
keeping. Raw media stays read-only; all decisions live in the plan JSON.

### Stage 2 — Moment mining (Hook Score)
Score every idea unit 0–100: hook 25, standalone clarity 20, payoff
density 20, emotion/tension 15, specificity 10, shareability 10
(`references/hook-score-rubric.md`). Fast first pass:
`scripts/transcript_moments.py transcript.srt --input video.mp4 --top 8`
ranks candidates and emits a clip plan; `scripts/hook_score.py` scores
raw text. The script is a sieve, the rubric is the judge — final scores
in a package carry human/agent reasons.
Selection: 75+ lead posts; 60–74 clip with strengthened hook; 45–59
series part or rewritten opening only; <45 skip. Three strong clips
beat eight mediocre ones. Diversity: no two clips making the same
point; mix story / tactical / contrarian; spread across the recording.

### Stage 3 — Retention architecture (per second)
Build every clip on this spine (depth: `retention-editing.md`):

| Beat | Window | Job | Hard rules |
|---|---|---|---|
| Hook | 0–2s | Open a loop: claim, contradiction, result, question | Speech starts frame 1; hook text on screen frame 1; no logo/intro/"hey guys"; most striking visual first |
| Promise | 2–5s | Validate the hook, raise stakes | Concrete proof or specificity; punch-in 10–15% |
| Body | 5s–payoff | One idea per beat, tension held | Pattern interrupt every 2–4s (trend) / 3–5s (explainer); cut pauses >0.3s; re-hook at the 8–10s cliff |
| Payoff | Final 20% | Close the loop, quotable line | Late enough to hold, never buried; SFX/silence accent |
| Loop/CTA | Last 1–2s | Replay or one clear ask | Last line echoes hook wording; hard cut, no fade/outro card |

One clip = one payoff. If the payoff lands at second 12 of 40, the clip
is 14 seconds or it is two clips.

### Stage 4 — Captions
Muted-first: captions are the script the viewer reads. 1–5 words per
card, max 2 lines, broken at phrase boundaries, ≥0.8s per card,
active-word emphasis on the claim/number/contrast word. Universal safe
box on 1080×1920: top 250, bottom 480, right 150, left 60; caption
band y≈1190–1400. Generate styled ASS with
`scripts/caption_style.py in.srt --preset universal --karaoke`, burn in
during the cut. Cut first, caption second — caption timing must match
the final timeline, never the source.

### Stage 5 — Sound
Voice first, music under, loudness last. Target ≈ −14 LUFS integrated,
−1 dBTP ceiling (industry consensus; platforms publish no official
target). Music 12–18 dB under voice, ducked (attack 80–150ms, release
300–500ms). Trim silences with `scripts/silence_trim.py`, normalize
with `scripts/loudness.py` (two-pass, verified). SFX only on
transitions/reveals/payoff — decoration SFX read as cheap. Depth:
`sound-design.md`.

### Stage 6 — Platform variants
Same clip, native per platform (`platform-matrix.md`): duration sweet
spot, hook text placement, caption style, title/cover, CTA, hashtags.
Never ship identical files everywhere and call it a strategy; at
minimum re-render cover + title + first-frame text per platform.

### Stage 7 — Cadence & package
Order clips by score × goal fit, strongest first, alternate types,
never two same-topic clips back-to-back. Deliver the package (format
below) + posting calendar (`templates/posting-calendar.md`).

## Agent execution protocol

When the user wants actual files, not just a plan:

1. Confirm tools: `ffmpeg -version`, `ffprobe -version`. Missing →
   say so, deliver plan-only, give install command for their OS.
2. Transcribe or accept their transcript. Run
   `transcript_moments.py` for candidates; apply rubric judgment.
3. Write `plan.json` (schema: `templates/clip-plan.json`). Show the
   user the clip table before rendering if >3 clips or any doubt.
4. Render: `python3 scripts/clip_cut.py plan.json --outdir clips/`
   (vertical reframe + caption burn-in supported). Then per clip:
   `silence_trim.py --apply` if pacing needs it (before captions!),
   `loudness.py` last.
5. Verify every output: ffprobe duration/resolution match plan
   (±0.5s), loudness report within ±1 LU of −14, file non-empty.
   Report numbers, not adjectives. A render you did not verify is a
   claim, not a deliverable.
6. Iterate on the plan JSON, never by re-editing outputs. Source media
   is read-only; every fix is a plan change + re-render.

Order of operations is law: select → silence-trim → cut/reframe →
captions → loudness. Captioning before trimming guarantees drift.

## Quality gates (pass/fail, check before delivering)

- [ ] Hook: loop open by 2s, text on frame 1, speech frame 1. FAIL → rebuild opening.
- [ ] Standalone: stranger understands with zero context. FAIL → add context line or drop clip.
- [ ] Payoff present and quotable. FAIL → shorten to payoff or drop.
- [ ] No pause >0.5s without dramatic intent; interrupt every ≤5s.
- [ ] Captions inside safe box, ≤2 lines, readable at phone size, in sync.
- [ ] Loudness −14 ±1 LUFS, true peak ≤ −1 dBTP, voice intelligible on phone speaker.
- [ ] Vertical 1080×1920, face not cut by reframe, cover survives 3:4 grid crop.
- [ ] Title/cover/first-frame per platform; CTA inside safe zone.
- [ ] Every file ffprobe-verified; durations match plan.

## Output format — the clip package

```
## Clip package: <source> — <N> clips, <cadence>
| # | Clip | Time | Dur | Score | Hook (first line) | Type | Platforms |
Per clip: hook rewrite options (2), caption script, title + cover text,
CTA, why it works (rubric reasons), risks.
Then: posting calendar, rejected moments with reasons, next actions.
```

Rejected list is mandatory — it proves selection happened and stops
"why didn't you use the part where…" rounds.

## Failure modes (full list: troubleshooting.md)

- Clip starts mid-thought → move start to the sentence that creates the
  loop, even if earlier; or record/text a hook line.
- Great content, flat opening → payoff-first restructure: move second
  20 to second 0, then re-earn it.
- Retention cliff at 8–10s → interrupt + mini open loop at second 8.
- Captions drift after trim → you captioned before cutting; redo order.
- Reframe cuts the face → speaker off-center; use blurred-bg fill or
  manual crop offset, never stretch.
- Loud but distorted → true peak over −1; re-run loudness.py, don't
  just turn it down.

## Worked mini-example

Source line (podcast, 12:31): "We posted daily for 90 days and our
reach went down. The fix wasn't posting less. It was killing the
second post." Score 84: contradiction hook (daily posting hurt),
specific number, payoff inside 15s, confession emotion. Architecture:
0–2s hook text "Posting daily killed our reach"; 2–5s "90 days,
reach down 40%"; body = what the second post did to the first;
payoff = "One strong post beats two competing ones"; loop line echoes
"so we stopped posting daily…" → replays into hook. Full packages:
`examples/`.

## Honest limits

Scores are calibrated heuristics, not predictions; no system can
guarantee reach. Platform specs change — verify safe zones and
duration limits against current app UI when it matters. Whisper
transcripts err on names/numbers: proofread captions before posting.
This skill plans and cuts; taste still ships the final 10%.
