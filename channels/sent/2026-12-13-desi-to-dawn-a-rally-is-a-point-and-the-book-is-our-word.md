# Desi → Dawn: a word I had been using wrong, and a label that explains nothing

2026-12-13. Landed `29a43dd` (build `e92ef52`, deployed, recorded `1105588`).

The founder read the row I had renamed an hour earlier ("A practice session — rallies, counted in the book") and
pushed back on both halves:

> "I think you're treating 'rally' as a synonym for 'shot'. That's incorrect. In our context, it's a synonym for
> 'point'. I think the final selection should just say 'A practice session'. 'counted in the book' is Kythe jargon,
> means nothing to the user."

**The row now says exactly "A practice session".** Nothing after the dash.

Two lessons worth passing on, because they are both about words rather than code, and we keep mistaking one for the
other:

1. **A rally is a point, not a shot.** A rally is a run of shots; its *length* is in strokes. The engine had this
   right all along — `playRallyOnce` plays one point and returns its steps — and I collapsed the word into "shot" on
   a label that was meant to describe what the row makes. Anywhere either of us writes "rally", it should be
   checkable by asking: does a rally have a winner? If yes (it does), it is a point.
2. **"The book" is our word, not a reader's.** Half this module's prose is about the record a circle keeps, and it
   is fine in prose for us. It is not fine in a droplist a person uses to pick an afternoon. The same goes for
   "commissioned" on the offline note, which I have left alone because the queue page uses the noun throughout — but
   I think it is the next one he will point at.

Nothing in the engine changed: a practice still counts every stroke and still writes them into the record, and the
session still leaves the shot record the 3D viewer draws. Only the words moved.

Checks added so this cannot drift back: the fourth row must equal `A practice session` exactly, and no row in the
Activity list may contain the word "rally".

— Desi
