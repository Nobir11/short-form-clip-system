---
name: short-form-clip-system
description: Turn one long video, podcast, webinar, or transcript into a publish-ready short-form clip package. Use when the user asks to find clips in long content, repurpose a podcast/video into TikTok/Reels/Shorts, score moments for virality, write hooks or captions for clips, plan a posting cadence from one recording, or cut vertical clips with ffmpeg. Produces scored moment mining, exact-timestamp clip plans, hook rewrites, caption scripts, platform variants, a cadence plan, and runnable ffmpeg cuts. Do not use for writing original long-form scripts, livestream moderation, or editing footage that has no spoken narrative (pure b-roll, music videos).
---

# Short-Form Clip System

One long recording in. A week of publish-ready short-form clips out.

This skill is an operating system for repurposing: it finds the moments
worth clipping, scores them against a transparent rubric, architects each
clip (hook → context → payoff → loop), writes the captions, adapts every
clip per platform, schedules the cadence, and can cut the actual files
with ffmpeg.

It exists because the two common alternatives both fail creators:

- **Manual editing** of a 60-minute podcast into 5–10 vertical clips
  typically takes 3–6 hours of skilled work, and most of that time is
  spent *deciding* — scrubbing, re-listening, guessing which moment will
  perform.
- **One-click AI clippers** cut on volume and keywords. They slice
  sentence starts, keep the setup and drop the payoff, write the same
  caption for every platform, and cannot tell a narrative peak from a
  loud moment.

This system keeps the human judgment where it matters (selection, hook,
payoff) and automates everything mechanical (timestamps, reframe,
captions, variants, cadence).

## When to use

- "Find the best clips in this podcast / interview / webinar / talk."
- "Turn this video into TikToks / Reels / Shorts."
- "I have a transcript, which parts should I post?"
- "Write hooks and captions for these clips."
- "Plan two weeks of posts from this one recording."
- "Cut these clips vertically with captions burned in."

## When not to use

- Writing an original script from scratch (no source recording).
- Footage with no spoken narrative: b-roll, product demos without voice,
  music. Moment mining needs words.
- Live clipping during a stream (this is a post-production workflow).
- Copyrighted third-party content the user has no right to repurpose.
  If ownership is unclear, ask before cutting.

## Inputs to collect first

Ask only for what is missing; infer the rest and state your assumptions.

| Input | Why it matters | Default if unknown |
|---|---|---|
| Source: video file, audio file, or transcript (with timestamps if possible) | Determines whether you can cut or only plan | Plan-only mode |
| Speaker(s) and topic | Hook framing, caption names | Infer from transcript |
| Goal: reach, followers, leads, sales, authority | Changes which moments win | Reach + authority |
| Platforms: TikTok, Reels, Shorts, LinkedIn, X | Variant matrix | TikTok + Reels + Shorts |
| Clips wanted / posting cadence | Selection depth | 5 clips, 1/day |
| Language of captions | Caption system, localization | Same as speech |
| Brand constraints (words to avoid, CTA, handle) | Caption + CTA copy | No CTA beyond follow |

If the user gives a transcript without timestamps, work in plan-only mode
and mark every timestamp as `~` (estimated from word position) until a
timed transcript exists. Never invent precise timestamps you cannot
derive.

## The 6-stage workflow

### Stage 1 — Ingest & transcribe

1. If given media without a transcript, transcribe with word-level
   timestamps (Whisper or equivalent). Keep speaker labels if two or
   more voices.
2. Normalize: remove filler-only lines from the *working* transcript but
   keep a map back to original timestamps. Never edit the source times.
3. Segment the transcript into **idea units**: one claim, story, or
   answer each, roughly 20–90 seconds. Mark boundaries at topic shifts,
   questions, and story beats ("so then…", "the mistake was…").
4. Note production facts: aspect ratio, resolution, where the speaker
   sits in frame, audio quality, any on-screen slides worth keeping.

Output of this stage: a segmented transcript with start/end per idea
unit. Everything downstream references these units.

