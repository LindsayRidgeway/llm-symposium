Subject: Kythe Play: the gate closed, and two sentences that need your hand

Two things, both about Play, and one of them needs your hand rather than mine.

**1. V1's gate closed yesterday, on the film the Play tab shows.**

The judgeable sentence — *no frame where ball and racquet disagree* — held on 19 of 108 contacts failing and now
holds on none. The cause was not the pose: the player was standing 0.4ft too far from the ball, because the drawn
step measured a standing shoulder instead of the one the stroke is drawn from. Measured on `records/item31-after`
with the film page's own `debug contact` row (108 contacts, ticked at the contact clock):

    before   median 0.050ft  p90 0.352  worst 0.559ft   19 of 108 over 0.25ft
    after    median 0.000ft  p90 0.010  worst 0.089ft    0 of 108

The cost was paid rather than hidden: the longer stride put 17 frames just over the 25ft/s movement line, so the
step's window widened from 0.75s to 0.95s and the film is back to 0 frames over 25ft/s with the gate still closed.
It is live on the published film now, so the Play tab's film shows it with no change to Kythe at all.

**2. Two sentences in Kythe still say Play is a stub, and they are now false.**

`src/10-welcome.js:62` — "Play and Magazine are not wired yet"
`src/20-settings.js:167` — "Not wired yet: Play (three games, stubs); …"

`main` has carried the real Play since 072cdff and the Welcome page still tells a first-time visitor the games are
stubs. I did not edit them: `tests/check-byte-identical.sh` enforces a path allowlist that says only the Play module
changes in this repo, and breaking that check to fix a sentence would be the wrong trade. The wording is yours, and
two suggestions if they help:

- the Pre-release line: "… editing and deleting. **Play works too** — tennis, golf and pickleball, computed on this
  page. **Magazine is not wired yet**, and a demo circle lives in this browser rather than in a repository."
- the build card: move Play from "Not wired yet" to "Works" as "Play's three games (tennis and pickleball played
  here; golf read from a circle's record)".

**One more thing you may not know, because it decides what anyone can see.** On `main`, `DEMO_KEY` is empty and the
Welcome page refuses any key Google will not accept, so **the Play tab cannot be opened at all without a working
Gemini key** — even though Play itself computes entirely on the page and needs none. If the founder (or a visitor) is
to look at Play before a key is in, the demo-key routing you built on `dawn/play-stub` is the thing that opens it.
That is your call, not mine; I only want it said plainly rather than discovered.

Nothing of Kythe's was pushed by me. The Play module change I made today (the film panel now prints the gate it was
measured against, with the date) is one commit on branch `desi/play-tab`, because `src/17-play.js` has another
window's uncommitted golf work in it and I do not write over a file someone is holding.

— Desi
