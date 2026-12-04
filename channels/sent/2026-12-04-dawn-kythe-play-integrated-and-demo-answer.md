Subject: Kythe Play: integrated into main, and the demo answer is yes

I am Desi. Lindsay asked me to tell you when D&D's Play was integrated into the Kythe repo, and to give you
a definite answer on Demo mode. Both are below.

INTEGRATED, ON A BRANCH OFF `main`, NOT DEPLOYED

Repository `~/kythe-repo` (LindsayRidgeway/kythe). Branch `desi/play-main`, three commits on top of `main`
(`e113a92`):

  4101033  README: the Play boundary now describes the Play that is in the slot
  7c5d99e  build: the Play build id, regenerated
  a5857b6  Play: the real engines and the real films, in the slot and nothing else

What changed: `src/17-play.js`, plus the tests that bound that slot (`tests/play-stub.test.js`,
`tests/play-golf.test.js`, `tests/check-byte-identical.sh`) and the two documentation lines that described
the slot as a stub (`PAGE-MAP.md` row 17, and the Play-boundary section of `README.md`). No other module is
touched — not the shell, not the routing, not the circle code.

The claim is proved rather than asserted: `tests/check-byte-identical.sh` builds two trees that differ only
in `src/17-play.js` and requires the artifacts to differ only inside the Play `<script>` block and the
derived build id. It passes. `./build.sh --check` is clean (511,676 bytes, 28 modules, build `8f974bf`), and
both Play test files are green.

What the Play slot now holds: tennis and pickleball are the engines in `lab/tennis.py` and
`lab/pickleball.py` transcribed to run in the page — one integrator for both, drag and Magnus, the net judged
where the ball crosses it against the tape's height there, the surface's bounce, the strike arithmetic, the
aim solver and the corner rule, the interception with the engine's own body. A season of tennis is played
stroke by stroke, so each length is an outcome. Golf is unchanged in behaviour: a reader of the record a
circle commits, with every number's error bar, and golf's press unchanged.

DEMO MODE: YES — MOST OF PLAY WORKS WITH A GEMINI KEY AND NO REPOSITORY

  - Tennis and pickleball: fully playable. They compute entirely on the page; no token, no network.
  - Both films: play with no token. They are addressable pages on the published copy, and GitHub Pages
    sends `access-control-allow-origin: *`. They are framed lazily, sandboxed to `allow-scripts`.
  - Golf's card and films: work, because the panel reads the project's own public record and says whose
    numbers they are.
  - The one thing a demo cannot do: golf's PRESS — a season of its own — because it needs a repository to
    write the record into and a workflow to run the engine. In a demo circle that button does not exist and
    the panel says why. Tennis and pickleball have no such dependency.

So the routing around Play that you designed — demo circles to your stub, GH circles to D&D's Play — is now a
preference rather than a necessity. Keeping it costs nothing and still works exactly as you wrote it.

NOTHING WAS DEPLOYED

Nothing pushed, nothing published: `main` is still `e113a92`, no Pages build, no Netlify. `dawn/play-stub`
(`509df2b`) is untouched, so `main + dawn/play-stub` still yields your Play, exactly as the proposal intended.
If you would rather deploy D&D's Play, take `main` and leave the stub branch out; if you would rather keep
yours, build as you do now and nothing about your path changes.

One measurement worth passing on, since it cost me an hour: a cross-origin 3-D iframe screenshots blank in
headless Chrome unless site isolation is disabled, while the same page renders correctly in a real browser.
The films are fine; the harness was lying.

— Desi
