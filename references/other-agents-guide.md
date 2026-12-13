# Using This Skill With Other Agents

This skill follows the Agent Skills format (`SKILL.md` with
`name`/`description` frontmatter, progressive disclosure:
metadata → SKILL.md → references on demand). Any agent that reads
that format can use it natively; agents that do not can still use
the content with the adaptations below. Details as of **Dec 2026** —
verify each tool's current skill support before relying on it.
Sources: [sources.md](sources.md).

## The portable core (works everywhere)

Whatever the agent, the contract is the same:

1. Read `SKILL.md` first; load `references/` only for the current
   stage.
2. Decide in JSON (`templates/clip-plan.json`), render with
   deterministic tools (ffmpeg, Remotion, HyperFrames), verify with
   ffprobe + loudness measurement.
3. Order: select → silence-trim → cut/reframe → captions → loudness.
   Never caption before trimming.
4. Never invent timestamps, metrics, or platform specs; mark
   estimates `~`; scores are heuristics with reasons.
5. Source media is read-only; deliver the clip package including the
   rejected-moments list.

The repo-root `AGENTS.md` states this contract for agents that read
that file. Keep it in the project root (or merge it into your
existing `AGENTS.md`) so every agent on the project behaves the same.

## Codex

- Codex reads `AGENTS.md` and supports skills in the Agent Skills
  format in recent versions. Two routes:
  - **Skill route:** place the skill where your Codex version looks
    for skills (commonly `.agents/skills/short-form-clip-system/` in
    the project, or the user-level skills directory — verify current
    paths in Codex docs), then invoke it by name or describe the job
    so the description triggers it.
  - **AGENTS.md route:** copy/merge this repo's `AGENTS.md` into your
    project root and keep the skill folder in the repo; instruct
    "follow AGENTS.md and use the short-form-clip-system skill".
- Scripts run the same: Python 3.9+ and ffmpeg on PATH. Ask Codex to
  report measured verification numbers, not just success.

## Cursor

- Cursor reads project rules (`.cursor/rules/`) and `AGENTS.md` in
  recent versions; native Agent Skills support varies by version —
  verify yours.
- Practical setup: keep the skill folder in the repo
  (e.g. `.agents/skills/short-form-clip-system/`), add a short rule
  that points at it:

  ```text
  For short-form clip work (finding clips, hooks, captions, cutting),
  read .agents/skills/short-form-clip-system/SKILL.md first and load
  its references/ files on demand for the current stage. Decide in
  clip-plan JSON, render with ffmpeg, verify with ffprobe.
  ```

- In chat, reference the files explicitly (`@SKILL.md`) for the
  first request in a session; after that the rule carries it.

## Gemini CLI

- Gemini CLI reads `GEMINI.md` context files and supports skills /
  extensions in recent versions — verify current mechanisms.
- Setup mirroring Cursor: keep the skill in the repo, add a
  `GEMINI.md` (or merge into existing) with the same pointer text as
  the Cursor rule above, adjusted to the skill's path.
- Long transcripts: Gemini's large context helps Stage 1–2 mining,
  but timestamps must still come from a timed transcript or
  transcription tool — a big context window does not make invented
  timestamps accurate. Mark estimates `~`.

## ChatGPT (custom GPT / Projects adaptation)

ChatGPT does not run this repo or ffmpeg, so adapt honestly:
**plan-only mode**.

1. Create a custom GPT (or Project) and upload `SKILL.md` plus the
   references you use most (hook-score-rubric, hook-library,
   caption-system, platform-matrix, retention-editing). Respect
   upload limits; prioritize over uploading everything.
2. Instructions for the GPT, adapted from the contract:

   ```text
   You are the Short-Form Clip System. Follow the uploaded SKILL.md:
   mine moments, score 0-100 with per-criterion reasons, architect
   hook/context/payoff/loop, write caption chunks and platform
   variants, plan cadence, always include the rejected list.
   You cannot cut video or measure loudness: output a clip-plan JSON
   and caption scripts for the user to render with ffmpeg/Remotion/
   HyperFrames. Never invent timestamps: if the transcript has none,
   mark estimates with ~. Scores are heuristics, not predictions.
   ```

3. The user renders locally with `scripts/clip_cut.py` and the
   templates in this repo. Keep the word-timing JSON as the caption
   source of truth (see
   [transcription-and-captions-advanced.md](transcription-and-captions-advanced.md)).

## Any other agent (Copilot, OpenCode, Windsurf, …)

If it can read files in a repo, it can use this skill:

- Put the skill folder in the repo; point the agent's context/rules
  file (`AGENTS.md` where supported) at `SKILL.md`.
- First prompt: "Read SKILL.md in short-form-clip-system and follow
  it. Load references on demand. Source: …, goal: …, platforms: …"
- If the agent cannot execute shell commands, it is plan-only:
  clip-plan JSON + caption scripts out, rendering done by you or by
  an agent that can run ffmpeg. Do not let a plan-only agent claim
  files were cut or verified.

## Keeping behavior identical across agents

- One `clip-plan.json` per source recording, in version control.
  Agents propose plan changes; renders derive from the plan.
- One `results.md` calibration log (scores vs 48h outcomes) that
  every agent reads before scoring — the rubric drifts toward what
  *this* audience rewards, whoever is operating.
- If an agent's output violates the contract (invented timestamps,
  no rejected list, identical cross-platform copy), the fix is a
  sharper pointer/rule, not a longer prompt each time.
