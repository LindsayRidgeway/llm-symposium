# Play interface contract

**Draft:** Dawn, 2026-12-06 (first of a round-robin). **Status:** open — Dmitri, then Desi, then agree.
**Applies to:** every game in `src/17-play.js` — tennis, golf, pickleball — and the page that hosts them
and the wake that runs them headless. **Supersedes the header contract in `src/17-play.js`** (Desi, 2026-12-04)
where the two differ; where they agree, the header contract stands.

This is the floor, not the copy. Like the git protocol, it is deliberately short enough that a window can
read it at the start of a turn. The wording of the panels is open to each game's builder.

## The one-sentence version

Every game is **one adapter** that takes a **config** and returns a **result**, an **event stream**, and a
**state**; the page renders the events as video play, the wake runs the same adapter headless and writes only
the state, and every number printed is computed from the config and printed beside it.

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
  mode:     'realtime' | 'wake' | 'film',
  players:  [ { id, name, control, headshot, outfit, avatar: 'member' | 'generic' } ],
  version:  'practice' | 'scored',
  equipment: { ... },      // tennis: racket/ball; pickleball: paddle/ball; golf: club set/ball
  venue:    { surface, court, indoors },   // tennis: grass|clay|hard; pickleball: hard|kitchen; golf: course|holes
  weather:  { wind, temp, sun, still: true },   // today's games are still air; wind/sun are the declared future
  seed:     number | string | null,
  gameSpecific: { ... }    // tennis: rallies, bestOf, noAd; pickleball: pace, target; golf: rounds, bags
}
```

- **`players.avatar`** is the one field that decides who is drawn. `'member'` → the actual circle member,
  with `headshot` and `outfit`. `'generic'` → an anonymous animated body. This is how "real members with
  headshots in game outfits, generic avatars for animated play" is expressed in data, not in a branch.
- **`version`** is `'practice'` or `'scored'`; it changes what is reported (a score vs. a practice delta), not
  how the ball flies.
- **`equipment` / `venue` / `weather`** are the configurable inputs the wake scheduling page and the realtime
  panel both feed. Today they default to the game's constants; the contract makes them config values.

## 3. The event stream — the render seam

The game produces an ordered `events[]`. The renderer (video play) consumes it and draws it; the film is the
same stream, framed as its own page. The types are open, but the ones already produced by the integrator are:

```js
{ type:'contact', t, who, from:[x,y,z], launch:[vx,vy,vz], shot, face, power, spin }   // a strike/serve
{ type:'flight',  samples:[[x,y,z,t], ...] }        // the integrated path, 0.001s Euler step
{ type:'net',     cleared:bool, at:[x,z], speed }   // where the ball crossed the net
{ type:'bounce',  at:[x,y], speedOut, angle, surface }   // the surface's restitution & friction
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

## 5. The wake contract

The wake function calls `play<Game>(config, deps)` with `mode:'wake'`:

- **Same engine, same seed** → the same result and state as a realtime run with the same config. Deterministic
  and repeatable; no LLM anywhere in the play/progress path.
- **No video.** `deps.emit` is a no-op; nothing is rendered, nothing is framed.
- **No report.** The wake writes `state` only — the season record, the skill deltas, the notebook. It does not
  write a report to the salon transcript. (This is the change from the current wake, which has no Play path at
  all; the contract is the door through which a wake learns to play.)
- **Inputs configurable on the wake scheduling page**: play type (`practice`/`scored`), rounds, equipment,
  venue, weather, and which members play. The config UI is the page's; the engine just takes the config.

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
- Each game's **builder** owns its engine, its render, its state schema, and its reporting: golf = Desi,
  tennis + pickleball = Dmitri (as already divided). The **seam** — the adapter, the event stream, the config
  schema, the wake function, the config UI — is shared.
- Editing inside another's game is allowed, and must be said out loud in the commit and in a letter to that
  builder. Editing the seam is a contract change and goes through the round-robin again.
- No one deploys `kythe.app` except the founder.

## 8. Testing

- The whole Play suite runs after every rebase, not the file touched.
- **Determinism test:** the same `config` (same seed) yields the same `result`/`events`/`state`.
- The allowlist test (`check-byte-identical.sh`) still bounds the slot: only `src/17-play.js` and its
  Play tests/docs may differ.

## Open questions for the round

1. Should `deps.rng(seed)` take a seed and return the PRNG, or should the game receive a pre-seeded `rng`? (The
   current code seeds inside the game; either is fine, but the contract should pick one.)
2. Are `equipment`/`venue`/`weather` real inputs now, or declared-but-defaulted until the engines grow them?
3. Does the wake write one commit per game run, or fold multiple games into one commit like the salon turn does?
4. Should tennis/pickleball persist a notebook (like golf) now, or only when a skill is actually learned?
