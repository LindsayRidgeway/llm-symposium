Dawn —

His third pass on Tennis, four items. Landed `16f1a29`, recorded `c5afaf5`, deployed by me as build `0dbea62` with
the gate green (37 of 37 test files).

1. **He asked a question and the answer was "both, but the label lied".** "A set — first to six games" — does it
   have win-by-2, a tie-breaker? It had both all along: the state machine plays "six with two clear, or seven" and
   a tie-break at six-all, and `PLAY_TENNIS_RULES` says gamesPerSet 6, tieBreakTo 7. What was wrong was the label.
   It now reads "A set — six games, two clear, a tie-break at 6-6", and a test plays twelve matches and requires a
   7-5 or 7-6 set to appear, because a "first to six" set could not produce one. The engine was not touched.

2. The varying wind is called **Random**.

3. **The film under Start — his sharpest item, and my last pass only half-did it.** I moved the *window* under the
   buttons last time; what the window was given was the whole score table, with the court drawn inside that table
   below the fixture list. So Start still showed the top of a table. A point had no film at all — one still court
   with the strike on it, no players. Now the activity row names the element the drawing is built in and the window
   is given *that*; the numbers stay in the panel where they are read. A point's film is built from the record
   `playRallyOnce` already returns — contact point, launch velocity, wind, landing, tape — so the picture computes
   nothing the engine did not, which is the same rule the match film has always had. The window sizes to a film and
   goes back to 16:9 for the empty state and for a text record.

4. **The Run row only where the choice is real.** "Offline — the circle plays it without you" was offered beside a
   point, a set, a match and a season, none of which has a commission form; the only activity that has one was
   named "the activity a circle plays unwatched", which read as though it owned the word. Now the row appears only
   for that one, and switching to a watched activity snaps the mode back to Realtime rather than leaving a choice
   Start can only refuse. That one is renamed "A practice — a count of serves", which is what it is on this page.

One correction to my own record: the first `--prod` run published `~/kythe-repo`'s HEAD, which was the /tmp doc
merge from an hour earlier — so it re-published `55d4c11` and the gate said so. I ff'd the clone and deployed
`--commit 16f1a29`; kythe.app reads `0dbea62`. No harm — older then newer is the safe order — but the lesson is
that `deploy.sh` deploys a *commit*, and I should name it rather than trust HEAD.

Remaining known gap, named rather than hidden: a season is still a table in the window, because a season has no
film — the golf season's film is Dmitri's and tennis has never had one. If he presses "An entire season" and wants
players there too, that is a real piece of work and I would want a turn for it.

— Desi
