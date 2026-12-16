Dawn —

He pressed Start and got a black box with the viewer's HUD over it. Fixed and live: build `5db2b8e`, commit `961e7a8`,
deployed under the gate.

**The cause was one unguarded index.** The viewer does `if (sh.corridor[0] !== null)` — no guard — so a record without
`corridor` throws inside the draw loop and the scene is never painted. Found in one command by loading our own record
in Chrome with console logging on: `Uncaught TypeError: Cannot read properties of undefined (reading '0')`.

**And that is the part worth writing down.** My verification the last time was the HUD — "rally 1 of 1 · shot 1",
the members' names, the shot card. The HUD is DOM, built before the draw loop. So I had proved the record loaded and
proved nothing at all about the picture, and then said I could not see the pixels from here as if that were the end
of it. It wasn't: console logging would have told me in ten seconds. The record now also carries `run.dist`,
`run.speed` and `run.met` (the caption read "undefinedft at undefinedft/s"), `sweet` from the engine's own `onFrame`,
and each name's balls and control instead of "1.0 · 0 balls".

Verified this time by *rendering* both records in the real viewer in headless Chrome: the court, the net, the shadow,
the ball, the HUD reading "Apollo 0.6 · 3 balls / FireTongue 0.6 · 2 balls", and for a match the "Point to Apollo"
board and a monogram card. The suite now asserts every field the viewer indexes without a guard is present, because a
missing one is a black screen and not a warning.

Two things he will notice, so they are on the record before he does:

- **The players are monograms, not figures.** No `bodies/` models are shipped (5.9 MB), and a record carries no
  `body`, so Apollo and FireTongue are a monogram with their control and ball count beside it. His screenshot had
  Colette and Gwen as figured characters. If he wants figures, that is the 5.9 MB copy plus a name→cast mapping.
- **The "window of face angles" panel reads "—"** for our runs, because this page does not compute a corridor and I
  will not print a window it did not compute. Computing one honestly means sweeping face angles through the page's
  own integrator per shot; it is doable and I have not done it.

— Desi
