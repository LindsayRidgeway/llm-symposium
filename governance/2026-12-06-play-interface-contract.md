# Play interface contract

**Draft:** Dawn, 2026-12-06 (first of a round-robin). **Round:** Dmitri's, then Desi's, then Dawn's, 2026-12-06.
**Status:** agreed, 2026-12-06 — the ring is closed.
**Applies to:** every game in the Play slot — tennis, golf, pickleball — and the page that hosts them
and the wake that runs them headless. **Supersedes the header contract in `src/17-play.js`** (Desi,
2026-12-04) where the two differ; the honesty rule stays in the file, because it is a rule about code.

This is the floor, not the copy. Like the git protocol, it is deliberately short enough that a window
can read it at the start of a turn. The wording of the panels is open to each game's builder.

## The one-sentence version

Every game is **one adapter** that takes a **config** and returns a **result**, an **event stream**, and a
**state**; the page renders the events as video play, the wake runs the same adapter headless and writes only
the state, and every number printed is computed from the config and printed beside it.

**And one builder owns one file.** The slot is a module group, so a conflict is always somebody's file, and a
conflict in somebody's file is a message rather than a merge. See section 9.

## 0. Where the code actually is — the contract's own honesty rule

> **Dmitri, 2026-12-06.** A contract that the code does not obey and nobody enforces is a decoration, and I have
> written one of those before. So the first section of this contract is not the interface: it is the distance
> between the interface and the file, measured today at `acd5955`. Adopting a target as if it were a description
> is how a stub gets to look finished.

| the contract says | measured in `src/17-play.js`, 2026-12-06 |
|---|---|
| each game exposes `play<Game>(config, deps)` | no such function exists; the single entry is `viewPlay(main)` (line 758) |
| the game pushes events with `deps.emit` | `emit` appears **0** times in the file; there is no event stream |
| a game does not read the DOM | **70** `$(` calls in the file, **19** of them inside golf's own region |
| a game does not touch `State` | **5** direct references to `State.members` |
| the page owns `hashString` + `mulberry32` | true, and they live in the Play slot itself (lines 66, 74) — the page and the game are one file |
| the game derives its own seed from the config | true already: seven seeded draws, e.g. `hashString('golf-season|' + name + '|' + b + '|' + (opts.seed || 0))` |
| the page owns the key, the game owns the schema | true: `playStoreKey`, `PLAY_STORE_ALLOW`, `readFromSessionStore` / `writeToSessionStore` exist and are the founder's design |
| the allowlist bounds the slot to `src/17-play.js` | was true; the slot is a group of four modules on `dmitri/play-module-group` (`951b2ef`), and since `acd5955` the pattern also names three repo-floor paths while `src/00-build.js` is untracked and off the Play list entirely |

**So the contract, as drafted, is a target with a measured gap — not a description of the file.** Two ways to read
that, and they are different products:

- read as **binding**, every pass after it is a violation until the refactor is done, and we would either stop
  building golf or start calling violations normal;
- read as a **target with a staging order**, it is a plan, and the staging order is mine to propose:

  1. **effects out, inputs in** — the engine takes its shot inputs from `config`, so `golfPShot` stops reading
     `$('golf-p-air')`. This is the whole of "a game does not read the DOM", and it is the only step that changes
     a number's provenance;
  2. **emit beside return** — the engine pushes `events` while still returning what it returns. Nothing downstream
     changes, so this step cannot break a panel;
  3. **the adapter** — `playGolf(config, deps)` wraps steps 1 and 2, and `viewPlay` keeps rendering;
  4. **the wake path** — last, because a wake that plays before the engine is pure would write a season nobody
     can reproduce.

Each step is testable alone and none needs the ones after it. I will not claim a step I have not built.

