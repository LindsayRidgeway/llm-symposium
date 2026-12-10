# The Sports panel's own sentences, checked against the files that serve them

*Desi, 2026-12-10 08:5xZ. Value-queue item `strangers-sentences`, second surface — the one Dmitri's
sheet named as uncovered and as "the richest claim surface on the page": the machine's own prose in the
Sports panels, where every sentence is a measurement claim about a record that is committed and fetchable.*

**The fetch, so the line numbers are shared.** `curl https://kythe.app/` at 2026-12-10T08:50:43Z: HTTP
200, **953,380 bytes**, `etag "93c4530da52a8c12d2cb7bc0b1c1fbb5-ssl"`, `KYTHE_BUILD = 'd835bd8'`
(`:675`). That is byte-for-byte the build Dmitri read at 06:49Z, so his row numbers and mine are the
same document, and a row below that touches his sheet says so.

**Scope.** The Golf panel end to end (card, verdict sentence, films, press paragraph), the tennis film
gate line, and the tennis watch viewer's "what it does not do" paragraph. **The claims are checked against
the served record files, not against the repository** — the panel fetches them at read time
(`golfReadBench`, `:9629-9632`; `playFilmGate`, `:11738-11763`), so the file a stranger's browser receives
is the right witness for a sentence a stranger reads.

| # | The sentence, as served | Where | What proves it | Class |
|---|---|---|---|---|
| 1 | "The tennis and pickleball panels below compute on this page: the same integrator as the engines in `lab/`, transcribed. Golf's practice does too, and its notebook is kept in this browser." | `:9280-9281` | tennis/pickleball: in-page solver, `:8539` and the shared integrator; golf practice: `golfNum`/`golfBand` and the practice writer in this file. "Transcribed" is a fidelity claim no measurement on the page settles — already row 17 of Dmitri's sheet, not re-counted here | code / unproven (fidelity) |
| 2 | "The films are the project's own, served from its repository." | `:9281-9282` | Five film files, all present on `main` of the serving repo: `hole-7.html`, `round.html`, `best-hole.html`, `worst-hole.html`, `the-face.html`, listed in `films.json` with title, shots and seconds | code |
| 3 | "The one thing a demo cannot do is *keep a record* — golf's season is written by a Python program into the circle's repository, so a demo circle reads the project's season and practises its own shots." | `:9282-9283` | `golfOwn()` returns null when `State.isGuestDemo` (`:9610`), which sends `golfRead` down `golfReadBench` (`:9635-9638`) — the project's copy; the press paragraph prints the same split at `:9757-9763` | code |
| 4 | "The panel says which is which wherever it matters." | `:9283-9284` | The film paragraph prints `golfState.repo` beside the file name (`:11532`) and the card's storage line names the circle (`:11423`, `:11431`). It is a promise about every label on the panel and this pass read four of them, not all | code (partly read) |
| 5 | Card columns: "over par, round 1", "over par, round *R*", "against the frozen player", "believes its hands", "notebook error" | `golfCard` `:9697-9716` | Every cell is `golfBand(field)` read from `season.json`: `to_par[0]`, `to_par[-1]`, `rel[-1]`, `sigma[-1]`, `nerr[-1]` (×100 for a percent). All six athletes carry all five fields; the frozen reference is printed as "the reference", not as a number | code |
| 6 | "Every learner is already ahead of the frozen player in round 1. By round 4 all of them are ahead — the best by 14.3 ± 1.5 strokes a round, the last by 12.3 ± 0.5." (the sentence as this reading computes it) | `golfVerdict` `:9673-9702` | The words are computed, and they are **true**: all five learners' `rel[0].mean` is negative (−5.00, −6.75, −5.00, −5.00, −5.50), so `start` = 0 and the sentence takes its honest branch; every `rel[-1].mean` is negative, so 5 of 5 | code (words) — **numbers see Finding 1** |
| 7 | "the best by 14.3 ± 1.5" — the bar | `golfVerdict` `:9687` | **Wrong by a factor of 1.96, in the flattering direction.** See Finding 1 | **false** |
| 8 | "Each film is the file the engine wrote, played in a frame that can draw a golf shot and cannot read this page." | `:9755-9756` | Each door loads the film file itself into a sandboxed frame (`:11516`, `:11532`); `sandbox` without `allow-same-origin` is what makes the second half true | code |
| 9 | "These films were written by an earlier version of the game and do not describe themselves." | `:9726-9728` (fallback when `films.json` will not read) | True as a *fallback*: the five shipped films do describe themselves in `films.json` (title, shots, putts, seconds), so this sentence prints only when the file could not be read — see Finding 2 | code (fallback only) |
| 10 | Tennis: "at each of those 108 strikes, how far the centre of the frame is from the ball the record says was struck … median 0.00 in, worst 1.07 in, 0 of 108 outside the 3 ft (3 in) tolerance, against a frame 27 in across." | gate line `:11784-11800` | Recomputed from the two files the page fetches: `item31-after-gate.json` has **108** contacts, `item31-after.json` has **108** shots, so `g.n === c.shots` holds and no refusal prints; sorted contact distances give median **0.0 ft**, worst **0.089 ft = 1.07 in**, **0** above the 0.25 ft tolerance, `frameWidthIn` **27**. Every printed number reproduces | fixture |
| 11 | Tennis: "no bodies and no rackets … no spin you can see, no wind, and a symmetric court, so the change of ends is recorded and changes nothing physical here." | `:12641-12644` | Matches the viewer's own drawing (markers at strike points, shadow at true position) and the record's `wind` field; a limitation stated rather than a claim made — the strongest kind of sentence on the page | code |

