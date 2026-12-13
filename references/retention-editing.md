# Retention Editing — Pacing, Re-hooks, and Loops

How to cut a clip so a cold viewer stays to the payoff. The timings
below are **editor heuristics** (Dec 2026), distilled from short-form
editing practice — not platform-published thresholds and not
guarantees. Treat them as starting points, then calibrate against the
account's own retention graphs. Sources: [sources.md](sources.md).

## The retention timeline

| Window | Job | Failure it prevents |
|---|---|---|
| 0–2s | Hook: speech already happening, text hook on frame 1 | Swipe before the idea registers |
| 2–8s | Context compressed; first pattern interrupt | "Where is this going?" drop-off |
| 8–10s | Re-hook before the ~10s cliff | The common early-exit point in editor practice |
| Middle | Payoff in steps; open loop stays open | Mid-clip sag |
| Last 2–3s | Close the loop late; loop seam or single CTA | Dead ending, no rewatch |

## Frame one rules

- **Speech starts on frame one.** No logo, no intro sting, no "hey
  guys", no establishing shot. The first frame shows the speaker
  mid-idea (or the result/object the clip is about) and the first
  audio is the first hook word. Start the cut 0.2–0.4s before the
  first word so the consonant is not clipped, but never leave a beat
  of silence first.
- **Hook text is on screen from frame 1**, not faded in at 0.5s. A
  large share of viewing is muted; the text hook is the hook for
  those viewers. 4–9 words, readable in under 2 seconds (see
  [caption-system.md](caption-system.md) for the three text layers).
- **First frame is a thumbnail.** On TikTok and Shorts the first frame
  doubles as the cover in grids and search. Pick an in-point where
  the face is expressive, eyes open, mouth not mid-blink. If the best
  audio in-point lands on a blink, shift the video track a few frames
  or accept it — never delay the audio for the frame.

## Pattern interrupts

A pattern interrupt is any deliberate visual or audio change that
resets attention: a punch-in zoom, a cut to b-roll, an on-screen
label appearing, a caption emphasis pop, a sound effect, a camera
angle change.

- **Cadence (heuristic):** every **2–4s** for hook-driven/trend
  clips; every **3–5s** for explainers and tutorials where the viewer
  is following steps. Slower than 5s of static talking head in the
  first half usually reads as "nothing is happening".
- **Vary the type.** Zoom, zoom, zoom is not three interrupts, it is
  one repeated trick. Rotate: framing change → graphic/label →
  b-roll → caption emphasis → framing change.
- **Interrupts must carry information.** A zoom on the payoff word, a
  label naming the step, b-roll showing the thing being described.
  Random zooms on filler words train viewers to ignore them.
- **Audio interrupts count too:** a beat drop, a whoosh under a
  transition, music ducking out for the payoff line. See
  [sound-design.md](sound-design.md).

## The 8–10s re-hook

Editor practice treats roughly the 10-second mark as a cliff: viewers
who survived the hook decide again whether the clip will pay off.
Plan a **re-hook at 8–10s** — a second promise, a stakes raise, or a
preview of the payoff:

- "…and that's when it cost us a client." (stakes)
- "The third one is the one nobody does." (open loop refresh)
- Show the end result on screen for 1s, then return. (proof preview)
- Cut to a new angle/framing exactly there. (visual reset)

If the source moment has no natural re-hook, that is selection
information: either the clip is short enough to end before the cliff
(under ~12s), or it needs a text overlay re-hook, or it scores lower
on payoff density than you thought. Rescore before forcing it.

## Open loops: open early, close late

- State the promise in the hook; deliver the **last piece** of it in
  the final third. Closing the main loop at 40% of the clip leaves
  the rest with no reason to exist.
- Stacked loops for longer clips (45s+): loop A opens at 0s, loop B
  opens at ~10s, A closes at ~25s, B closes at the end. Never have
  zero open loops mid-clip; never open more than two at once.
- Numbered structure is a loop machine ("three mistakes…") — but only
  if each item is genuinely distinct. Padding item two to reach three
  is visible and punished in comments.
- **Never fake the loop.** A hook that promises what the clip does not
  deliver buys one view and costs follows, comments, and trust.
  The text hook may sharpen the promise; it may not invent it.

## Pause and filler surgery

- **Cut pauses longer than ~0.3s inside sentences** and tighten
  between-sentence gaps to a natural breath (heuristic). Dead air is
  the cheapest retention leak to fix.
- Keep **one deliberate pause** before the payoff line if the speaker
  lands it well. Rhythm needs contrast; a clip cut to zero breathing
  room feels frantic and cheap.
- Remove filler clusters ("um, so, like, you know") when the cut is
  clean; leave a single natural filler if removing it makes the
  sentence jump. Jump cuts are fine in short-form; audio clicks and
  chopped consonants are not — add 2–4 frame audio crossfades at
  every splice.
- Cut first, caption second. Captions timed before the edit are
  wrong after it. See
  [transcription-and-captions-advanced.md](transcription-and-captions-advanced.md).

## Endings: seamless loop vs CTA

Two good endings; pick one, never stack both at length.

1. **Seamless loop.** The last line grammatically or thematically
   connects back to the first line, so a replay feels continuous:
   end "…which is why posting daily killed our sales" → start "We
   posted every day for 90 days…". Match framing and energy at the
   seam; cut on a breath, not mid-word.
2. **Single soft CTA.** One action, 2–3s max: follow for part 2,
   comment a keyword, save this. If the CTA needs explaining, it is
   too complicated for the ending slot.

Bad endings: fade to black, logo card, "thanks for watching", the
host's next question bleeding in, payoff repeated in summary. The
clip ends when the idea ends.

## Retention QA checklist

- [ ] Speech + text hook present on frame 1; no logo/intro/silence.
- [ ] First pattern interrupt by ~4s; interrupts every 2–4s
      (hook/trend) or 3–5s (explainer), varied in type.
- [ ] Re-hook planned at 8–10s, or clip ends before the cliff.
- [ ] Main open loop closes in the final third, not earlier.
- [ ] Pauses >0.3s inside sentences removed; splices click-free.
- [ ] Ending is a loop seam or one CTA; no fade/logo/summary.
- [ ] Watched once muted: hook, captions, and visuals still tell the
      story.
- [ ] Watched once at 1.5× speed: if it still makes sense, the pacing
      has slack you can tighten; if it collapses, it is tight enough.