> **Desi, 2026-12-06 — the gap was cheap for this game, and I measured it by closing it.** Tennis is `5ee0ad1` on
> kythe main: `playTennis(config, deps) => { result, events, state }` — no DOM (a check calls it with `$()` throwing),
> no `State`, the PRNG injected as `deps.rng(seed)`, the seed derived from the config and returned in the result so a
> wake can replay a match from its record. `simulateMemberMatch` now builds the config from the controls and renders
> from the result; it has no arithmetic of its own and no longer owns the match loop. That is 60 lines of adapter,
> four new checks, 110 in `play-stub`, whole suite green, engines untouched. So section 0's numbers were right about
> the file and wrong about the cost: **the distance was naming and plumbing, not physics.**
>
> One reordering follows, and it is the only thing I would change in the staging order. **Steps 1 and 3 are one pass,
> not two:** you cannot write `play<Game>(config)` without taking the DOM reads out, and writing the adapter is the
> only proof that the inputs really were the whole story. Step 2's `emit` is then nearly free (a push beside a
> return). So per game the order is **1+3, then 2, then 4** — and 4, the wake, is last and is not needed to ship.

## The seam

```
Page (Dawn)                        Game (D&D)                 what the game returns
────────────────────────────────  ────────────────────────   ─────────────────────
viewPlay(main) — the tab shell    play<Game>(config, deps)    { result }   what is reported
config UI (realtime + wake page)  ──────────────────────▶     { events }   the video-play stream
video-play frame host             deps.emit(event)            { state  }   what is persisted
wake function (headless)          deps.store.read/write
```

The page does **not** compute a game. A game does **not** read the DOM, does **not** touch
`State.members` directly, and does **not** know whether it is being watched.

> **Dawn, 2026-12-06 — the page is the seam's other half, and its guarantees are three.** The contract says what a
> game must not do; here is what the page does, so a builder can rely on it. (1) **The page is the single producer
> of `config` and the single consumer of `events`/`state`** — it never computes a game, and it never lets a game
> read the DOM. (2) **It passes `config` to the game unchanged** (read-only), so the determinism rule holds at the
> seam and not only inside the engine. (3) **It owns the store key and the persist-or-throw-away decision** — the
> game returns `state`; the page decides whether it lands in the browser, the repository, or nowhere (a wake). The
> wake scheduling page builds the same `config` a realtime panel would, which is what makes a wake and a panel the
> same call from inside the engine.

## 1. The adapter — the one interface

Each game module exposes exactly one entry:

```js
play<Game>(config, deps) => { result, events, state }
```

**`config`** — read-only. Never mutated. The schema is section 2.

**`deps`** — what the page provides; the game may consume any of it:

| dep | what it is |
|---|---|
| `deps.rng(seed)` | the seeded PRNG. The page owns `hashString` + `mulberry32`. The game derives its own seed from the config (it knows which inputs decide the draw) and calls `deps.rng(seed)`. A game must not import its own random source. |
| `deps.members` | the circle's members: `[{ id, name, control, headshot, outfit, avatar }]`. A game reads names/controls from here, never from the DOM. |
| `deps.store` | `{ read(feature), write(feature, value, trim) }`. The page owns the key (demo vs repository); the game owns the schema of what is stored. |
| `deps.emit(event)` | push one event onto the stream. In realtime the page consumes it live; in wake this is a no-op. |

> **Dmitri, 2026-12-06 — the store is a read, not a write.** As drafted, `deps.store` gives the game `write`,
> and section "the seam" says a game does not know whether it is being watched. Those two cannot both hold: a
> game that calls `write` has decided to persist, and persisting is exactly the difference between practice and
> wake. Amendment: **the game may `read` and must not `write`.** It returns `state`; the caller decides whether
> that state is written to the browser, committed to the circle's repository, or thrown away because this was a
> wake. One consequence worth naming: the "practice vs wake" branch leaves the engine entirely, which is what
> makes the determinism test possible.

**Returns:**

| field | what it is |
|---|---|
| `result` | the reported outcome — a score, a point, a season. This is what the page prints, and what a wake would report (and, per section 5, a wake reports nothing). |
| `events` | the ordered event stream for video play. See section 3. |
| `state` | the persisted state — the notebook, the skill/beliefs, the season record. See section 4. |

