# Sound Design — Loudness, Music, and Voice

Specs as of **December 2026**. Important honesty note: TikTok,
Instagram Reels, and YouTube Shorts do **not** publish an official
loudness target for uploads. The numbers below are the **industry
consensus** editors deliver to, chosen so platform normalization (all
three do normalize playback loudness to some degree) has the least
work to do. Verify against current platform docs before a big
campaign. Sources: [sources.md](sources.md).

## Loudness targets (consensus, not official)

| Measure | Target | Why |
|---|---|---|
| Integrated loudness | **−14 LUFS** | Matches the normalization neighborhood of all three platforms; louder masters get turned down, quieter ones sound weak next to other clips |
| True peak | **−1 dBTP** | Headroom for lossy re-encoding; peaks at 0 dBFS clip after AAC/Opus transcoding |
| Loudness range | Keep it tight for talking head | A whisper-to-shout clip gets normalized to its average and the quiet parts vanish |

Measure **after** the final edit and mix, on the exported file, not
on the timeline. A clip that leaves at −20 LUFS will sound broken in
a feed even if it sounded fine in headphones.

## Voice chain (starting points, adjust by ear)

1. **High-pass filter at ~80 Hz** — removes rumble, desk thumps, and
   mic handling noise below the voice. If the voice is deep, try
   60–70 Hz; if it is thin, 80–100 Hz is safe.
2. **De-ess / tame harshness** if sibilants spike; phone and laptop
   speakers exaggerate the 6–9 kHz region.
3. **Presence lift around 2.5–4.5 kHz** (small, +1.5 to +3 dB,
   wide bell) for intelligibility on small speakers. This is the
   band that carries consonant clarity; overdoing it sounds harsh
   and fatiguing.
4. **Compression:** gentle leveling so sentence ends do not drop away.
   Aim for consistent perceived volume word to word; the loudness
   meter alone will not tell you this — listen at low volume on a
   phone speaker, which is how the clip will actually be heard.
5. **Limiter last**, ceiling −1 dBTP, catching peaks only. If the
   limiter is working constantly, the mix before it is too hot.

## Music under voice

- **Level:** music bed sits roughly **12–18 dB under the voice**
  (heuristic range). At 12 dB it is clearly present and energetic;
  at 18 dB it is texture. Tutorials and serious topics toward the
  quiet end; trend/hook clips toward the loud end. If a viewer has
  to strain for any word, the music is too loud regardless of meters.
- **Ducking (sidechain or manual automation):** attack **80–150 ms**,
  release **300–500 ms** as starting values. Faster attack chops the
  music audibly; slower release leaves a hole after each sentence.
  Duck by ~4–8 dB under speech rather than muting the bed entirely.
- **Choose music that leaves the voice band empty.** Sparse,
  midrange-light tracks sit under speech; dense vocal tracks fight
  the speaker even at low level. If the track has lyrics, it is
  almost never right under a talking head.
- **Rights:** use platform-licensed libraries or properly licensed
  tracks for anything commercial. A trending sound available in-app
  is not automatically licensed for a brand post, and a track fine
  on one platform may be muted on another. Export clean masters and
  add platform-native audio in-app when the trend *is* the point.
- **Music as pattern interrupt:** a beat drop or a sudden duck-out
  under the payoff line is an audio interrupt (see
  [retention-editing.md](retention-editing.md)). Silence for half a
  second before the payoff line makes it land harder.

## Sound effects

- SFX support cuts and emphasis: whoosh on transitions, pop on label
  appearance, subtle riser into the payoff. Keep them **below** the
  voice and consistent in style across a series — SFX are part of
  series identity.
- One SFX family per package. Mixing cartoon pops with cinematic
  booms reads as amateur.
- Never SFX over the payoff word itself; place it in the breath
  before or the beat after.

## Two-pass loudnorm with ffmpeg

Single-pass `loudnorm` measures and corrects in one go and can
overshoot into clipping on peaky material. The reliable route is
**two-pass**: measure first, then apply with the measured values.

Pass 1 — measure:

```bash
ffmpeg -i clip.mp4 -vn -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null -
```

Pass 2 — apply using the JSON values from pass 1
(`measured_I`, `measured_TP`, `measured_LRA`, `measured_thresh`,
`offset`), with `linear=true` when the measured values allow it:

```bash
ffmpeg -i clip.mp4 -af loudnorm=I=-14:TP=-1:LRA=11:\
measured_I=-19.2:measured_TP=-3.1:measured_LRA=6.4:\
measured_thresh=-29.5:offset=0.4:linear=true \
-c:v copy -c:a aac -b:a 160k -ar 48000 clip_loud.mp4
```

Rules:

- Loudnorm resamples internally (192 kHz); always set the output
  sample rate explicitly (`-ar 48000`) or files come out at odd rates
  some players handle badly.
- If `linear=true` is impossible (the required gain would push peaks
  past −1 dBTP), ffmpeg falls back to dynamic mode, which can pump.
  Fix the source instead: limit peaks first, then loudnorm.
- Re-measure the output file. Trust the measurement of the file you
  ship, not the settings you typed. See
  [troubleshooting.md](troubleshooting.md) for loudnorm clipping.

## Audio QA checklist

- [ ] Integrated loudness ≈ −14 LUFS, true peak ≤ −1 dBTP, measured
      on the exported file.
- [ ] Voice intelligible at low volume on a phone speaker.
- [ ] Music 12–18 dB under voice; ducking smooth, no pumping holes.
- [ ] No clicks at edit splices (2–4 frame crossfades).
- [ ] HPF applied; no rumble; sibilants not harsh.
- [ ] Music/SFX rights cleared for every platform it will post to.
- [ ] First audio is the hook word — no sting, no silence, no logo
      sound (see [retention-editing.md](retention-editing.md)).
