# B-Roll and Visuals — What to Show While They Talk

A talking head alone can carry a strong moment, but most clips hold
attention better when the picture changes with the idea. This file
covers when to cut away, what to cut to, and how to keep visuals
inside the safe zones. Timings and sizes are **heuristics**
(Dec 2026); safe-zone numbers are the universal cross-platform
values below — verify against current app UI on a real device.
Sources: [sources.md](sources.md).

## Universal safe zones (1080×1920)

Design once for the intersection of TikTok, Reels, and Shorts UI:

| Edge | Keep clear | What lives there |
|---|---|---|
| Top | 250 px | Platform chrome: search, tabs, "Following / For You" |
| Bottom | 480 px | Username, description, music ticker, CTA buttons |
| Right | 150 px | Action rail: like / comment / share / save |
| Left | 60 px | Breathing margin; some UI and cropping variance |

- **Caption band: y ≈ 1190–1400** (of 1920) — below the face, above
  the bottom UI, clear of the right rail when text is centered with
  margins. See [caption-system.md](caption-system.md).
- **Text hook:** below the top 250 px, roughly y 300–520, first ~3s
  only. Never in the caption band at the same time as captions.
- **Face:** eyes around y 30–40% of frame height reads natural and
  leaves the caption band clear of the mouth.
- Anything important — a product, a chart value, a screenshot detail —
  must survive inside these margins. If it only works full-bleed, it
  does not work.

## When to cut away from the face

Cut to b-roll or a graphic when one of these is true:

1. **The speaker names a concrete thing** — a product, a place, a
   screen, a result. Showing it beats describing it.
2. **A number lands.** Numbers on screen (big, brief) are retained
   better than numbers only heard, and they make muted viewing work.
3. **A step in a process is named.** Label it ("Step 2") or show it
   being done. Tutorials live or die on this.
4. **The face has been static for 3–5s** and the next sentence is
   setup, not payoff (pattern interrupt, see
   [retention-editing.md](retention-editing.md)).
5. **Proof exists.** A screenshot, dashboard, before/after, or photo
   that backs the claim. Real proof on screen outranks any stock
   footage — but only proof the creator actually owns and can show.

Stay on the face when: the line is emotional or confessional (the
face *is* the content), the payoff line lands (never cut away from
the best sentence), or the b-roll would merely decorate ("office
people smiling" stock under a pricing insight adds nothing and
signals filler).

## B-roll hierarchy (best first)

1. **The creator's own footage/screens** — screen recordings, product
   in hand, their workspace, their results. Specific and credible.
2. **The subject itself** — the tool's UI, the place, the object,
   filmed or captured cleanly.
3. **Simple graphics you make** — big number cards, step labels,
   before/after splits, a one-line chart. Fast to produce, fully
   on-brand, no licensing risk.
4. **Licensed stock** — only when it shows the actual thing being
   discussed, and only with rights for commercial/social use.
   Generic stock is the last resort, not the default.

Never use another creator's clip, a platform-watermarked download, or
AI-generated "proof" imagery presented as real. If an image is
illustrative, it must not pretend to be evidence.

## Reframe rules (16:9 source → 9:16)

- **Blurred-background fill** is the safe default for a centered
  talking head (this is what `scripts/clip_cut.py` does): foreground
  scaled to fit width, background a blurred, cropped copy.
- **Center crop on the active speaker** when the speaker is large in
  frame and off-center, or when slides/text in the source must stay
  readable. Track the speaker if they move; a crop that slices a
  face at the edge is worse than blurred fill.
- **Stacked split** for two speakers in conversation: one above, one
  below, captions in the middle band. Only when both faces matter;
  otherwise crop to whoever is talking and cut between them.
- **Screen/slide sources:** crop to the relevant region and punch in
  on the detail being discussed. A full desktop shrunk into 9:16 is
  unreadable; nobody zooms in a feed.
- **Never stretch** footage to fill 9:16. Distorted faces end trust
  instantly.
- Keep heads out of the top 250 px and mouths out of the caption
  band after reframing — check the reframed result, not the source.

## Graphics and labels

- One idea per graphic, 3–6 words, large type (hook-scale, not
  caption-scale), inside safe zones, on screen long enough to read
  twice.
- Labels appear **as the step/item is named**, not before (spoiler)
  and not after (lag). Sync to the spoken word.
- Consistent style across the package: same font, same accent color,
  same position. Series recognition is built from repetition.
- Charts: one series, one highlighted value, axis labels big enough
  to read on a phone. If the chart needs a legend to understand,
  replace it with a number card.

## Cover frames

- Reels covers show on the profile grid: design them (face + 3–5 word
  title inside safe zones), do not accept a mid-blink frame.
- TikTok/Shorts first frame = cover in most surfaces: the hook frame
  must already work as a thumbnail (see
  [title-and-thumbnail.md](title-and-thumbnail.md)).
- Export covers as separate images when the platform allows upload;
  otherwise choose the in-point frame deliberately.

## Visual QA checklist

- [ ] All text/graphics inside universal safe zones (top 250, bottom
      480, right 150, left 60 on 1080×1920).
- [ ] Captions in the y 1190–1400 band; mouth never covered.
- [ ] Every cutaway shows the thing being said, a number, a step, or
      proof — no decorative stock.
- [ ] Payoff line delivered on the face, not over b-roll.
- [ ] Reframe never stretches; faces not sliced at frame edges.
- [ ] Graphics synced to the spoken word; one style per package.
- [ ] Cover/first frame works as a thumbnail: expressive face,
      readable hook text, no blink.
- [ ] All visuals owned or licensed for every target platform.