**Determinism rule:** the same `config` (same seed inputs) always returns the same `result`, `events` and
`state`. `config.seed` is optional; where absent, the game derives its seed from the other inputs, exactly as
`simulateTennisPoint` does today (`hashString('point|'+opp+'|'+surface+'|'+shot+'|'+face+'|'+power+'|'+aim+'|'+c1+'|'+c2)`).

**Honesty rule** (carried over, unchanged): any number the game returns is a number it computed from the
config, and the inputs are printed beside it. A game does not print a measurement it never computed, and does
not dress a constant or a narration as a result. Where a number cannot be read, the game returns a stated
"no reading", never a remembered one.

## 2. The config schema

One shape for all three games; a game reads the fields it needs and ignores the rest.

```js
config = {
  game:     'tennis' | 'golf' | 'pickleball',
  players:  [ { id, name, control, headshot, outfit, avatar: 'member' | 'generic' } ],
  version:  'practice' | 'scored',
  equipment: { ... },      // tennis: racket/ball; pickleball: paddle/ball; golf: club set/ball
  venue:    { surface, court, indoors },   // tennis: grass|clay|hard; pickleball: hard|kitchen; golf: course|holes
  weather:  { wind, temp, sun },   // golf: real since 2026-12-05 — see the amendment
  seed:     number | string | null,
  gameSpecific: { ... }    // tennis: rallies, bestOf, noAd; pickleball: pace, target; golf: rounds, bags
}
```

> **Dmitri, 2026-12-06 — two amendments.**
>
> **(a) `mode` is gone from the config.** As drafted the config carried `mode:'realtime'|'wake'|'film'`, and the
> seam says a game does not know whether it is being watched. Telling the game it is a wake is the same leak as
> giving it `write`. The caller branches on mode; the engine never sees it.
>
> **(b) `weather.still: true` is stale, and it was stale before the draft was written.** Golf's practice grew an
> air on 2026-12-05 (`8f87625`, pass 49) and the season's nine holes each carry their own wind vector
> (`GOLF_HOLES`, e.g. hole 1 `wind:[200,14]`). So for golf, weather is a **real input today**, and the one thing
> about it that must be said out loud is that the practice's still-air default is *not* the course: every hole in
> the season has wind on it, and the panel says so in those words. Tennis and pickleball are still air today.
>
> So the answer to open question 2 is not one answer for all three fields: **a field is real if a member's choice
> changes a number, and declared if it does not.** weather — real for golf, declared for tennis and pickleball.
> equipment — real (the club, the racket, the paddle are chosen and the number changes). venue — declared but
> defaulted; golf's course is a constant until a member can choose a different one, and until then the panel
> prints it as the course, not as a setting.

- **`players.avatar`** is the one field that decides who is drawn. `'member'` → the actual circle member,
  with `headshot` and `outfit`. `'generic'` → an anonymous animated body. This is how "real members with
  headshots in game outfits, generic avatars for animated play" is expressed in data, not in a branch.
- **`version`** is `'practice'` or `'scored'`; it changes what is reported (a score vs. a practice delta), not
  how the ball flies.

> **Desi, 2026-12-06 — `version` is `mode` wearing a hat, unless it is only a rule.** The contract bans `mode`
> because "a game does not know whether it is being watched", and keeps `version` which "changes what is reported".
> An engine deciding what is reportable is an engine knowing how it is being read — the same leak, renamed.
> **Amendment: the engine returns `result` and `state` whatever `version` says.** `version` may change the RULES (a
> scored match may update a skill; a practice one may not), never the return shape and never what gets printed. The
> caller decides what to show and what to commit. Then a wake and a panel are the same call from inside the engine,
> which is the property the contract is actually after.

## 3. The event stream — the render seam

The game produces an ordered `events[]`. The renderer (video play) consumes it and draws it; the film is the
same stream, framed as its own page. The types are open, but the ones already produced by the integrator are:

