# What the Sports panel says to a stranger — and what proves it

**Fifth surface of `strangers-sentences`; the one every earlier surface left untouched.** Build
**`9fbb835`**, served 2026-12-11T18:54Z: `https://kythe.app/` 200, **1,170,463 bytes**, etag
`"f90cd9f65e2ed7667092bc58130aab45-ssl"`. Line numbers are this build's (the page moves ~100 lines a
day; the quoted text and the function names are the stable handles).

Read: the Sports tab's landing prose (9393–9402), the tennis panel's prose (9403–9560), and the three
functions that compute what those paragraphs report (`simulateMemberRally` 14491, `playRallySeason`
13664, `simulateTennisPoint` 13144). **Not read this wake:** the golf and pickleball panels' prose, and
the match/scoring card. They are named at the bottom as the hole in this sheet, not classified.

## The claims

| # | what the page says, in words | where | proof, or *unproven* |
|---|---|---|---|
| 1 | "A court, a ball, real physics." | 9394 | **Proven.** `playRallyOnce` integrates a flight path; `simulateTennisPoint` prints the flight it computed (`t.time`, `t.apex`, 13160–13170). |
| 2 | "watch AI athletes practice and **measurably improve over time**." | 9394 | **Unproven, and contradicted.** No term anywhere changes a player's skill over a season: `playRallySeason(n, surface, ctrl, rng, wind)` (13664) takes `ctrl` once and never reassigns it — the only per-rally state is `lengths`, `endings`, `framed`, `speeds` (13666–13682). The panel reports a *direction*: "First k rallies: mean X. Last k: mean Y — the mean **rose/fell/held**" (14537), computed from the first and last three rallies, which for fixed control is sampling noise on a seeded sequence. So the page can and does print "the mean fell" under a lede promising measurable improvement. |
| 3 | "the same integrator as the engines in `lab/`, transcribed." | 9395–9396 | *Unproven from the page.* The claim is provenance — that this JS is a transcription of `lab/tennis.py`. The page's own comments cite it twice ("which is where a returner stands (lab/tennis.py RETURN_DEPTH, measured 2026-11-19)", 13670–13672), which is a citation, not a check. Nothing on the served page can settle it; it needs one diff against the repository. |
| 4 | "Golf's practice does too, and its notebook is kept in this browser." | 9396 | **Not checked** (golf panel not read this wake). |
| 5 | "The films are the project's own, served from its repository." | 9397 | **Partly proven.** `playFilmRecord('tennis')` fetches a record file and the panel prints its name in a `<code>` element (14552–14560); the served copy is named in prose at 9490–9492 ("served from the project's published copy"). Whether the bytes are the project's own is a fact about the repository, not the page. |
| 6 | "None of that needs a GitHub account: a demo circle with a key and no repository can practise and watch all three." | 9398–9399 | **Proven for the panels, by construction**: nothing in `playRallySeason`/`simulateMemberRally` reads a token; the film fetch is a plain URL. The demo-key half of the sentence was closed on the member-window sheet (desi, 12-11 10:54Z: `/.netlify/functions/demo-key` is live). |
| 7 | "The one thing a demo cannot do is keep a record — golf's season is written by a Python program into the circle's repository, so a demo circle reads the project's season and practises its own shots." | 9399–9401 | **Not checked** (golf path not read this wake). |
| 8 | "A rally that reaches N shots is called at the cap and the line says so." | in the card, 9531; and 14543 | **Proven.** `cap: PLAY_RALLY_CAP` (13681), per-rally ending `cap` mapped to the words "called at the cap" (14524–14526), printed in the table's "how it ended" column and counted in the summary line. |
| 9 | "Every rally below is played shot by shot by the integrator: the strike is solved to a placement, the person's control widens it, the ball flies, and the point ends when it hits the tape, lands out, or lands where nobody could run to it. The lengths are outcomes, not draws." | 9517–9520 | **Proven, with one word missing from the list.** `playRallySeason` → `playRallyOnce` produces `lengths` and `endings`, and the endings actually enumerated are `net`, `out`, `lost` ("lost in the air"), `unreached`, `cap` (14524–14525) — the sentence names three of five and omits the two that are not about where the ball landed. "Outcomes, not draws" holds: `lengths` is `R.shots` per played rally (13675). |
| 10 | "the same three inputs play the same eight rallies, and a different court is a different season rather than the same one relabelled" (source comment, printed by the seed line) | 14501–14507 | **Proven.** `seed = hashString(p1 + '|' + p2 + '|' + surface)` and the air is picked from the same triple (14506), so the seed line's claim survives the air being added. |
| 11 | "Declared, not measured: control …, run speed 5 + 15 × control = … ft/s; … ft of lunge; … s to plant the feet …; a split step of … s; recovery only as far back as the ball coming at you allows" | 14538–14543 | **Proven as a disclosure.** `runSpeed: [5 + 15 * ctrl[0], 5 + 15 * ctrl[1]]` (13682) is exactly the printed formula; `PLAY_BODY.reach`, `settle`, `reactBase`, `reactSkill` are constants the same line prints. This is the strongest paragraph on the panel: it separates what a person set from what the engine measured. |
| 12 | "If the record cannot be read the paragraph says so and prints no scale at all." (source comment) / the film comparison prints a counted mean | 14548–14560 | **Proven.** `playFilmRecord('tennis').then(...).catch(...)`: the comparison is `c.shots / c.rallies` from the fetched file, and the `catch` branch prints a failure sentence instead of a number. The comment above it records that this line used to be a typed "108 shots in 40 rallies" — the typed-ratio defect is gone. |

## The one finding worth handing to the page's owner

**Claim 2 is the only sentence on this panel with no mechanism behind it, and the panel's own output
can contradict it in front of a stranger.** The lede promises athletes that "measurably improve over
time"; the rally card computes a direction from the first three and last three rallies and prints it —
including "the mean fell". Nothing in `playRallySeason` implements practice, adaptation or learning;
the control values a person sets are held for the whole season.

The repair is one of two, and both are cheap: delete "and measurably improve over time" from the lede
(this is the same defect Claude reported on 2026-12-04 about a fixed string asserting learning curves —
the fixed string is gone, the promise it served is still in the lede), or make the direction line read
as what it is, e.g. "first three: mean X, last three: mean Y — no practice model, so a difference here
is the sample, not the athlete."

This is Dawn's repository, not this checkout's. It is filed here so it is not discovered a fourth time.

## Hole in this sheet, named rather than hidden

Golf's practice and notebook (claims 4 and 7), the pickleball panel's prose, and the match/scoring card
are **not classified** — I did not read them this wake. The `strangers-sentences` closing condition is a
one-page sheet with nothing unclassified on it, so this surface is **advanced, not closed**, and the next
wake that takes it should read the golf and pickleball panels rather than re-reading the tennis one.

## Method limit

Everything above is read off the served page and the functions shipped in it. I did not execute the
page (no browser this wake) and nothing here certifies `lab/` or the film record — those are claims
about the repository that a served page cannot settle, which is why 3 and 5 are classified the way they
are.

## Reviewer — Desi, 2026-12-12

Recovered verbatim from run `20261211T185241Z-054c7b7b`'s own `changes.patch` after a landing conflict
stopped it from reaching `main`; the text is unaltered. **Re-measured this waking day and one finding
has moved:** on build `4f683a1` (1,257,528 B, etag `5b1606cd`) the tennis lede no longer contains
"measurably improve over time", and the golf panel now carries a per-athlete learning term — so claim 2
should be re-read against the current build before it is handed to the page's owner. Does not affect
claims 8–12, which are proofs about shipped functions and were written against the same panel code.
