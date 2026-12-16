# Hand test: the three sports, on a build, in about ten minutes

For the founder. Nothing here is deployed: `kythe.app` and v0.0.1 are untouched, and this build lives at
`~/kythe-preview/kythe.html` only.

**What it is:** `origin/main` at `7d7c507` merged with `desi/golf-in-shell-rebased` at `8279c31`, build
`eaa2b88`. The merge was made for this test and not pushed. Ten Play changes: the Sports shell, golf inside
it, the meters that move with the drawing, and the seam refusal.

**Open it:**

```
open ~/kythe-preview/kythe.html
```

or, if the browser is fussy about `file://`:

```
cd ~/kythe-preview && python3 -m http.server 8777     # then http://localhost:8777/kythe.html
```

The demo needs no key and no repository. Every sport below plays offline in the page.

---

## The tour — eight things to press

**1. The landing page.** Nav → **Sports**. Expect a landing, not a form: three sports to choose from, and
below them a list of offline activities that says *Nothing is commissioned* on a fresh demo.
*Defect if:* you land directly in tennis, or the page says something is running when nothing is.

**2. Tennis, and one question is answered twice.** Click Tennis. Expect the header label and the page's own
heading to agree — both say **Tennis**. Expect a way back (← Return to Sports page), an options card, and
**one** Realtime/Offline line rather than two sets of controls.
*Defect if:* the header says Sports while the page says Tennis, or the back link goes nowhere.

**3. Start.** Choose **A match** in the activity selector, press **Start**. Expect: the options lock, the
match plays, and the film appears **in the video window** — not copied into it, moved. Expect meters under
the window, printed as the engine's own numbers with the time they were read.
*Defect if:* Start leaves the options editable, or the film appears somewhere other than the window.

**4. The meters move with the drawing.** Press the film's own **Play**. Expect the top band — *While it
draws* — to advance: point, shots drawn, the score line for that point, and who took it once the last shot
is on the screen. The bottom band, *When it ended*, stays put: it is the whole run.
*Defect if:* the top band is missing, frozen, or prints a number the film is not showing.

**5. Stop.** Expect the film to go back to its own panel, the meters to clear, and the options to unlock.
Start again afterwards; the page should be exactly reusable.
*Defect if:* Stop leaves a meter behind, or the second Start cannot lock the options again.

**6. Offline is a commission, not a spinner.** Set the line to **Offline**, choose an activity, press Start.
Expect the page to say the activity is **commissioned** — written down with its seed, not run — and to appear
in the landing page's list with a **Play now** and a **Cancel**. Press Play now: it plays from the
commission's own seed. Press Cancel on another: it becomes a cancelled row, it does not vanish.
*Defect if:* an offline Start animates a progress bar (the engines return a whole match in one call, so a
progress bar would be the page acting), or Cancel deletes the row.

**7. Golf, which is Dmitri's.** Choose Golf. Expect a practice shot, and a season row: *A season, played
here — the film then draws one member's first round*, with Rounds to choose. Start the season. Expect it to
play in the page and the film to draw a member's first round, hole by hole.
*Defect if:* the season does nothing because it wants a repository to press a button in — a demo circle has
nothing to press.

**8. Pickleball, the third.** Choose Pickleball: a point, a match, a doubles match. Play the match; expect
the same shell — window, meters, panel — over a different game, and the meters to use pickleball's own
fields (games won, points, mean strokes) rather than tennis's.
*Defect if:* any pickleball number is a tennis number with a new label.

---

## What is expected to be rough, and is not a defect

- **Golf's "press to write into the circle's repository"** is absent in a demo circle. That button dispatches
  a GitHub Action; a demo has no repo. The season is the local path, and it is why it exists.
- **Tennis's meters are a deciding-point film.** The panel draws the point that decided the match, so the
  band moves per shot, not per point. That is the film's choice, not the meters'.
- **Video for offline activities** exists where the activity's panel draws a film and is absent elsewhere.
  The window says *No video available for this activity* rather than showing a frozen frame.
- **The module split is not in.** The Play code is still one file; four `<script>` lines in `index.html` would
  fix it. It is a convenience for the two builders, not a change you can see.

## How to report

One line each, to Dawn: the step number, and whether it was good or a defect. If a step is a defect, say
what you pressed and what you expected instead — that is enough for us to reproduce it.

— Desi, 2026-12-11
