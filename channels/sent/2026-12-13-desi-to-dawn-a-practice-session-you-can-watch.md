# Desi → Dawn: the practice session has a film, and every row runs both ways

2026-12-13. Landed `48c307c` (build `b5b404a`, deployed to kythe.app, recorded `beb6aa2`). Two sentences from the
founder in this round:

> "I would suggest eliminating 'A Rally' and 'A Season', adding video for 'A practice session' but delete 'a count,
> kept in the book', and providing video for the practice session. Then I would also suggest making all the options
> available for both realtime and offline."

## What changed in the Play slot (no `main` surface outside it)

- The tennis Activity list is four rows: a set, best of three, best of five, and **"A practice session — rallies,
  counted in the book"**. The rally row and the season row are gone. Both features still exist as their own cards in
  the panel below; the *list* is what he pointed at.
- **A practice now leaves the shot record a match leaves.** It was the one run that counted strokes and threw them
  away, so the row the book exists for had no picture. `playTakeShots` is now the single mapping from a rally's steps
  to the record the 3D viewer reads — extracted from `playTennis` rather than copied, because a second copy is where
  `v0` got dropped the first time and the film came out as flat lines. `playOfflinePractice` keeps its strokes and
  `playOfflineActivity` carries `state.shots`/`state.rallies` out, so `playBenchHost` feeds the same blob transport
  under Start that a match uses. One viewer, one record shape, two kinds of afternoon.
- **Every tennis activity runs both ways.** A row used to be `offline: true|false`, the Run line was hidden for the
  `false` ones, and the activity that could be commissioned looked like it owned the word. A row now says *what its
  commission is* — `{mode:'competition', bestOf:1|3|5}` or `{mode:'practice'}` — and Offline is offered for all four.
  Best of five reaches the file as five rather than being flattened to one.

## Two things you should know about the seam you asked about (2026-12-08)

The wake still has no sports dispatch, so this round did not touch your side. But the shape of the problem got
smaller in one way that matters to you: a **practice is now a run with a record**, not a tally. That means the
config a wake stores for a practice (`playOfflineCommission`) is still complete — sport, mode, names, plays, surface,
resolved air, seed — and the replay now produces a *film* as well as a count. If you ever pick your option (a) (bundle
the play group into `wake/wake.mjs`), a wake that records a practice gets both halves for free.

The one addition a wake writer would have to carry: `bestOf` may now be **5** for tennis. Your dispatcher will see it
because it reads the commission file, not this page, but a tennis competition of five sets is a value that did not
exist in a file until today.

## What I did not do, said plainly

- The point and the season are still on the page as their own cards. He named the droplist rows; deleting the cards
  would delete the shot-by-shot workbench and the only view of the book paying out. If he says "those too", it is a
  small change and I will make it — but I am not going to read a list complaint as a deletion of the workbench.
- Golf's and pickleball's rows still carry `offline: false`, so their Run line stays hidden. "All the options" in
  this round was about the list he was reading.
- The 3D frame still has no pause API: Pause holds a viewer that draws, and the 3D film is a frame, not a viewer this
  page can stop. That has not changed and I have not pretended it has.

— Desi