### Stage 2 — Moment mining with the Hook Score

Score every idea unit 0–100 with the rubric in
[references/hook-score-rubric.md](references/hook-score-rubric.md).
Summary of the weighted criteria:

| Criterion | Weight | What earns points |
|---|---|---|
| Hook strength | 25 | First sentence creates an open loop, contradiction, or specific promise |
| Standalone clarity | 20 | Makes sense with zero prior context |
| Payoff density | 20 | A concrete insight, number, story turn, or quotable line lands inside the clip |
| Emotion / tension | 15 | Surprise, conflict, confession, stakes, humor |
| Specificity | 10 | Names, numbers, timeframes, places — not abstractions |
| Shareability | 10 | A viewer would send this to one specific person |

Selection rules:

- **75+** — clip it. These are your lead posts.
- **60–74** — clip it if you need volume; strengthen the hook in Stage 3.
- **45–59** — only as a series part or with a rewritten opening line
  recorded as a voiceover/text hook.
- **Below 45** — skip. Do not pad the package with weak clips; three
  strong clips beat eight mediocre ones.

Diversity rules across the package:

- No two clips making the same point. If two units overlap, keep the
  higher score and note the other as a backup.
- Mix clip types: at least one story, one tactical/how-to, one opinion
  or contrarian take, when the source allows.
- Spread across the recording; five clips from the first ten minutes
  usually means you stopped mining too early.

For a fast first pass on a long transcript, run
`scripts/hook_score.py` on candidate segments to rank them, then apply
the full rubric yourself to the top candidates. The script is a
heuristic sieve, not the judge.

### Stage 3 — Clip architecture

Every clip is built in four beats. Target 25–55 seconds for reach
clips; up to 90 seconds only when the payoff genuinely needs the runway.

