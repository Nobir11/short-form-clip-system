# AGENTS.md — short-form-clip-system

Any AI agent (Claude, Codex, Cursor, Gemini CLI, Copilot, OpenCode,
ChatGPT with file access) working in a project that includes this skill:

1. **Read `SKILL.md` first.** It is the operating system: editing
   modes, 7-stage workflow, retention architecture, quality gates,
   execution protocol, output format.
2. **Load references on demand**, only for the stage you are in:
   `references/hook-score-rubric.md`, `hook-library.md`,
   `retention-editing.md`, `caption-system.md`,
   `transcription-and-captions-advanced.md`, `sound-design.md`,
   `broll-and-visuals.md`, `title-and-thumbnail.md`,
   `platform-matrix.md`, `troubleshooting.md`.
3. **Decide in JSON, render with tools, verify with ffprobe.**
   Plans live in a clip-plan JSON (schema: `templates/clip-plan.json`).
   Scripts in `scripts/` are stdlib Python + ffmpeg; run them, read
   their output, report measured numbers (duration, resolution, LUFS).
4. **Order of operations:** select → silence-trim → cut/reframe →
   captions → loudness. Never caption before trimming.
5. **Never invent** timestamps, metrics, or platform specs. Mark
   estimates `~`. Scores are heuristics with reasons, not predictions.
6. **Source media is read-only.** Fixes are plan changes + re-renders.
7. Deliver the clip package format from SKILL.md, including the
   rejected-moments list.

Install guides: `references/claude-code-guide.md` (Claude),
`references/other-agents-guide.md` (everyone else).
