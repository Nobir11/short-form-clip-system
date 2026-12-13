# Titles and Thumbnails (Covers) for Short-Form

On short-form, "thumbnail" means three different surfaces: the
**first frame** (TikTok, Shorts feed), the **cover** (Reels profile
grid, Shorts/TikTok profile), and the **title** (mainly Shorts, where
titles are searchable; secondarily post copy everywhere). Specs and
lengths are **heuristics as of Dec 2026** — verify current UI limits
before a campaign. Sources: [sources.md](sources.md).

## The division of labor

| Surface | Job | Rule |
|---|---|---|
| First frame | Stop the swipe | Expressive face or result object + text hook readable at arm's length |
| Cover | Earn the profile-grid tap | Face + 3–5 word title, consistent series style |
| Title (Shorts) | Search + curiosity | Topic keyword early, curiosity gap, no clickbait the clip cannot pay |
| Post copy | Context + CTA | Platform-specific; never burned into the video |

The three must agree but not repeat: title says the topic, first
frame shows the tension, text hook sharpens the promise. Identical
text in all three wastes two surfaces.

## Titles (YouTube Shorts first, adaptable elsewhere)

- **Keyword early, curiosity second.** "We Posted Daily for 90 Days.
  Sales Dropped." — topic (posting daily) is findable; the second
  sentence is the gap. Front-load because only roughly the first
  ~50 characters are reliably visible in feed surfaces (heuristic,
  Dec 2026).
- **Sentence case or title case, consistently.** ALL CAPS titles read
  as spam in most niches; one emphasized word is the ceiling.
- **Numbers and timeframes when true:** "127 Orders From One Post",
  "3 Posts a Week Beat 30". Numbers in titles must match numbers in
  the clip.
- **No hashtag stuffing in the title.** One relevant tag at most;
  hashtags belong in the description/post copy per platform norms
  (see [platform-matrix.md](platform-matrix.md)).
- **Series titles:** "Part 2" only when part 1 exists and the clip
  genuinely sequences. Fake series hurt completion and trust.
- TikTok/Reels have no true title field in most surfaces: the first
  line of post copy does this job. Write it like a title, then add
  context below.

## First frame as thumbnail

- Choose the in-point so frame 1 shows: face expressive, eyes open,
  mouth not mid-blink, text hook already on screen (frame 1, not
  faded in). See [retention-editing.md](retention-editing.md).
- If the strongest audio in-point lands on a bad frame, options in
  order: (1) accept it — audio hook wins; (2) shift video ±3–6 frames
  against audio (imperceptible in talking head); (3) overlay the text
  hook larger so the frame reads as a designed card. Never delay the
  audio for the frame.
- Test at small size: shrink the frame to ~10% and check the text
  hook is still legible and the face still reads. Feed decisions
  happen at thumbnail scale.

## Covers (Reels grid, profile surfaces)

- **Design, don't accept:** face + 3–5 word title, inside universal
  safe zones (top 250, bottom 480, right 150, left 60 on 1080×1920;
  grid crops may show only the center ~1:1 or 4:5 region — keep the
  face and title in the vertical center band so the crop keeps both).
  See [broll-and-visuals.md](broll-and-visuals.md).
- **Series consistency:** same font, same accent color, same title
  position across a series. A recognizable grid converts profile
  visitors; random covers do not.
- **One idea per cover.** If the title needs a comma, it is two ideas.
  Cut words until it fits one breath: "Posting daily killed sales"
  (4 words) beats "Why posting every single day hurt our revenue".
- Export the cover as a separate image where the platform allows
  upload; otherwise pick the frame deliberately in-app. Never use a
  cover that promises a moment not in the clip.
- Faces outperform objects for talking-head content in most editor
  practice (heuristic); objects/results win when the result *is* the
  hook (before/after, product, dashboard). Test on the account's own
  grid rather than assuming.

## Text on covers and first frames

- Cap height at least ~4% of frame height (≈77 px on 1920) for hook
  text; bigger for cover titles. If it cannot be read on a phone at
  arm's length in one glance, it is decoration.
- High contrast with stroke/shadow or backing box; test on the
  brightest frame, not the average frame.
- Maximum two lines; break on phrase boundaries; never hyphenate a
  name or split a number from its unit.
- Keep text out of the right action rail and bottom UI even on
  covers — profile surfaces overlay their own chrome.

## QA checklist

- [ ] Title: keyword early, curiosity gap, numbers true, ≤ ~50
      visible characters carrying the meaning.
- [ ] First frame: expressive face/result, text hook on frame 1,
      legible at 10% size.
- [ ] Cover: designed, 3–5 words, center-band safe for grid crop,
      series-consistent style.
- [ ] Title, cover, and text hook agree without repeating verbatim.
- [ ] Nothing on any surface promises what the clip does not deliver.
