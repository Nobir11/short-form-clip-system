# Transcription and Captions — Advanced Workflow

The caption *rules* (chunking, emphasis, safe zones) live in
[caption-system.md](caption-system.md). This file is the *machinery*:
getting word-level timestamps, surviving the edit, and rendering
karaoke-style captions. Tool behavior as of **Dec 2026**; verify
versions/flags against current docs. Sources: [sources.md](sources.md).

## The one rule that prevents most pain

**Cut first, caption second.** Silence-trimming, pause surgery, and
reordering all shift timing. Captions generated before the edit are
wrong after it, and re-timing by hand is where drift bugs breed.
Order of operations:

1. Select moments (transcript of the *source* is fine for mining).
2. Silence-trim and cut/reframe each clip to its final form.
3. Transcribe the **finished clip** (or map word timings through the
   edit) for captions.
4. Chunk, emphasize, render, QA.

Agents decide; deterministic engines render. The agent chooses
moments, hooks, chunk breaks, and emphasis; Whisper/ffmpeg/Remotion/
HyperFrames execute those decisions exactly. Do not ask a language
model to guess timestamps it cannot derive — mark estimates `~`.

## Getting word-level timestamps

### faster-whisper (recommended default)

`faster-whisper` (CTranslate2 reimplementation of Whisper) is fast on
CPU, supports word timestamps, and is a common choice for agent
pipelines:

```bash
pip install faster-whisper
```

```python
from faster_whisper import WhisperModel

model = WhisperModel("large-v3", device="auto", compute_type="auto")
segments, info = model.transcribe(
    "clip-01.mp4",
    word_timestamps=True,
    vad_filter=True,          # skip long silences; helps alignment
    language=None,            # or "en" etc. if known — faster + safer
)
words = [
    {"word": w.word.strip(), "start": round(w.start, 3),
     "end": round(w.end, 3), "prob": round(w.probability, 3)}
    for seg in segments for w in (seg.words or [])
]
```

- **Model size tradeoff:** `large-v3` for final captions when compute
  allows; `medium`/`small` for mining passes. Smaller models
  mis-hear names and numbers more — exactly the words captions must
  get right.
- **Language:** pass it explicitly when known. Auto-detect on a
  30-second clip with mixed-language speech (e.g. Bangla-English)
  can flip mid-clip.
- **`initial_prompt`:** seed it with speaker names, brand terms, and
  product names to bias spelling ("Maya Rahman, Growthy, Nobir").
  This fixes more caption errors than any post-edit.
- Low `prob` words (< ~0.5, heuristic) are your human-review list:
  print them, fix names/numbers, then render.

### Alternatives

- **OpenAI Whisper (reference implementation):** same word-timestamp
  idea (`--word_timestamps True`, JSON output), slower; fine if
  already installed.
- **Hosted APIs** (OpenAI, Deepgram, AssemblyAI class): word timings
  plus diarization; watch cost per minute, data-privacy terms, and
  whether client audio may leave the machine. Never upload client
  recordings to a third party without the client's knowledge.
- **Platform auto-captions** (TikTok/Reels/Shorts in-app): free and
  native-looking, but you do not control chunking, emphasis, safe
  zones, or spelling, and they differ per platform. Acceptable for
  speed; burned-in captions win for series consistency and muted
  autoplay surfaces where auto-captions may not show.

## From words to caption cards

Chunking rules are in caption-system.md; the timing mechanics:

- **1–5 words per card** for karaoke/fast styles; 3–6 for standard
  chunked captions. Max **2 lines** per card.
- **Minimum display ~0.8–1.3s per card** (heuristic range; faster
  styles toward 0.8s, explainer toward 1.3s). If speech outruns the
  minimum, merge cards rather than flashing text — or switch that
  passage to karaoke highlighting within a longer card.
- **Cap height ≥ ~4% of frame height** (≈77 px on 1920) so captions
  survive phone viewing; see safe zones in
  [broll-and-visuals.md](broll-and-visuals.md) (caption band
  y ≈ 1190–1400).
- Card start = first word start; card end = next card start (or last
  word end + 0.3s). No gaps over speech, no overlap between cards.
- Keep a **word-timing JSON** per clip as the source of truth.
  SRT/ASS/render props are all derived from it; fix errors in the
  JSON, re-derive, never hand-edit three formats.

## Karaoke (word-by-word highlight) rendering

Karaoke = the current word changes color/weight as it is spoken.
It suits high-energy, fast, hook-driven clips; it can feel frantic
on calm explainers. Decide per series, not per clip.

- **ASS subtitles** (ffmpeg/libass): use `\k` karaoke tags per word
  with centisecond durations, or per-word `\t` color transforms.
  ASS gives precise control and burns in with one ffmpeg pass.
  Watch font availability on the render machine — libass silently
  substitutes missing fonts.
- **Remotion** (React): word timings become props; each word is a
  component with frame-accurate highlight, springs, and layout.
  Best when captions are part of a designed motion system.
  **Licensing:** Remotion is free for individuals and small teams;
  companies above the small-team threshold (historically >3 people)
  need a paid company license — verify current terms before
  commercial/client use (Dec 2026).
- **HyperFrames** (HTML-based, Apache-2.0): captions as HTML/CSS
  animated in a browser-rendered composition. Permissive license;
  good fit when the team already writes HTML/CSS and wants
  design-system reuse.
- **ffmpeg drawtext/subtitles** for simple chunked captions:
  `scripts/clip_cut.py` burns `.srt` this way. Fine for standard
  style; karaoke needs ASS or a composition engine.

Whichever engine: the agent emits decisions (chunks, emphasis words,
timings) as JSON; the engine renders deterministically; ffprobe and
a frame grab verify the output. Same JSON in → same video out.

## Multilingual and mixed-language timing

- Whisper-family models handle many languages but word-timestamp
  quality varies; for lower-resource languages, budget a human
  review pass on names/numbers and consider segment-level timing
  with manual chunking.
- Mixed-language speech: transcribe in the dominant language, fix
  the other language's terms in the word JSON (seed them via
  `initial_prompt`), and caption in the audience's mix per
  caption-system.md. Do not machine-translate idioms word for word.
- RTL scripts: verify shaping and line-break order in the actual
  render (libass/Remotion), not just in the JSON.

## Caption QA (advanced)

- [ ] Transcribed the finished clip, not the pre-edit source.
- [ ] Low-probability words reviewed; names/numbers/brands correct.
- [ ] Cards 1–5 words (karaoke) or 3–6 (standard), ≤2 lines,
      ≥0.8s each, cap height ≥4% of frame height.
- [ ] Captions inside safe zones; mouth never covered.
- [ ] Payoff card appears *with* the words, never before.
- [ ] Spot-checked first, payoff, and last cards against audio.
- [ ] Word-timing JSON saved with the clip plan for re-renders.
