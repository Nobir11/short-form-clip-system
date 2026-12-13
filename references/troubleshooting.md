# Troubleshooting — When the Render Is Wrong

Diagnose from measurements, not vibes: `ffprobe` the output, extract
frames, measure loudness, diff the caption JSON against the audio.
Fixes are plan changes + re-renders; **source media is read-only**.
Tool behavior as of Dec 2026. Sources: [sources.md](sources.md).

## Quick diagnosis table

| Symptom | Likely cause | First check |
|---|---|---|
| Choppy / stuttery motion | Variable frame rate source, or fps conversion | `ffprobe` stream fps + `avg_frame_rate` vs `r_frame_rate` |
| Captions drift later over time | Captioned pre-edit audio; VFR source; wrong fps assumed | Compare last card time vs clip duration |
| Audio clipping / harsh peaks | Peaks at 0 dBFS; limiter ceiling too high; loudnorm overshoot | True-peak measurement of exported file |
| Face cut off after reframe | Center crop on off-center speaker; no tracking | Extract frames at 0s, mid, end |
| Loudnorm output clips or pumps | Single-pass on peaky material; `linear=true` impossible | Re-run two-pass, read measured values |
| Captions cover mouth / UI | Caption band too high/low; safe zones ignored | Frame grab vs safe-zone table |
| Blurry / soft vertical | Upscaled low-res source; low bitrate | Source resolution; export CRF/bitrate |
| Audio out of sync after cut | Stream-copy cut on non-keyframe; VFR | Re-encode cut; check `-ss` placement |
| Black bars / wrong aspect | SAR not 1:1; rotation metadata ignored | `ffprobe` SAR, rotation side-data |
| File huge / upload rejected | Bitrate too high; wrong codec/profile | `ffprobe` codec, bitrate, duration |

## Choppy FPS / stuttery motion

Phone and screen recordings are often **variable frame rate (VFR)**.
Editors and ffmpeg filters that assume constant fps produce stutter,
and caption timing computed against wall-clock can drift.

- Probe first: `ffprobe -select_streams v -show_entries stream=avg_frame_rate,r_frame_rate,codec_name,width,height -of default=noprint_wrappers=1 input.mp4`
- Normalize to constant fps early in the pipeline, matching the
  source's dominant rate (30 or 60 for most talking head; do not
  invent 60 from 30 — it adds no motion and can judder):
  `ffmpeg -i in.mp4 -vf fps=30 -c:a copy out.mp4` as a mezzanine,
  then cut from that.
- If motion still stutters after CFR conversion, check whether the
  *source itself* dropped frames (screen recordings under load do).
  No filter recovers frames that were never captured; cut around the
  worst judder or accept it.

## Caption drift

- **Drift grows over the clip** → captions were timed on pre-edit
  audio, or the source is VFR, or the render assumed a different
  fps. Fix: transcribe the finished clip (cut first, caption
  second — see
  [transcription-and-captions-advanced.md](transcription-and-captions-advanced.md)).
- **Constant offset** (all cards early/late by the same amount) →
  clip start offset not subtracted; caption times are source-relative
  instead of clip-relative. Subtract the clip start from every word
  time in the JSON and re-derive.
- **One card wrong** → a mis-heard word with bad timing, or a manual
  edit in one format only. Fix in the word-timing JSON (the source
  of truth), re-derive SRT/ASS/props.
- Verify with three spot checks: first card, payoff card, last card,
  each against the audio waveform or by ear.

## Audio clipping

- Measure true peak on the **exported** file; timeline meters lie
  after AAC encoding. Target ≤ −1 dBTP (see
  [sound-design.md](sound-design.md)).
- If peaks clip: lower the limiter ceiling to −1 dBTP, reduce input
  gain before the limiter, and check the music bed is not summing
  with voice peaks (ducking attack too slow lets transients stack).
- Harshness without clipping is usually presence EQ (2.5–4.5 kHz)
  overdone or sibilance; back off the lift, de-ess, re-listen on a
  phone speaker.

## Loudnorm clipping or pumping

- **Clipping after loudnorm:** single-pass mode estimated wrong, or
  `linear=true` gain pushed peaks past the TP ceiling. Use the
  two-pass workflow in sound-design.md and read the measured JSON:
  if `measured_TP` + required gain > −1, limit peaks *before*
  loudnorm so linear mode is possible.
- **Pumping (volume breathing):** dynamic mode is riding gain.
  Same fix: pre-limit, then two-pass with `linear=true`.
- **Odd sample rate in output:** loudnorm resamples internally;
  always set `-ar 48000` on export.
- **Still quiet after loudnorm:** you measured a different file than
  you shipped, or a later step (caption burn-in re-encode) reset
  audio. Re-measure the final file, every time.

## Reframe cuts the face

- Center crop assumes a centered speaker. If the speaker sits
  off-center, set an explicit crop x-offset on the active speaker,
  or fall back to blurred-background fill (the `clip_cut.py`
  default), or stacked split for two speakers. See
  [broll-and-visuals.md](broll-and-visuals.md).
- Speaker moves: a static crop will slice them at some point.
  Extract frames at start/middle/end and at the widest gesture;
  if any frame fails, widen the crop, track, or use blurred fill.
- Check headroom after reframe: head inside the top 250 px safe
  zone, mouth clear of the caption band (y ≈ 1190–1400).

## Captions in the wrong place

- Bottom UI eats captions → caption band too low. Universal safe
  zones (1080×1920): top 250, bottom 480, right 150, left 60;
  caption band y ≈ 1190–1400.
- Right rail covers text → lines too wide or right-aligned. Center
  with margins; max ~80% of frame width.
- Captions cover the mouth → band too high for this framing, or the
  reframe put the face low. Move the band or reframe; never cover
  the mouth.
- Hook text and captions collide → hook text belongs top-third,
  first ~3s only; captions in their band. Separate zones, always.

## Sync, aspect, and file problems

- **Audio/video out of sync after cutting:** stream-copy (`-c copy`)
  cuts snap to keyframes and can offset audio. For frame-accurate
  clip starts, re-encode (as `clip_cut.py` does) with `-ss` before
  `-i` plus re-encode, and verify duration with ffprobe.
- **Stretched or squeezed picture:** sample aspect ratio not 1:1, or
  rotation metadata (phone portrait video) ignored by a filter.
  Normalize with `setsar=1` and let ffmpeg apply rotation before
  scaling/cropping; verify output is exactly 1080×1920.
- **Soft/blurry:** source below 1080 wide upscaled, or CRF too high.
  Export H.264, CRF ~18–20, `yuv420p`, faststart; a 1080×1920
  talking-head clip at CRF 19 is typically a few MB per 10s
  (heuristic — measure yours).
- **Upload rejected / processing stuck:** wrong codec (use H.264 +
  AAC), odd dimensions (must be even), or duration over the
  platform's current limit. Verify current limits (Dec 2026 specs
  move); ffprobe the file before blaming the platform.

## The verify loop (every render)

1. `ffprobe`: duration, 1080×1920, fps, codecs, SAR.
2. Frame grabs at 0s / payoff / end: hook text, safe zones, face,
   captions, cover quality.
3. Loudness + true peak on the exported file (≈ −14 LUFS, ≤ −1 dBTP).
4. Caption spot checks: first, payoff, last card vs audio.
5. Watch once muted, once with sound, once on a phone if possible.

Report measured numbers (duration, resolution, LUFS, true peak), not
"looks fine". If a check fails, change the plan and re-render; never
patch the source.