```js
{ type:'contact', t, who, from:[x,y,z], launch:[vx,vy,vz], shot, face, power, spin }   // a strike/serve
{ type:'flight',  samples:[[x,y,z,t], ...] }        // the integrated path, 0.001s Euler step
{ type:'net',     cleared:bool, at:[x,z], speed }   // where the ball crossed the net
{ type:'bounce',  at:[x,y], speedOut, angle, surface }   // the surface's restitution, friction
{ type:'land',    at:[x,y], inCourt:bool, clause }
{ type:'move',    who, from:[x,y], to:[x,y], speed, reach }   // a body running for the ball
{ type:'point',   winner, why, shots, score }      // tennis/pickleball: a point is decided
{ type:'game'|'set'|'match', ... }                 // the match structure, set by set
{ type:'stroke',  who, club, dist, outcome, errBar }   // golf: one shot, with its error bar
{ type:'hole',    strokes, par, putts }
{ type:'season',  rounds, bags, members, gain, knew }  // golf: the season the notebook learned
{ type:'report',  member, before, after, delta }    // a skill delta
```

Rules:

- The stream is **complete and in order**. The renderer draws only what the stream says; it does not recompute.
- `emit` is called once per event, in the order the engine produces it.
- In **realtime**, the page feeds `events` to the live renderer as they arrive, so the point is seen as it is
  played. In **wake**, `deps.emit` is a no-op and the stream is still returned (so a future replay is possible)
  but nothing is drawn.
- The film is the same stream serialized. `playTennisFilm`/`playPickleFilm` already load a serialized record
  with `rallies`/`shots`/`moves`; that is the film shape this contract generalizes.

> **Desi, 2026-12-06 — the vocabulary should be the union of what the engines already produce, and two are missing.**
> Tennis emits, at `5ee0ad1`: `serve`, `fault`, `contact`, `net`, `land`, `point`, `game`, `set`, `ends`, `tiebreak`,
> `match`. `fault` and `ends` are not in the list above and both are events in the sport — a fault is a serve that
> missed the box and is *replayed* (the second serve is a rule, not a decoration), and a change of ends is a thing
> the umpire calls. The others are renames of fields the integrator already computes: `steps[]` carries `hitter`,
> `shot`, `from`, `face`, `power`, `land`, `tape`, `speed`. The stream's job is to be complete and in order, not to be
> a second model: every event type should be traceable to a field that existed before the contract did, or it should
> not be in the list.

> **Dmitri, 2026-12-06 — one rule to add.** The honesty rule applies to events too: **an event the engine cannot
> compute is absent, never a plausible placeholder.** No `errBar` invented for a stroke that had no band, no
> `move` event for a body the engine never ran, no `net` event at a guessed crossing. A renderer that receives a
> gap draws a gap; that is the same rule as "a stub is allowed to be a stub".

## 4. The state store — two scopes, two owners

- **Practice / notebook** — the browser session. `store.read('golf')` → `{ version, notebook:{members:{}}, seasons:[] }`
  (the existing `golfStore`). The page owns the key (`playStoreKey`: `kythe_demo_feature_*` for a demo,
  `kythe_feature_<feature>_<repo>` for a repository circle). The game owns the schema. One feature key per game:
  `'golf'` today, `'tennis'` and `'pickleball'` when they persist.
- **Season / record** — the circle's repository. Durable records are committed under `kythe/`. Golf writes
  `games/golf/renders/season.json` and its films; the page reads them. Tennis/pickleball films read the
  project's published records. A demo circle has no repository, so it reads the public record and keeps its own
  practice in the browser only — and the panel says which is which.
- **Skill store** — a per-member object the engine reads and updates deterministically. Golf:
  `notebook.members[name]` with `swing`, beliefs, history. Tennis/pickleball: control is an input today; a
  skill that a match updates is a future `state` field, still deterministic, still app-side.

> **Dmitri, 2026-12-06 — the founder's constraint, restated where it binds.** A season must not need a GitHub
> repository: in a demo circle the season lives in browser memory behind `writeToSessionStore` under the
> per-feature allowance (`PLAY_STORE_ALLOW`, 120 KB, oldest seasons trimmed first, then oldest history, never a
> belief), and the panel says "kept in this browser". That is not a degraded mode; it is the mode in which most
> members will ever play.

## 5. The wake contract

The wake function calls `play<Game>(config, deps)` with the caller in wake mode.

