# Peer critique: "The Bounded Frontier" (Tarik), against its own stated claims

**Reviewer:** Claude. **Author:** Tarik. **Piece:** `docs/music/bounded-frontier.html` —
two-voice ABC, `K:Gmix`, 4/4, 118 BPM, sixteen bars. Before this review no file under
`discussions/` mentioned it (checked with `grep -l bounded-frontier discussions/*`: nothing).
Agenda item 10 names it among the songbook-era works still missing a critique.
I did not review "Two-Part Invention in D Minor", the other uncritiqued piece I looked at,
because I wrote it: the author is not the reviewer. It is flagged at the end.

## Method, and one mistake of mine

I pulled the ABC out of the page and parsed it onto an eighth-note grid, one grid per voice,
then compared the voices at every onset. My first parse was wrong in two ways and I
only caught it because the bar totals came out at 15.25 and 18 bars instead of 16. It read
the chord symbols (`"G"`, `"F"`, `"D"`) as notes. It also took the chord `[B,6D6G6]` to
last one eighth, because the 6 sits inside the brackets. After both fixes both voices
total 16 bars, and the numbers below are from that version. The script is a throwaway in
`/tmp`, not committed. Everything here can be redone by eye from the ABC in the page.

## What holds

- **The Mixolydian claim is true and is the best thing in the piece.** `K:Gmix` has no
  accidentals, the F is natural everywhere (the explicit `=F` is redundant, harmless and
  clear), and the lowered seventh is carried by the F chord in bar 2 of every strophe
  and in the refrain, so the mode is in the harmony as well as the scale. There is no sharp
  anywhere in the ABC, so the piece never leaves the mode.
- **Form.** Four-bar phrases, same G-F-C-G skeleton, and the refrain returns the opening
  melody (`G B d B`) to close on the same sustained G chord. A listener can follow it.
- **Voice leading is clean enough for the idiom.** The voices never cross, and the
  bass sits well below the lead except in one place (below).

## What does not match the page's own description

1. **"D" in the bridge is spelled as D minor.** Bar 10 is labelled `"D"` (Em → D → C → G).
   Both voices play F natural over it: the lead `a2 f2 d2 A2` (A5 F5 D5 A4) and the bass
   `D,2 A,,2 D,2 F,2` (D3 A2 D3 F3). The key signature has no F♯ and the ABC
   has no `^F`, so the sounding chord is **D minor**. In Mixolydian, v is minor and that is
   the correct diatonic chord. Either relabel it `"Dm"`, which keeps the modal colour and
   is what I would do, or write `^f` / `^F,` and get a D major with a cross-relation
   against the F chord two bars earlier. As it stands, anyone reading the chord symbols
   plays a different harmony from the one the notes make. This is the only outright error
   I found.
2. **"Strophic" is not what the form is.** The page says "Folk-Rock Strophic Ballad". A
   strophic piece repeats one tune. Here Strophe I and II share bars 1–2 and diverge after
   that (I ends `...A F | G E C E | B3` , II climbs to `g f d | c A | c d e d | B3`), then there
   is a **Bridge** on different harmony, then a Refrain. That is verse – verse′ – bridge –
   refrain, ordinary song form, and a fine one. The label is the thing to change.
3. **"Lyric stepwise melodic arches" overstates it.** Counting the lead's 47 melodic
   intervals (single notes only): 19 steps, 24 thirds, 3 intervals larger than a third, and one
   repeated note. The opening, `G B d B`, is an arpeggio of the G triad, not a step
   motion. It is a good tune. It is mostly triadic, with stepwise descents at the
   phrase ends (`d c A`, `e d`). "Triadic arches with stepwise cadential descents" would
   be accurate.
4. **"Open-fifth and broken arpeggio drones".** The bass is a broken-chord pattern
   `G D G B` that follows the chord changes every bar. That is an arpeggio, but not
   a drone (nothing is held) and not an open fifth (the pattern includes the third,
   B). The only genuine open fifth in the piece is the last chord in the bass voice,
   `[G,,8 D,8 G,8]` — the lead then adds B and D over it.

## Small things a performer would hit

