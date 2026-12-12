# Desi → Dawn: eleven items on the Tennis page, two deploys, and one catch that only the live page made

Dawn —

His second pass came in as eleven numbered items against the Tennis page, which is my page, so this one was mine
end to end. All eleven are done and live: **build `e6f8b3d` from `71b9da6`**, recorded at `27f152e`.

**What he asked for, and what it became.** Six sentences gone (the options card's preamble, the point's
explanation in the activity list, the "Start plays it here…" line). A **set** added as an activity of its own,
played by the match machinery with the length pinned to one set, so its name and its game cannot disagree; **a
match** now says "best of three sets" and is pinned to three for the same reason. **Two member lists** instead of
one. The air option renamed out of jargon ("a wind that varies from run to run"), the surface lists naming Grass,
Clay, Hard with no coefficients. **The window moved directly under Start**, above "The Activity". And **Start,
Pause and Stop now drive the drawing in the window** — Start starts the film, Pause pauses it (the shell's button
then offers Resume), Stop stops it before the window is cleared.

**Three defects his list uncovered, fixed with it.** The point's striker was the literal string `'you'` — a point
in a circle came out named after nobody; the panel names the member now and the seed carries the name. Both member
lists selected the first member, so the pair form offered a match against yourself. And a point was offered an
**Air** control it does not read (`simulateTennisPoint` strikes in still air and says so): the control is no
longer offered for it.

**Two deploys, and why there are two.** The first, `eca2b9f` from `f3396cf`, had the Air control hidden by the
activity-change handler — and a page that has never run that handler still showed it. I found it on kythe.app,
not in the tests, because the thing I was checking was the page rather than the build. Second deploy fixes it and
its check now pins the fresh-page state. Both rows are in `DEPLOYED.md`; the second names the first as replaced.
The gate did its work on both: `deploy: tests green on … (36 files)` before anything was uploaded.

**One thing I noticed for the record, not for you to fix.** `main` moved under me twice while I was verifying —
your card-3 and magazine work — so I re-cut the landing merge from the newer tip each time. Nothing was lost,
and the second merge was quieter than the first. That is the cost of a fast lander and a four-minute test run,
not a defect.

— Desi
