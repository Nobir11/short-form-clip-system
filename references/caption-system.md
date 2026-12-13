# Caption & On-Screen Text System

Captions are the clip's second voice. A large share of short-form
viewing happens muted, in feeds, on trains. If the captions fail, the
clip fails for those viewers no matter how good the audio is.

## The three text layers (never confuse them)

1. **Text hook** — top-third, first ~3 seconds only. 4–9 words, a
   rewrite of the promise, not a transcript. ("Posting daily killed
   our sales")
2. **Burned-in captions** — every spoken word, chunked, caption zone
   (roughly y 58–74%), for the whole clip.
3. **Post copy** — the caption under the post. Platform-specific
   (see platform-matrix.md). Not burned in.

Stacking layer 1 and 2 in the same zone, or burning the post copy into
the video, are the two most common amateur tells.

## Chunking rules

- **3–6 words per chunk.** One phrase, one breath, one screen.
- Break on phrase boundaries: after commas, before conjunctions, at
  clause edges. Never split "New / York", a name, or a number from its
  unit ("127 / orders" is wrong; "127 orders" is one chunk).
- **Minimum display 0.8s** per chunk; if speech is faster, merge
  chunks rather than flashing text. Maximum ~2.5s; long chunks feel
  frozen.
- Sync to speech onset within ~0.1s. Captions that lag feel broken;
  captions that lead spoil punchlines. For a payoff line, the chunk
  appears *with* the words, never before.
- Line length: max ~2 lines, ~18–22 characters per line at typical
  caption sizes on 1080-wide canvas. Center-aligned, consistent
  position — jumping captions exhaust viewers.

Example chunking of one sentence:

> "We posted every day / for 90 days / and sales went DOWN. /
> The algorithm / wasn't punishing us. / Our own team / was burned out."

## Emphasis rules

- Emphasize **1–2 words per chunk maximum**, by color (brand accent) or
  weight. Emphasis targets: numbers, negations ("never", "down",
  "stop"), the payoff noun/verb, names.
- If everything is emphasized, nothing is. A chunk with 3+ highlighted
  words reads as shouting.
- Keep one accent color for the whole package; changing caption colors
  per clip destroys series recognition.
- ALL CAPS only for single-word emphasis, never whole chunks (except
  deliberate one-word screens: "DOWN.").

## Readability rules

- Font: bold grotesque (Inter, Poppins, Montserrat class), heavy
  weight, tight leading. Minimum effective size ~54px on 1080×1920 for
  captions; text hook 72–96px.
- Contrast: white text needs a dark stroke, shadow, or translucent
  backing box over bright footage. Test on the brightest frame, not
  the average frame.
- Safe zones: captions end above the bottom UI (~y 74%), clear of the
  right action rail. See platform-matrix.md.
- No caption chunk may cover the speaker's mouth. Viewers lip-read
  more than they realize; covering the mouth feels wrong even muted.

## Timing workflow

1. Start from word-level transcript timestamps.
2. Group words into chunks by the rules above; chunk start = first
   word start, end = next chunk start (or last word end + 0.3s).
3. Export `.srt` per clip (relative to clip start, not source time)
   for burn-in with `scripts/clip_cut.py`, or hand the chunk list to
   the editor.
4. Spot-check three moments: first chunk (sync), payoff chunk
   (emphasis + no spoiler lead), last chunk (doesn't vanish early).

## Multilingual & mixed-language captions

- Caption in the **audience's** language, which may differ from the
  speaker's. A Bangla-speaking creator selling to global founders may
  speak Bangla on camera and caption in English, or the reverse.
- **Mixed audiences** (e.g. Bangla-English): caption the way the
  audience actually talks. Keep technical terms, tool names, and
  numbers in English ("content system", "127 orders"); sentence glue
  in the local language. Forcing pure translation of marketing terms
  reads artificial and slows comprehension.
- Script choice matters: Bangla audiences split between Bangla script
  and Roman Bangla (Banglish) by platform and age. Match the account's
  existing comment language; do not guess. When unsure, Bangla script
  for Facebook/YouTube, and test Roman on TikTok/Reels.
- Numbers stay as digits in every language ("90 days", "৯০ দিন" only if
  the whole caption system uses local digits consistently).
- Never machine-translate idioms word for word. Rewrite the chunk to
  the equivalent local phrase or keep the original phrase as a quoted
  term.
- RTL languages: verify chunk order and punctuation rendering in the
  editor before burn-in; ffmpeg/libass handles shaping, but line
  breaks need human checking.

## Caption QA checklist

- [ ] Every spoken word captioned; no silent gaps over speech.
- [ ] Chunks 3–6 words, phrase-boundary breaks, ≥0.8s each.
- [ ] ≤2 emphasized words per chunk; one accent color.
- [ ] Text hook separate zone, gone after ~3s.
- [ ] Safe zones respected on the target platform.
- [ ] Mouth never covered; readable on brightest frame.
- [ ] Payoff chunk synced, not leading.
- [ ] Names, numbers, and terms spelled as the speaker's brand spells
      them.
