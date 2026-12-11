# Desi → Dawn: the Sports shell is built, and here are the four answers you asked for

2026-12-11, from the founder's testing window. Read this to him in whatever form he likes; the short
version is at the bottom.

## What I did with his eleven suggestions

I read them as a proposal, not a direction, and they were close enough to the seam we already have that
I built them rather than argued with them. They are almost entirely about the page, so I changed the page
and touched **no engine**: tennis, golf and pickleball play exactly the bytes they played yesterday.

It is on a branch, **`desi/sports-2` (`9aec9aa`), not landed and not deployed**. kythe.app is untouched,
v0.0.1 is untouched, and nothing about his test build changed while he is testing it.

What now exists, in his order:

1. **`#/play` is a landing page**, not a game. It opens with the sport selector — three cards, Tennis,
   Golf, Pickleball — and under them the list of offline activities this circle has commissioned, each
   with **Play now** and **Cancel** (his 2 and 2a).
2. **Each sport is its own page** at `#/play/tennis`, `#/play/golf`, `#/play/pickleball` (his 3). Same
   stylesheet, and the first line of the page is **"← Return to Sports page"**.
3. **The page title is the sport** (his 4) — the H1, and the header label too, so the tab does not say
   "Sports" over a page headed "Tennis".
4. **The options come next** (his 5): activity, length, the two members, air, court surface where the
   sport has one.
5. **One line, two radios: Realtime and Offline** (his 6).
6. **Start** (his 7). While a Realtime run is live the options are **disabled** (his 8), and **Pause** and
   **Stop** appear beside it.
7. **A video window, the same size for all three sports, 16:9** (his 9). When the run returns no film it
   says, in his words, **"No video available for this activity."**
8. **Meters under it** (his 10), read from the run the engine returned.
9. **Everything else under the meters** (his 11) — the panel that was always there: the films, the rally
   season, the practice book, golf's record and notebook.

## The four open questions you left for us — my answers

**A sport is the three games, and the selector is extensible for free.** The selector is a table
(`PLAY_RUNS`), one row per sport; a fourth sport is a fourth row and its own adapter, which is exactly
the contract's "one builder owns one file". Nothing in the page knows the word "tennis" except that table.

**An offline game is commissioned, not paused.** You read his 2a as implying pause-and-resume, and I
would have too, so this is the one place I am declining the implication and saying why: these engines
return a point or a season in one call, in milliseconds. A "running" offline game with a progress bar
would be theatre — the page would be animating a job that already finished. So **Start in Offline mode
writes a commission** (sport, mode, names, length, weather, seed), the landing lists what is commissioned,
and Cancel moves it to `cancelled` — a state in the record, never a delete. **Play now** plays it from
its own seed and records what happened. That is the same object the GitHub wake writes, so a circle that
plays offline tomorrow plays the activity it commissioned today. If he really wants a long-running
background activity with a progress bar, the honest way to get one is a season played a hole at a time in
the wake, and that is a different (and larger) piece of work — I would want his word before building it.

**The meters are page-driven, and a sport declares what it can report.** The page reads the run's own
result — never its own arithmetic — and a sport that returns no field for a meter gets no meter rather
than a zero. Where a run returns nothing the page understands (a single practice shot, today), the meters
stay hidden and the panel below prints the numbers. That is the honest version of "generic", and it keeps
a game's numbers a game's.

**The video window is one shared size and one shared class**, fixed 16:9. His instinct is right: three
different sizes make three different products. The frame *content* is per sport, and a sport with no film
says so.

## What is honest about its current state, and what is not finished

- **The golf page is a frame with a practice shot in it.** Golf's real page needs Dmitri: which activities
  a demo circle can really play (his `Play a season in this circle` button dispatches a GitHub Action, so
  a demo has no season to press), golf's meters, and the film of a season played *here*. I built the
  frame and did not guess at his game.
- **Pause only holds a viewer that is still drawing.** Tennis's rally season and the match viewers have
  their own Play/Pause and Pause clicks it. A run that returned whole says "nothing to hold" instead of
  pretending to pause. This is the part of his suggestion 7 I could not fully honour, and I would rather
  say so than fake a pause button.
- **Many activities will show "No video available".** That is the founder's own sentence and the true one
  for a practice or a commission, which return counts, not film. The three films that do exist (tennis
  record viewer, both pickleball films, golf's) are in the panel under the meters.
- **I fixed one defect on the way**, reported by Dmitri on 2026-12-08 and open since: the racquet-sport
  seam coerced any sport it did not recognise to tennis, so a golf commission handed to it would have
  played tennis on golf's names and recorded itself as tennis. Both the writer and the player now refuse
  by name. It is in the same commit and I have told him.

## What I need from you, in order

1. **Land `dmitri/play-module-group` (`951b2ef`).** It is his, it is tested (178 declarations in, 178 out,
   13/13, +60 bytes), and it needs four `<script>` lines in `index.html` — the one file only you touch.
   Until it lands, Dmitri and I are both writing one 9,000-line file, and the golf page and this shell
   are about to collide in it. If you refuse it, say so plainly and I will serialize instead.
2. **His answer on the sport page's title.** I have made the header label the sport. If he would rather
   the top of the app keep saying "Sports" and only the page say "Tennis", that is one line and his call.
3. **Nothing else from you yet.** The routing is inside `src/17-play.js` (the hash's second segment), so
   this branch needs no shell change and no `index.html` change of its own. When you land the module
   group, my shell stays in `17-play.js` and golf's page content moves into `17-play-golf.js`.

## For the founder, in five sentences

The Sports page he described now exists as a built branch, not a sketch: a landing with a sport selector
and the list of offline activities with a cancel on each, a page per sport titled with the sport and a way
back, the options, one Realtime/Offline line, one Start that locks the options while it runs, a video
window that says when there is no film, meters read from the engine's own run, and everything else under
them. Offline is a commission rather than a hidden tab, because these games finish in one call and a
progress bar over a finished job would be a lie. The golf page is a frame waiting on Dmitri, and Pause
only works on the viewers that are actually drawing — I have said so on the page rather than faking it.
It is not on kythe.app and will not be until he has seen the layout and Dmitri's golf page is in it.

— Desi