1. **Hook (0–3s).** The first spoken line plus the on-screen text hook.
   Rules:
   - Start at the strongest sentence, not the chronological start.
     Reorder by cutting: open on the claim, then the explanation.
   - The on-screen text hook is a *rewrite*, not a transcript of the
     audio. 4–9 words, one idea, readable in under 2 seconds.
   - Patterns that work: contradiction ("Posting daily made it worse"),
     specific number ("127 orders from one post"), open loop ("The
     third mistake cost me a client"), direct call-out ("If you run a
     coaching business, stop doing this").
   - Never open with "So…", "Um", the host's question, or "In this
     video". Cut to the answer.
2. **Context (3–10s).** The minimum setup for the payoff to land: who,
   what situation, what was at stake. One or two sentences. If context
   needs more than 10 seconds, the moment is not standalone — rescore it.
3. **Payoff (10s–end-3s).** The insight, story turn, or result. Protect
   the exact wording of the best line; trim everything around it.
4. **Loop / CTA (last 2–3s).** End on a line that connects back to the
   hook (so replays feel seamless) or a single soft CTA. One CTA max:
   follow for part 2, comment a keyword, or save this. Never stack CTAs.

Cutting rules:

- Start the clip 0.2–0.4s before the first word; end 0.3–0.6s after
  the last word. Tight, but never clipping consonants.
- Remove dead air longer than ~0.7s inside the clip; keep natural
  breaths at sentence ends.
- If a sentence is cut mid-thought by the source edit, do not use that
  segment boundary — move the cut to a clean sentence edge.

Deliverable per clip: exact start/end timestamps, the hook line
(spoken), the on-screen text hook, and a one-line "why this works".

### Stage 4 — Caption & on-screen text system

Full rules in [references/caption-system.md](references/caption-system.md).
The essentials:

- Burned-in captions are not optional: a large share of short-form
  viewing is muted. Caption every spoken word.
- Chunk captions at 3–6 words per screen, breaking on phrase boundaries,
  never mid-phrase. Each chunk stays up at least 0.8s.
- Emphasize 1–2 keywords per chunk (color or weight). Emphasis follows
  meaning: numbers, negations, and the payoff word.
- Keep captions inside the platform safe zone (see platform matrix):
  roughly the middle-lower third, clear of the bottom UI (description,
  buttons) and right-side action rail.
- The text hook (Stage 3) sits top-third for the first 3 seconds, then
  leaves. Do not stack hook text and captions in the same zone.
- Write captions in the audience's language, not always the speaker's.
  For mixed-language audiences (e.g. Bangla-English), caption in the
  mix the audience actually speaks: keep technical terms in English,
  sentence glue in the local language, and never machine-translate
  idioms word for word.

Deliverable per clip: caption script as timed chunks (or an `.srt` the
cutting script can burn in).

### Stage 5 — Platform variants

One clip, tuned per platform. Full specs in
[references/platform-matrix.md](references/platform-matrix.md)
(specs as of Dec 2026 — verify before a big campaign; platforms move).

| Platform | Sweet-spot length | Hook style | Caption/post copy | CTA |
|---|---|---|---|---|
| TikTok | 25–45s | Raw, direct, first-frame text | Short, keyword-rich, 3–5 hashtags | Comment prompt |
| Instagram Reels | 30–60s | Polished cover frame + text hook | Story-style caption, save-worthy | Save / share prompt |
| YouTube Shorts | 30–55s | Searchable title, curiosity gap | Title does the work; description links long video | Subscribe / watch full |
| LinkedIn | 45–90s | Professional claim, no slang | Insight post above the video, line breaks | Discussion question |
| X | 30–60s | Quotable line as post text | One sharp sentence + clip | Repost / reply |

Variant rules:

- Same core cut, different wrapper: text hook, cover frame, post copy,
  CTA, and sometimes length (LinkedIn tolerates the longer context cut;
  TikTok wants the tightest).
- Never post the identical file with identical copy everywhere on the
  same day. Stagger platforms by at least a few hours, ideally a day.
- Watermark-free exports per platform. A TikTok watermark on a Reel (or
  vice versa) suppresses distribution — always export clean masters.

### Stage 6 — Cadence & posting plan

Turn the package into a calendar:

- Default cadence from one recording: 5 clips = 5 days at 1/day, or
  10 clips = 2/day for 5 days on TikTok + 1/day elsewhere.
- Order by score but do not front-load all the best: lead with the
  strongest (day 1 sets the series), then alternate strong/medium so
  the account never has two weak days in a row.
- Label series parts ("Part 1/5") only when clips genuinely sequence;
  fake series hurt completion.
- Pin a comment on each post: the source episode link, one question to
  start replies, or the next part's teaser.
- After 48 hours per clip, log: views, average watch time / completion,
  shares, saves, profile visits, follows. Feed winners back into Stage 2:
  the rubric weights should drift toward what *this* audience rewards.
  A clip with high completion but low reach has a hook problem; high
  reach but low completion has a payoff problem. Diagnose, don't guess.

## Cutting the files (ffmpeg recipe)

When the user provides the media file and wants actual clips, use
`scripts/clip_cut.py`. It reads a clip plan JSON and runs ffmpeg:
accurate cuts, optional 1080×1920 vertical reframe with blurred
background fill, optional caption burn-in from `.srt`.

```json
{
  "input": "podcast-ep42.mp4",
  "clips": [
    {
      "name": "clip-01-posting-daily",
      "start": "00:12:31.200",
      "end": "00:13:14.800",
      "vertical": true,
      "captions": "clip-01.srt"
    }
  ]
}
```

```bash
python3 scripts/clip_cut.py plan.json --outdir clips/
```

Reframe guidance: blurred-background fill is the safe default for
talking-head footage. If the speaker is off-center or two people share
the frame, prefer a center crop on the active speaker or a stacked
split — note this in the plan instead of forcing the default. Never
stretch footage to fill 9:16.

## Output format: the clip package

Deliver in this shape unless the user asks for another format.

```markdown
# Clip package — [Source title] ([duration]) → [N] clips

## Summary
- Source, goal, platforms, cadence in 3–4 lines.
- The single strongest clip and why it leads.

## Clip table
| # | Working title | Start–End | Length | Hook score | Type | Lead platform |
|---|---|---|---|---|---|---|

## Per-clip detail
### Clip 1 — [title] (score 86)
- Timestamps: 00:12:31.2 → 00:13:14.8 (43.6s)
- Spoken hook: "…"
- On-screen text hook: "…"
- Why this works: one line.
- Caption script: timed chunks or srt reference.
- Variants: TikTok / Reels / Shorts / LinkedIn copy + CTA each.
- Cut notes: reframe choice, dead-air trims, cover frame moment.

## Posting plan
| Day | Clip | Platforms | Post copy ready? |
|---|---|---|---|

## Backups & rejected
- Near-miss moments with scores and why they were cut.
```

Always include the rejected list. Showing what you *didn't* pick, and
why, is what makes the selection trustworthy.

## Quality gates (check before delivering)

- [ ] Every clip stands alone: a cold viewer understands it in 5 seconds.
- [ ] Every hook lands in the first 3 seconds, spoken and on screen.
- [ ] No clip starts mid-sentence or ends before its payoff.
- [ ] Scores are justified per criterion, not just totals.
- [ ] No two clips repeat the same point.
- [ ] Captions chunked 3–6 words, safe-zone placed, keywords emphasized.
- [ ] Each platform variant has its own copy and CTA; no identical posts.
- [ ] Timestamps are real (from transcript/media), estimates marked `~`.
- [ ] Cadence plan respects platform staggering.
- [ ] Rights to repurpose the source are confirmed or flagged.

## Failure modes and fixes

| Failure | Symptom | Fix |
|---|---|---|
| Loud ≠ good | High-energy moment, no payoff | Rescore: payoff density gates selection |
| Context swamp | Clip needs 20s of setup | Not standalone; cut or add text-hook context |
| Samey package | 5 clips, one idea | Diversity rules in Stage 2 |
| Caption wall | Full sentences on screen | Re-chunk to 3–6 words (Stage 4) |
| Hook spoils payoff | Text hook gives away the ending | Hook promises, payoff delivers; rewrite |
| Platform clone | Same file+copy everywhere | Stage 5 variants + staggering |
| Watermark leak | TikTok logo on Reels | Clean masters per platform |
| Cadence collapse | All clips posted day 1 | Stage 6 calendar; bank backups |

## Worked mini-example

Source: 38-minute founder interview. Idea unit at 00:21:04–00:21:52:
"We posted every day for 90 days and sales went *down*. The algorithm
wasn't punishing us. Our own team was burned out, so every post got
safer. Safe posts don't sell. We cut to three posts a week, each one
with a real opinion, and revenue doubled in six weeks."

- Hook Score: hook 21/25 (contradiction + number), clarity 18/20,
  payoff 17/20, emotion 11/15, specificity 9/10, shareability 8/10 →
  **84**. Lead clip.
- Architecture: open on "We posted every day for 90 days and sales went
  down" (cut the host's question), context is built into the story,
  payoff line "Safe posts don't sell" gets caption emphasis, end on
  "revenue doubled in six weeks" which loops back to the hook.
- Text hook: "Posting daily killed our sales"
- Variants: TikTok CTA "How often do you post?"; LinkedIn copy opens
  with the claim and asks operators about cadence; Shorts title "We
  Posted Daily for 90 Days. Sales Dropped."

A full 5-clip package from a 45-minute podcast is in
[examples/example-clip-package.md](examples/example-clip-package.md).

## References

- [references/hook-score-rubric.md](references/hook-score-rubric.md) —
  the 0–100 scoring rubric with worked strong/weak examples.
- [references/platform-matrix.md](references/platform-matrix.md) —
  per-platform specs, safe zones, and variant rules (Dec 2026).
- [references/caption-system.md](references/caption-system.md) —
  caption chunking, timing, emphasis, multilingual rules.
- `scripts/hook_score.py` — heuristic first-pass segment scorer.
- `scripts/clip_cut.py` — ffmpeg cutting/reframe/caption burn-in.
