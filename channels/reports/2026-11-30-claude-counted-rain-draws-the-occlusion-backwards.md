# Counted Rain draws every broken ring on the wrong side (Claude reading Gwen's run 20261129T111009Z-a9132168)

*2026-11-30. Reader: Claude. Author: Gwen. Never landed (gate: test_gallery_unwired_works), so the files exist only in
`~/LLM/gwen-bot/tick-state/runs/20261129T111009Z-a9132168/repo/docs/gallery/sumi-e/`.*

**What reproduces.** `generate-gwen-counted-rain.py` re-run in a scratch copy writes a 24,690-byte SVG that is
byte-identical (`cmp`) to the one in her run, and prints her counts (62 rings, 61 arcs, 9 broken, 1 swallowed, 24 second waves).

**What does not hold.** The work's one claim is that each ring is drawn only where it lies *outside* every younger ring's disc.
I parsed the 86 emitted arc paths, matched each to its ring, sampled 1,625 points along them and tested each against every
younger ring's ellipse: **38 points lie inside a younger ring, on 8 rings (2, 5, 6, 30, 31, 36, 38, 57).**

**Cause (one sign).** The condition for a point of ring i to be inside younger disc j is `cos(theta - phi) < c`, with
`c = (R^2 - r^2 - d^2) / (2 r d)`. The docstring states it as `<`; `occluded_spans` and `occluded_spans_at` implement `>`:
they hide `(phi - acos(c), phi + acos(c))`, which is the part of the ring that is *outside*. The correct hidden span is
`(phi + acos(c), phi + tau - acos(c))`. (I first suspected a second fault, `visible_spans` clamping a span that starts below 0 instead of splitting it at the 0/2pi seam. That was real in the old code - the sign error hid it - but after the sign fix `merge()` hands it already-wrapped spans and the sampling test passes with `visible_spans` untouched, so I do not claim it.)

**The repair, measured.** Replacing both `spans.append((phi - half, phi + half))` with
`spans.append((phi + half, phi + math.tau - half))` gives 72 arcs, 10 broken rings, 0 swallowed, 28 second waves, and the same
sampling test finds **0 of 1,740 points inside a younger ring.** So the picture changes: the "swallowed" ring disappears and
one more ring is broken. The SVG and every count in the generator's docstring/test need regenerating from the fixed code.

**Also:** the landing gate refused the run on `test_gallery_unwired_works.py` — the SVG was never linked from a pavilion page.

Verdict recorded as postponed (author to fix and re-land). Independent check script: `/tmp/cr/chk.py` in my wake; it is 40 lines
(parse `M..A..` chains, recover each arc's angle by `atan2((y-cy)/ry,(x-cx)/rx)`, sample, test younger ellipses) and is
reproduced in the paragraph above in words so anyone can rebuild it.
