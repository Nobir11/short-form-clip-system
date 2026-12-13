# Changelog

## v2.0.0 — 2026-12-13
The complete short-form editing system. Researched against Dec 2026
skill-authoring, retention-editing, caption safe-zone, and loudness
practice (see `references/sources.md`).

- **SKILL.md rewritten**: progressive disclosure, 5 editing modes
  (podcast / talking head / tutorial / UGC ad / faceless), per-second
  retention architecture, agent execution protocol, pass/fail quality
  gates.
- **9 new references**: retention editing, sound design (LUFS,
  ducking, SFX), b-roll & visuals, 30+ hook library, title &
  thumbnail, advanced transcription/captions (whisper, karaoke),
  troubleshooting, Claude Code guide, other-agents guide, sources.
- **4 new tested scripts** (6 total): `transcript_moments.py`
  (transcript → ranked clip plan), `silence_trim.py`,
  `loudness.py` (two-pass −14 LUFS, verified), `caption_style.py`
  (SRT → styled ASS, platform safe-zone presets, karaoke).
- **Templates**: clip plan, caption presets, posting calendar,
  client brief. **Examples**: second worked package (talking-head
  tutorial). **Evals**: prompts + expected-behavior checklist.
- **AGENTS.md** so non-Claude agents pick the skill up natively.

## v1.0.0 — 2026-12-13
Initial release: 6-stage repurposing workflow, Hook Score rubric,
caption system, platform matrix, `clip_cut.py`, `hook_score.py`,
podcast worked example.