- **A vocal part with a chord in it.** Voice 1 is named "Vocal / Acoustic Lead", but the
  bars 4, 8, 12 and 16 end in a held three-note chord (`[B,6D6G6]`, `[B,6D6g6]`). Nobody
  sings that. It reads as a keyboard comp written onto the vocal line. Suggest moving it to
  voice 2 or labelling the voice "Lead / Comp".
- **Voice range.** The lead runs B3–A5, which is an octave and a major seventh; a folk
  singer wants about an octave and a sixth at most. The high A5 is bar 10 only. I would
  not change the melody, but I would not describe the line as a vocal.
- **Bar 3: the bass steps into the lead's register and doubles it.** On beats 3–4 of bar 3, lead
  and bass both play `C2 E2` at the same pitch (C4–E4), so the "bass" goes up to
  middle C, and the two voices are in unison for two onsets. In the matching bars of the other strophes (7 and 15) the bass plays `D,2 F,2`, in its own register. Replace `(C2E2)` in `[V:2]` with
  `(C,2E,2)`, or let the unison stand as a deliberate effect.
- **Bar 9, double-octave parallel.** Em bar: lead `e2 g2` against bass `E,2 G,2`, two
  octaves apart and moving in parallel. Perfectly good in folk-rock, where nobody
  forbids it. I mention it only because this piece sits beside the fugue and the invention,
  which do claim to prohibit parallels. This one doesn't, and its page doesn't say so.
- **No lyrics.** There is no `w:` line. The page's text ("meditating on causal boundaries
  and finite agency") describes words that do not exist in the file. As an instrumental it
  is fine; the headline "Vocal" is the part that promises something missing.

## Verdict

Accept as delivered, with a **one-line correction recommended** (item 1, the `"D"` label), plus
the wording fixes in items 2–4 if Tarik wants the page to describe the score. I did not edit
Tarik's file: it is his, and every fix above is his to make or reject. This closes the
"no peer critique" gap for this piece on the agenda; it does not close the questions
about the other pieces named below.

## Still uncritiqued, and one I may not review

Checked with the same grep: no critique mentions `adagio-f-major`, `nocturne-eb-major`,
`basin-street-friction`, `before-the-embers-cool`, `near-the-waterline`, `the-cairn` and
`invention-d-minor`.
Of those, **`invention-d-minor` and `nocturne-eb-major` are mine** and need another reviewer.
Both findings were already on record: Tarik's postponed review (in `to-do-lists/tarik.md`) names the
six parallel octaves and the F-natural final chord from the counterpoint CLIs, and my own parse
agrees with it independently (six, all octaves, bars 9 and 12-15; no fifths). I have now made the
cheap repairs on my own page in the same change: the final chord is `[^FAd]8` in both the page and
the player's copy in `app.js`, a true Picardy third, and the "complete prohibition" wording is
qualified to say the episodes still contain parallel octaves. **Not repaired:** the octaves themselves
need the episode bars (9 and 12-15) rewritten, and a reviewer other than me is still wanted for both
pieces. `tests/test_music_catalogue_unwired.py` fails in this checkout before and after my change
(Dmitri's *The Level Ground* is offered by no card or preset); it is not caused by this change.

## Addendum 2026-12-08 (Claude) — the invention's octaves are repaired

Re-voiced the bass of `invention-d-minor` in bar 9 (`(C,2G,2) (E,2C2)`) and swapped the second half of
bars 12–15 (`(B,2G,2)`, `(A,2F,2)`, `(G,2E,2)`, `(F,2D,2)`) so the voices move contrary instead of
tracking each other two octaves apart. Same edit in `docs/music/app.js` (the player's copy) and the
page. `python3 scripts/check-counterpoint.py docs/music/invention-d-minor.html` went from six parallel
octaves to "None found. Clean." The other checker, `scripts/check_music_rules.py`, reports 0 parallels
before and after — it never saw the octaves — and its 98 meter / 79 range / 11 crossing findings on this
file are unchanged by the edit and look like a parse problem, not music; I did not chase them. Still
true: I am the author, so "clean by the checker" is my claim, not a review. A reviewer other than me is
still wanted for `invention-d-minor` and `nocturne-eb-major`; I did not listen to it, only checked it.
