# Using This Skill in Claude Code

Install, invocation, and prompt patterns for Claude Code. Skill
format notes (progressive disclosure, frontmatter) reflect the
Agent Skills format as of **Dec 2026** — verify against current
Claude Code docs, as paths and invocation details evolve.
Sources: [sources.md](sources.md).

## How the skill loads (progressive disclosure)

Agent Skills load in three levels, so a big skill costs little
context until used:

1. **Metadata** — `name` + `description` from `SKILL.md` frontmatter
   are always visible. The description is the trigger: it states what
   the skill does and when to use it (kept ≤1024 characters; `name`
   is kebab-case and matches the folder name,
   `short-form-clip-system`).
2. **SKILL.md body** — loaded when the skill triggers: the workflow,
   quality gates, output format.
3. **References / templates / scripts** — loaded or run on demand,
   only for the stage you are in. That is why the deep material
   lives in `references/` instead of bloating `SKILL.md`.

Practical consequence: you do not need to paste reference files into
chat. Ask for the stage; the agent loads what it needs.

## Install

Personal skills (available in every project):

```bash
git clone https://github.com/Nobir11/short-form-clip-system \
  ~/.claude/skills/short-form-clip-system
```

Project skills (shared with the repo, available in that project):

```bash
mkdir -p .claude/skills
git clone https://github.com/Nobir11/short-form-clip-system \
  .claude/skills/short-form-clip-system
```

Or with the skills CLI, if you use it:

```bash
npx skills add Nobir11/short-form-clip-system
```

Requirements for the cutting scripts: Python 3.9+ and `ffmpeg` /
`ffprobe` on PATH. Planning (mining, scoring, hooks, captions,
cadence) needs neither. Optional, for transcription:
`pip install faster-whisper` (see
[transcription-and-captions-advanced.md](transcription-and-captions-advanced.md)).

Update later with `git -C ~/.claude/skills/short-form-clip-system pull`
(or the project path). If you forked and edited references, merge
carefully — your calibration notes are the valuable part.

## Invocation

- **Automatic:** describe the job ("find clips in this podcast
  transcript") and the description trigger should load the skill.
- **Explicit:** invoke by name where your Claude Code version
  supports it:

  ```text
  /short-form-clip-system
  ```

  then state the job, or combine: `/short-form-clip-system` followed
  by your source and goal. If explicit invocation is unavailable in
  your version, naming the skill in plain text ("Use the
  short-form-clip-system skill on…") achieves the same load.
- **Stage-scoped:** "Use short-form-clip-system, Stage 2 only: score
  these segments" keeps the agent from running the full pipeline
  when you only want one stage.

## Prompt patterns that work

Give source + goal + platforms + constraints. The skill asks only
for what is missing and states assumptions.

```text
Use short-form-clip-system. Source: podcast-ep42.mp4 (45 min) in this
folder, transcript at ep42.srt. Goal: authority + followers.
Platforms: TikTok, Reels, Shorts. 5 clips, 1/day. Captions in
English. No CTA beyond follow. Plan first, show me the clip table,
then cut with ffmpeg after I approve.
```

```text
Use short-form-clip-system on this transcript (no timestamps).
Plan-only mode, mark estimated times with ~. I want the 3 strongest
moments with scores and reasons, plus the rejected list.
```

```text
Clips are approved in clip-plan.json. Render them: vertical reframe,
burn captions, loudness -14 LUFS / -1 dBTP. Verify each file with
ffprobe and report duration, resolution, LUFS, true peak.
```

```text
Last week's clips: completion high, reach low on clips 2 and 4.
Use the skill's diagnosis loop: what does that imply, and what
changes in this week's selection and hooks?
```

## Recommended project layout

```text
my-clips-project/
  source/
    podcast-ep42.mp4          # read-only originals
    podcast-ep42.srt          # source transcript if any
  plans/
    clip-plan.json            # decisions (schema: templates/clip-plan.json)
    captions/
      clip-01.words.json      # word timings, source of truth
      clip-01.srt             # derived
  clips/
    clip-01-posting-daily.mp4 # rendered outputs
    clip-01-cover.jpg
  package.md                  # the delivered clip package
  results.md                  # 48h metrics vs scores (calibration log)
```

Rules that keep agents honest in this layout: source media is
read-only; fixes are plan changes + re-renders; every render is
verified with ffprobe and measured loudness before it is reported
done. See [troubleshooting.md](troubleshooting.md).

## Permissions and safety notes

- The scripts are stdlib Python + ffmpeg; read them before first run
  in a client project, as with any skill. `clip_cut.py` only runs
  ffmpeg on files named in your plan; `hook_score.py` only reads
  text you pass it.
- Transcription with hosted APIs sends audio off-machine. Prefer
  local faster-whisper for client recordings, or get explicit
  client consent for uploads.
- Rights: only repurpose recordings you own or are licensed to clip.
  The skill asks when ownership is unclear — answer it honestly.