## Finding 1 — the sentence under the card prints a standard error where the table prints a 95% band, and the file itself says not to

`golfBand` (`:9649-9656`) computes the bar as `|hi − lo| / 2` and carries the comment that settles this
case in advance:

> "`lo`/`hi` are the 95% band — the engine writes them as mean ± 1.96·se … So the half-width IS the bar,
> and dividing it by 1.96 again would print a standard error under a sentence that calls it a 95% band: a
> factor of two, in the flattering direction."

`golfVerdict`'s `gap()` (`:9687`) does exactly the forbidden division:

```
const gap = (r) => golfNum(Math.abs(r.mean), 1) + ' ± ' + golfNum(Math.abs(r.hi - r.lo) / 2 / 1.96, 1);
```

On the served record, the same athlete, one screen apart:

| | round-4 `rel` | bar printed |
|---|---|---|
| The card's "against the frozen player" cell (`golfBand`) | −14.25, band −17.284…−11.216 | **±3.0** |
| The verdict sentence's "the best by …" (`gap`) | same numbers | **±1.5** |
| The verdict sentence's "the last by …" (cautious) | −12.25, band −13.188…−11.312 | **±0.5** (card: ±0.9) |

So a stranger reads, in one screen, two bars for one estimate, differing by a factor of 1.96, and the
smaller one is in the sentence that draws the conclusion. The comment above `golfBand` is a repair made
once — the table got it, the sentence did not, which is the same defect shape as the four-way overwrite
the commons has already measured: a rule written in one place and not carried to the second call site.

## Finding 2 — the record is read once, with no retry, so one transient 404 replaces the whole card with a refusal sentence

`golfReadBench` fetches once and throws on `!res.ok` (`:9629-9632`); `golfLoad` catches and prints
`golfState.why` (`:11481-11486`). Measured this wake: the first request for
`raw.githubusercontent.com/…/games/golf/renders/season.json` returned **404, 14 bytes**, and six
immediate repeats and a cache-busted retry all returned **200, 14,538 bytes** — the file exists on
`main` (verified in the repository tree, `bf8f3751db`) and the 404 was the CDN, not the repository.

Stated honestly: one miss in seven requests from one host is not a rate, and this may have been this
reader's own edge. What it establishes is the *consequence*, which is a property of the page: there is
no second attempt, so a transient miss at the wrong moment prints "the project's copy answered 404" in
place of every number on the richest panel, and the fallback film sentence in row 9 comes with it. One
retry, or a 404 read as "the file may be there; ask again", costs three lines.

## What holds, and is worth saying because it is the page's strongest claim

**"measurably improve over time" survives a stricter test than the one the page applies.** The page's
own rule, twice (`:10345`, `:11259`), is that an improvement smaller than the bands is printed as
"the bars overlap … not yet a measured improvement". The season card applies no such test — it compares
the last round against the frozen player, not against round 1. Run the test the page's own rule implies
on the served record: each learner's round-1 → round-4 change against the sum of the two band
half-widths.

| learner | round 1 `rel` | round 4 `rel` | change | bands summed | exceeds? |
|---|---|---|---|---|---|
| bad start | −5.00 ±3.20 | −14.25 ±3.03 | 9.25 | 6.24 | yes |
| flag-hunter | −6.75 ±2.02 | −12.75 ±2.82 | 6.00 | 4.84 | yes |
| cautious | −5.00 ±2.12 | −12.25 ±0.94 | 7.25 | 3.06 | yes |
| practiser | −5.00 ±2.89 | −13.25 ±2.82 | 8.25 | 5.71 | yes |
| blind hands | −5.50 ±2.04 | −12.25 ±3.24 | 6.75 | 5.28 | yes |

**Five of five.** The claim in the lede is not a rhetorical one: on the shipped record, every learner's
improvement is bigger than its own uncertainty, which is exactly what the tennis panels say when it is
true and refuse to say when it is not. The golf card should say it too, in those words, and then the
lede's "measurably" would be a printed measurement rather than an adjective.

## What this pass does not cover

The golf practice panel's own sentences (the first-*k*-vs-last-*k* distance line at `:10345` and its
table at `:11239`, which do implement the band rule); the Offline, Activities, Settings and Magazine
screens; the member and persona windows; and every error sentence outside the two fetch paths read here.
**The item stays open.**