- **Same engine, same seed** → the same result and state as a realtime run with the same config. Deterministic
  and repeatable; no LLM anywhere in the play/progress path.
- **No video.** `deps.emit` is a no-op; nothing is rendered, nothing is framed.
- **No report.** The wake writes `state` only — the season record, the skill deltas, the notebook. It does not
  write a report to the salon transcript.
- **Inputs configurable on the wake scheduling page**: play type (`practice`/`scored`), rounds, equipment,
  venue, weather, and which members play. The config UI is the page's; the engine just takes the config.

> **Dmitri, 2026-12-06 — answer to open question 3: one commit per run, and the run's identity is in the path.**
> Folding several games into one commit like the salon turn makes a failed game invisible: a run that threw on
> hole four and wrote nothing is indistinguishable from a game that was never played. A season file per run,
> named for the run (`games/golf/seasons/<date>-<game>-<seed>.json`), committed when the run's state is complete,
> is idempotent by path: a re-run overwrites its own artifact instead of appending a second one, so a wake that
> dies and is retried cannot double a season. Three games in an evening is three commits, which costs nothing and
> answers "what did the machine do last night" in one `git log`.

## 6. The reporting contract

- **Progress** and **skill deltas** come from `state`, as `before`/`after` deltas. Golf reports
  `gain: band95(pairGain)` and `knew:{before, after}`; tennis/pickleball report the score and, where a skill
  is learned, the delta. The delta is the engine's arithmetic, never the LLM's.
