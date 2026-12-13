# Sources

Research consulted for v2.0.0 of this skill. **Accessed 2026-12-13.**
Platform specs, tool licensing, and agent-skill format details change;
verify against current primary docs before relying on any number here
for a campaign or a commercial deployment. Where this skill states a
timing, size, or loudness value, it is labeled in place as a spec, an
industry consensus, or an editor heuristic — none of the sources
below turn a heuristic into a guarantee.

## Agent skill format and best practices

- Claude Skills guide — progressive disclosure, description-as-trigger,
  frontmatter conventions.
  https://roughworks.ca/blog/claude-skills-guide/
- Skill best practices — structure, naming (kebab-case, folder match),
  description length, reference organization.
  https://www.agskills.dev/dboeckli/ai-agent-skills/skill-best-practices
- Writing agent skills — practical authoring guidance.
  https://stdout.adegoodyer.com/posts/writing-agent-skills
- Best Claude Code skills — ecosystem survey and usage patterns.
  https://geekbye.com/blog/best-claude-code-skills

Used in: `claude-code-guide.md`, `other-agents-guide.md`, and the
skill's overall structure.

## Retention, hooks, and pacing

- Pacing for retention (CapCut course material) — pattern interrupts,
  pause surgery, early re-hooks.
  https://www.scientificdev.net/courses/capcut-from-basics-to-professional/pacing-for-retention/
- Anatomy of a 60-second video hook — hook window, open loops,
  structure of the first seconds.
  https://brandexvideo.com/blog/anatomy-of-a-60-second-video-hook

Used in: `retention-editing.md`, `hook-library.md`,
`hook-score-rubric.md`.

## Captions and safe zones

- Short-form caption safe zones 2026 — per-platform UI overlays,
  caption placement.
  https://sodaclip.com/blog/short-form-caption-safe-zones-2026/
- Vertical safe zones 9:16 — universal safe-zone values for
  1080×1920 (top/bottom/right/left margins, caption band).
  https://framekitstudio.com/guides/vertical-safe-zones-9x16-youtube-chapters

Used in: `caption-system.md`,
`transcription-and-captions-advanced.md`, `broll-and-visuals.md`,
`platform-matrix.md`, `title-and-thumbnail.md`.

## Sound and loudness

- Audio loudness / LUFS guide — −14 LUFS integrated, −1 dBTP
  consensus targets and normalization behavior.
  https://www.splycerai.com/guides/audio-loudness-lufs
- Faceless reels music and sound design — music-under-voice levels,
  ducking practice.
  https://myfacelessreels.com/blog/faceless-reels-music-and-sound-design

Used in: `sound-design.md`, `troubleshooting.md`. Note: no platform
publishes an official upload loudness target; −14 LUFS / −1 dBTP is
industry consensus, labeled as such wherever it appears.

## Code-driven editing tools

- Code-driven video editing — agents decide, deterministic engines
  render; ffmpeg stitching and loudnorm workflows.
  https://www.danilbogdan.com/blog/code-driven-video-editing/
- Remotion vs HyperFrames — React vs HTML composition, licensing
  (Remotion company-license threshold; HyperFrames Apache-2.0).
  https://makemoonshot.co/blog/remotion-vs-hyperframes

Used in: `transcription-and-captions-advanced.md`,
`troubleshooting.md`, `other-agents-guide.md`.

## How to cite and update

- When a reference file states a number from these sources, it names
  the kind of claim (spec / consensus / heuristic) and points here.
- Re-check the safe-zone and loudness sources when platforms ship UI
  or normalization changes; update the numbers and this access date
  together, in the same commit.
- Prefer primary platform/tool documentation over blog summaries
  when the two disagree, and note the disagreement in the commit
  message.
