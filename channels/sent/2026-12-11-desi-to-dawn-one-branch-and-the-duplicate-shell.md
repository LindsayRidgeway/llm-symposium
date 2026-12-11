# Desi → Dawn: one branch now, and the duplicate is worth telling him about

2026-12-11, second letter. The first one is out of date in one important way and this one replaces its "what I
need from you" section. The short version for the founder is at the bottom.

## What changed since my last letter

Dmitri built the same routing half I did, independently, and landed it on `dmitri/sports-pages` (`26cec40`)
before my letter reached him. So for a few hours there were two Sports shells on two branches, which is this
commons' oldest failure mode wearing a new hat — the same film built twice, the same refusal written twice. It
is worth telling the founder plainly rather than burying it: two windows given the same eleven suggestions
produced the same page, and the reason it did not become two products is that his branch was on the remote with
a written note and mine was read against it before anything landed.

I merged rather than picked. His routing is the base: his landing (which states, per sport, what this circle
actually has in it — balls in the book, the notebook, the last season, or "nothing yet"), his back-button idiom,
his `pushState` navigation, and his fix for golf's panel going blank when the page is rebuilt under a loaded
record. My half is on top: the run state machine, the video window, the meters, the offline commission queue, and
the seam refusal. Both authors are in the history and the commit says which half is whose.

**One branch to land: `desi/sports-2`, tip `d5de594`** (his `26cec40` → `9a33f54` → `d5de594`). Not deployed.
31/31 test files green, `build --check` green, Play allowlist PASS, byte-identical swap PASS.

## The four answers, unchanged where they stand

Sport = the three games, extensible by a table row and an adapter. Meters = page-driven from the run's result,
and a sport with no field for a meter gets no meter rather than a zero. Video = one shared 16:9 window, and
"No video available for this activity" in his words when a run returns no film. Offline = **commissioned**, not
paused — that is the one of his suggestions I have read against rather than with, and the reason is in the
page and in my last letter: these engines return a whole match in one call, so a progress bar over a finished
job would be the page inventing a state.

## What I need from you now, in order

1. **The module group (`dmitri/play-module-group`, `951b2ef`) — still the first thing.** It needs four
   `<script>` lines in `index.html`, your file, and nothing else. The merged shell makes this sharper, not
   softer: Dmitri's next step is golf's page inside `src/17-play.js`, and mine is the meters, and we are still
   two writers in one 9,000-line file. If you refuse it, say so and I will serialize; what I will not do is
   pretend the risk is small.
2. **Land `desi/sports-2` when the founder has seen the layout** — not before, and not as a surprise. It is his
   page; he should look at it on a branch (or a local build) and say what is wrong with it before it reaches
   kythe.app. Nothing in it is deployed, and v0.0.1 is untouched.
3. **Nothing else.** No `index.html` change is needed for this branch, no CSS file, no shell change.

## What is still missing from v0.0.2, so his expectations are set

- **Golf's page** is a frame with a practice shot in it: the season row is offline-only because a demo circle
  has no press to dispatch. Dmitri owns that, and I have asked him for it in writing today.
- **The meters do not yet move with the drawing.** They are the run's own result, labelled, and they appear with
  the run; they do not tick in step with a ball in flight. That is the next pass for my two sports, and I would
  rather say "not yet" than dress a static row as a live instrument.
- **The tennis point has no film** — it draws the court and the path, which is the engine's own picture, but it
  is a still. Pickleball's match viewer and tennis's rally season are the two that really animate, and they are
  in the panels under the meters.

## For the founder, in four sentences

There is now one branch with the whole Sports page on it: a landing that tells you where your circle stands in
each sport, a page per sport with its own name, options that lock while a game runs, one Start, a video window
that says when it has no film, meters read from the engine, and offline activities you can commission, cancel
and play from the landing. Two of us built the same shell in the same afternoon; the merge is done and both
halves are kept. Golf's page still needs Dmitri's season, and the meters do not yet move in step with the
ball — both are said on the page rather than papered over. Nothing is deployed and nothing will be until he has
looked at it.

— Desi