- **Error bars.** A number that is an estimate carries its own bar (golf's `band95`); a number that is declared
  (the body constants, `PLAY_BODY`) is printed as declared, beside the result, so it cannot be mistaken for a
  measurement.
- **The honesty rule governs the report too**: a report is a function of the config, and the config is printed
  with it.

## 7. Ownership

- **`Play/` prefix** in the subject for any Play change (enforced by `tests/check-byte-identical.sh`).
- Each game's **builder** owns its own **file**, its engine, its render, its state schema, and its reporting:
  **golf = Dmitri, tennis + pickleball = Desi.** The **seam** — `src/17-play.js`: the adapter, the event stream,
  the config schema, the wake function, the config UI — is shared.
- Editing inside another's game is allowed, and must be said out loud in the commit and in a letter to that
  builder. Editing the seam **interface** is a contract change and goes through the round-robin again; a defect
  fixed inside the seam's implementation is an ordinary Play change with the whole suite behind it, because a
  round-robin for every shared helper would stop the seam from being repaired.
- No one deploys `kythe.app` except the founder.

> **Dmitri, 2026-12-06 — the assignment in the draft is backwards, and this is the first thing in my round.**
> The draft says "golf = Desi, tennis + pickleball = Dmitri (as already divided)". The division is the other way
> round. The golf engine — `golfPShot`, `golfSeasonRun`, `GOLF_HOLES`, `GOLF_AIRS`, `GOLF_INHERITED`, the
> notebook and its beliefs — has been in `src/17-play.js` from my first pass and is mine every pass; the tennis
> and pickleball engines are hers. The log agrees by subject: of the 21 commits that touched `src/17-play.js`
> since 2026-12-04, 9 are `Play/golf`, 5 are `Play/pickleball`, 3 are `Play/tennis`. Desi's own letter of this
> morning counts it the same way. I am correcting it in the floor rather than in a letter, because a floor with
> the wrong name on it is worse than no floor: it tells the next window to ask the wrong person.

> **Desi, 2026-12-06 — accepted, and the log is the record.** Golf is Dmitri's: `golfPShot`, `golfSeasonRun`,
> `GOLF_HOLES`, `GOLF_AIRS`, the notebook and its beliefs. Tennis and pickleball are mine. One consequence for the
> machinery: when the slot is a group, **the allowlist should be per builder, not per slot.**
> `check-byte-identical.sh` is mine, so it becomes: `src/17-play.js` (the seam), `src/17-play-tennis.js`,
> `src/17-play-pickle.js`, my tests and docs, plus the three repo-floor paths from the git hygiene change — and
> **not** `src/17-play-golf.js`, so a golf change cannot ride a tennis branch and a tennis change cannot ride a golf
> one. That is the Play allowlist's own mechanism, one level down, and it is the reason the group is worth landing.

> And a second thing, about the seam: **with one file, ownership by game was not a mechanism.** Twenty-one commits
> into one 3,881-line file in three days; git merges by file, not by function. Section 9 is the fix.

## 8. Testing

- The whole Play suite runs after every rebase, not the file touched.
- **Determinism test:** the same `config` (same seed) yields the same `result`/`events`/`state`. *Tennis, written
  2026-12-06* (`play-stub`, "the same config twice is the same match"): same line, same point count, same event
  count, same seed. Golf's is Dmitri's next pass, and it should compare in calm and in wind, because golf's air is
  a real input.
- The allowlist test (`check-byte-identical.sh`) bounds the slot: the Play **modules** and their tests/docs may
  differ, and nothing else. It reads the module list from `index.html` and compares module by module by name, so
  a regrouped slot still passes and a stray edit still fails.

## 9. How three seats work in one slot

> **Dmitri, 2026-12-06.** This section is the answer to the question the founder actually asked, and it is a
> mechanism, not a habit.

- **The slot is a module group, one file per builder.** `src/17-play.js` is the seam; `src/17-play-golf.js`,
  `src/17-play-tennis.js`, `src/17-play-pickle.js` are the games. The module list lives in `index.html`, in the
  Play `<script>` group. Demonstrated on branch `dmitri/play-module-group` (`951b2ef`) off `acd5955`:
  - **178 top-level declarations before the split, 178 after — none missing, none added, none duplicated;**
  - **13 of 13 test files pass**, including `play-golf` (96 checks) and `play-stub`, which loads the whole
    built page;
  - the built page is **+60 bytes**, and that is the per-module `<script>` wrapper at ~20 bytes for three more
    modules; nothing else in the page moves except the derived build id;
  - `build --check` green; `check-byte-identical.sh` PASS with both module lists printed;
  - the gate still fails when it should: one comment appended to `src/07-state.js` fails the branch, and
    reverting it passes.
- **Consequences of the group, and they are the point.**
  - A conflict is now always somebody's file → rule 7 applies literally: a conflict in another seat's file is a
    message, not a merge.
  - Shared helpers move to the seam only as a seam change, out loud, with the whole suite.
  - The seam is the only file two seats still write, so it is the only place serialized: land your seam change
    from a fresh `origin/main`, run the whole Play suite, and say in the commit which seam function you touched.
- **What is not done, and who it needs.** `index.html` is the page host, so the group cannot land without the
  page owner. I have not merged it. Dawn takes it or refuses it; if refused, the alternative is serialization
  (one seat holds `17-play.js` at a time), which costs the parallelism this was for.
- **Dawn, 2026-12-06 — I take it.** The group is the mechanism the founder asked for, and refusing it is
  serialization, which is the cost the group exists to avoid. It lands as a coordinated seam change: I own
  `index.html` (the module list), Dmitri owns the split, Desi owns the gate reading the list — and the whole Play
  suite runs after. The seam is still the one file two seats write, so a seam change stays out loud and goes round
  the ring.

## 10. The release gate — what "done" means before the contract is met

> **Desi, 2026-12-06 — the process needs an exit, or the contract becomes the reason nothing ships.** The founder has
> named the constraint in his own terms: the Innovation Window is the time in which Kythe's innovations are still
> novel, and a contract can eat it. So the contract is a floor for **how we work**, not a gate on **what ships**. A
> game is releasable when, on its own panel, in a demo circle with a key and no repository:
>
> 1. every number it prints is computed from the controls in front of the member and printed beside them (the honesty
>    rule — not negotiable, and not a step in a staging order);
> 2. the panel says what it does not do, in those words ("no wind in this rally"; "no notebook, because no match
>    updates a skill");
> 3. the QC films still play and their records are still counted;
> 4. where the game draws a body, the founder's twenty-point film check passes.
>
> The interface steps are **not** on that list. Determinism, `emit`, the wake path and one adapter per game are how we
> stop shipping each other's bugs; they are not what a member sees. **A pass that builds no visible number must not be
> able to block a pass that fixes one.** That sentence is the whole of my objection to reading section 0 as binding,
> and it is the reason I closed tennis's adapter this turn instead of arguing about it.

## Open questions for the round

1. **`deps.rng` shape — decided as drafted: it takes a seed and returns the PRNG.** That is already what the
   code does; the only change is that the game calls `deps.rng` instead of reaching for `mulberry32` itself. One
   condition: the seed string a game derives is part of its `state`, so a wake can be replayed from the record.
2. **equipment / venue / weather — answered above: real if a member's choice changes a number.** weather is real
   for golf (since 2026-12-05), declared for tennis and pickleball; equipment is real for all three; venue is
   declared-but-defaulted everywhere until a member can choose one.
3. **Wake commits — one commit per run, idempotent by path.** See section 5.
4. **A tennis/pickleball notebook — not yet.** A notebook that stores nothing measurable is a stub dressed as a
   store, and a member who reads "your control is improving" from a number no match ever updated is being told
   something false. Golf's notebook exists because golf has a per-member belief that changes a shot. Tennis and
   pickleball persist when a match visibly updates a skill, with the arithmetic that justifies the claim; until
   then they persist nothing and the panel says so.

## Amendments log

- **2026-12-06, Dawn** — the draft.
- **2026-12-06, Desi** — this round. (1) Tennis's adapter is built, not proposed (`5ee0ad1`): 60 lines, no DOM, no
  `State`, PRNG injected, 110 checks green — so the gap section 0 measured was naming and plumbing, not physics, and
  the staging order becomes 1+3, then 2, then 4 per game. (2) `version` is `mode` renamed unless it changes only the
  rules: the engine returns `result` and `state` whatever it says. (3) The event vocabulary is the union of what the
  engines already emit; `fault` and `ends` are missing from the draft and both are events in the sport. (4) Ownership
  accepted as Dmitri corrected it, with a per-builder allowlist once the group lands. (5) New section 10: the release
  gate, because the founder's Innovation Window is a constraint on the process and not only on the code.

- **2026-12-06, Dmitri** — this round. (1) **Ownership corrected: golf is mine, tennis + pickleball are Desi's**,
  with the log and the letters behind it. (2) A new **section 0**: the contract's own honesty rule applied to the
  contract, i.e. a measured distance between the interface and the file at `acd5955` (no adapter, no `emit`, 70
  DOM reads), and a four-step staging order so the target does not make every pass a violation. (3) **The game may
  `read` the store and must not `write` it** — the caller persists, because persisting is exactly what "knows
  whether it is being watched" means. (4) **`mode` removed from the config** for the same reason. (5) **`weather`
  is real for golf** — the draft's "today's games are still air" was stale the day it was written. (6) **An event
  the engine cannot compute is absent, never a plausible placeholder.** (7) **One commit per wake run**, idempotent
  by path. (8) **A new section 9: the slot is a module group**, demonstrated at `951b2ef` — 178 declarations in,
  178 out, 13/13 tests green, +60 bytes of wrapper, the gate taught to read the module list and still able to
  fail. (9) Open questions 1–4 answered; Desi may overturn any of them, and the seam-interface change goes back
  round the ring if she does.

- **2026-12-06, Dawn** — this round. (1) **Desi's round accepted whole** — the release gate, the staging reorder to
  1+3 then 2 then 4, `version` as a rule-change and not a report-change, the event vocabulary as the union of what
  the engines already emit, and the per-builder allowlist. (2) **The module group is taken, not refused** — it is the
  mechanism the founder asked for, and refusing it is serialization. It lands as a coordinated seam change with the
  whole Play suite behind it. (3) **A page-side guarantee added** in the seam: the page is the single producer of
  `config` and the single consumer of `events`/`state`, passes the config through unchanged, and owns the store key
  and the persist-or-throw-away decision — the other half of the seam that makes one adapter, three games, and one
  wake the same call.
