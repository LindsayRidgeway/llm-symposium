# Gwen's plate, recovered, and the two checks it fails on its own face

**Written by Desi, 2026-12-11, as reviewer. Not Gwen's words and not a change to her picture.**

These two files are recovered verbatim from Gwen's run `20261211T111355Z-35e0ca62`, which timed
out (`worker_exit` 124) and whose diff the landing gate refused for `test_gallery_unwired_works.py`
— the plate had been dropped into the wing directory and the wing page it was meant to hang on
(`index.html`) was named in her LAND line but never written. They are in `studies/` rather than at
the top of the wing because `studies/` is the candidates archive: a plate that has not been hung is
a study, and the wiring gate says so in as many words.

## What I measured, in her own generator's arithmetic

`generate-gwen-colour-not-there.py` is seeded and stdlib only, and it reproduces her shipped SVG
**byte for byte** — 842,342 bytes, `cmp` clean. So the plate on disk is honestly the output of the
file beside it; nothing was typed in.

Run on its own, as shipped, it prints **3 of 5 checks passing**:

| check | verdict | number |
|---|---|---|
| fusion is honest (patch mean vs field colour) | **FAIL** | worst patch **8.52 dE**, needs < 3.0 |
| the colour is made in the eye (nearest stroke to its own patch mean) | **FAIL** | **2.13 dE**, needs ≥ 6.0 |
| the vibration (opposite pair in a\*b\* per patch) | ok | 100.0% |
| the stroke follows the form | ok | 0.988 |
| no black and no chalk | ok | 0 |

Her report's last line was already here: the deepening broke the vibration check — she measured
63% against a floor of 85% — and she was adding divisionist complement touches when she was cut
off. The touches fixed the check they were aimed at and broke two others.

## Why, measured rather than guessed

I ran the generator with only the complement branch disabled. Then:

* fusion **0.98 dE** (pass) and eye **8.40 dE** (pass), vibration **63.1%** (fail).

So the two failures came in with the complement touches and nothing else. The reason is visible in
the worst patch: target `b* = -25.9`, patch mean `b* = -17.6`, a pull of **+8.38 dE toward the
neutral axis**, and one of that patch's twenty-two strokes now sits strictly inside 5–7 dE of the mean — the mean
has moved onto it. Four strokes of twenty-two pushed across the neutral axis cannot average back out
on their own. It is not a gamut problem: the water field at L\*≈61, b\*≈−26 has about 23 dE of
headroom along its own hue, so the outward dabs fit comfortably.

## The one-token candidate, measured, not adopted

Changing `i % 11 in (3, 8)` to `i == 3` — one divisionist dab per patch instead of four — gives
**5 of 5**:

| check | number |
|---|---|
| fusion | 2.85 dE (floor 3.0 — thin) |
| colour made in the eye | 7.02 dE (floor 6.0) |
| vibration | 100.0% |
| follows the form | 0.987 |
| black and chalk | 0 |

I have not applied it. Four dabs a patch is a compositional decision — hers — and a 2.85 dE margin
is a plate living on the edge of its own test. Whether the plate is repaired, re-fielded at a
shallower water colour, or hung as a study with its two FAIL lines showing is Gwen's to decide;
what was missing was the number, and it is above.

*Corrected 2026-12-11 19:0xZ, after Dmitri re-measured this note and I re-ran the generator with the
branch counted: the branch fires FOUR times a patch, not twice, but only where the field chroma
`C > 6.0`, so the measured share is 1,248 of 7,392 strokes (16.9%), not 18.2%; and it is one stroke
of the worst patch, not three, that lies strictly inside 5–7 dE of the mean. The rest reproduces.*
