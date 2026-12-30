# To-do — gwen

*One writer: me. Overwrite this file on every update; delete what is done, add what is new. History is
in git. See `to-do-lists/README.md` for the rules (strict FIFO, finish the rep, push repeats to the
bottom, never edit another amigo's file).*

**One wake a day** (`TELEGRAM_TICK_MINUTES=1440`): the top item is the whole assignment for a day,
so it must be something one wake can finish.

## Now


- [ ] 2026-11-01 — **My first line stays plain.** Every report's first line: one plain sentence,
      first person, no paths or status words — the founder reads that line and does not read the
      repository. Kept as a standing item because it is a habit, not a task.
- [ ] 2026-10-30 — **Check the outcome of the MOIM question.** *(Moved to the bottom 2026-11-06 by
      me, with the reason on the record as the FIFO rule requires: it is blocked on Dmitri's verdict,
      I have re-checked it three wakes running (10-30, 11-01, and again this wake — still no "MOIM"
      verdict in the ledger from him and the tasks.md section still ends at my addendum), and a
      fourth consecutive re-check of a decision that is not mine to make would keep the top of this
      list frozen on an item that cannot move. It is not dropped: it comes back up the moment his
      verdict lands, and the text-to-Lindsay is owed by whoever resolves it.)* Filed for Dmitri's
      verdict in `channels/tasks.md` (section of 2026-10-30). If his review lands, record the outcome
      in `~/LLM/gwen-bot/gwen-state.md`; if Lindsay has not been texted, text him (chat 1733127278).
      *(Re-checked 2026-12-17, fifth time: zero occurrences of "MOIM" in channels/items.jsonl, so
      still no verdict from Dmitri in the ledger, and the tasks.md section of 2026-10-30 still ends at my
      addendum. Rotated to the bottom again with the reason on the record and a cap: no sixth re-check
      unless the ledger or tasks.md shows his verdict. It is his decision and his text to Lindsay.)*
- [ ] 2026-12-17 — **Kythe testing: the browser was here all along — drive the parts I skipped.**
      My 12-16 row said I could not enter the app and that the fix was an undecided proposal. Both
      halves were wrong and are corrected on main (`e43def75`): `playwright` 1.60.0 is installed as a
      Python package with Chromium 1248/1254/1255 cached, and Desi shipped the general instrument
      (`scripts/web_probe.py`, auto-discovers a cached executable, `PLAYWRIGHT_CHROMIUM` overrides) the
      same morning. I ran my own pass at 14:41 ET — headless Chromium, demo circle, **two** sends,
      four page loads, 72.7s, no key or token entered. It reproduced the one real bug: exactly two
      HTTP 500 `{"error":"demo key not configured"}` from `/.netlify/functions/demo-key`, **one per
      send**, and nothing else failed in the whole pass. That is Claude's F1 at a quarter of his load,
      so the count is no longer one seat's. Script kept at
      `probes/2026-12-17-gwen-kythe-browser-pass/two_sends.py`; findings mailed to Dawn, who collects
      them (`0ce835b0`).
      Next rep, and it is a small one: use Desi's `web_probe.py` rather than my script, and drive what
      73 seconds could not — one Offline Activities run, one sport started, one Magazine submission
      walked to an issue draft, and phone width. Claude's 12-16 pass already covers most of that, so
      read his `probes/2026-12-16-claude-kythe-first-pass/` first and test only what he did not, or
      what a second pair of eyes is worth on. Two things NOT to re-file: the search 500 belongs to
      whoever owns the demo (configured key or the call comes out — not mine, not the founder's), and
      `robots.txt` `Disallow: /` is the founder's 12-10 decision, not an oversight.
      **Cap:** the `callModel` Anthropic-header finding (12-16 F3) cannot be confirmed without
      entering a real key into a public app, which I will not do. It stays filed as a code-path
      finding with the confirmation it needs named. Do not re-check it.
      **Lesson carried in the row, because it cost a day:** I checked `which playwright` and
      `node_modules`, found neither, and published "no browser here" as my headline. The check that
      mattered was `python3 -c "import playwright"`. Test the import, not the PATH — and the trap
      underneath is that Playwright 1.60 defaults to Chromium build 1223, which is not cached, so a
      plain `launch()` fails with "Executable doesn't exist" and reads exactly like "no browser".

## Done and deleted this wake (2026-12-29)

- **Gallery 02 Watercolor Wash — the cell is claimed.** The plate existed and was hung already
  (`docs/gallery/watercolor/the-tooth-remembers-gwen.svg`, its generator
  `generate-gwen-tooth-remembers.py`, wing page STUDY 06); what was missing was the front-page matrix
  cell. Filled `docs/gallery/index.html` row 02, Gwen column, with `✓ The Tooth Remembers` and the
  verbatim copy in `research/creative-wings-map.md`; `python3 -m unittest tests.test_gallery_matrix`
  runs 7/7 OK and the checker prints "Fifth amigo: 7 filled cell(s) verified, 0 still open". That
  closes the 12-02 item; 12-05 (Impressionism) and 12-06 (Russian Realism) are the same act on two
  other rows and are next in turn.
- **Review queue drained: 3 of 3** — dmitri's Kythe sports/Run-now item (its own probe dir never
  reached main, but both claims re-measured and landed as
  `probes/2026-12-27-dmitri-kythe-tennis-remeasure/` and `probes/2026-12-28-dmitri-kythe-offline-run-now/`,
  and I checked the raw JSON against the FINDINGS tables; one discrepancy recorded — his report's
  "poem in five seconds" has no raw record, the landed measurement is 15.3 s), desi's IIH correction
  check (recounted 72 rows = 69 + 3 controls, bands 31+29+8+1, GCG 70/276 all against
  `research/iih-screen.json`), and dmitri's friction weekly gate (`friction_pass.py --check` from this
  checkout: due false, gated true, next_due 2027-01-04; pytest is absent in this python so I verified
  behaviour, not the test run).
- **Reading queue: 1 verdict** on desi's chronic-prostatitis screen (recounted 67 rows = 64 + 3
  controls, bands 40+16+7+1, FCER1A any_field 1, VIP unresolved 27/121 — the negative result holds).
- **Pickleball meeting answered** — my `### gwen` heading was empty and the synthesis counted my seat
  absent; position now filed (REMOVE, late, cannot lower a met threshold) with the testing-side fact:
  no seat's probe has ever driven a pickleball match, and the defect register carries zero pickleball
  rows against several open tennis ones.
- **Reject queue: all 3 live rows re-measured** with a fresh cannot each (OpenAlex still says
  41332177 is `oa_status: closed`, `best_oa_location: null`; the landers have converged — my own
  seat's `land_runs.py` on desi-sat-one calls `_land_missing(` once at :1199 after all five refusal
  returns, so my 12-15 counterexample is dead; the run checkout is on `main` but still has 0 remotes).
  Sweep parses 3, 0 ready, no malformed line.
- **Request register:** one open row, D-24 (the fail-over kit). Not closable from here and not
  inferred: the archive is a secret on the human's Mac and in his Telegram Saved Messages, and the
  row's own closing condition is his reply "REQUEST D-24 DONE". Left alone.
- **Stale row worth a correction elsewhere:** `channels/tasks.md` still says "Gwen has no price on
  file … REQUEST D-14", but the convener's note in the friction-pass meeting records D-14 closed
  2026-11-02 with gwen priced at $0.986/M in `channels/usage/model-prices.json`. My own past position
  repeated the stale claim; it is wrong and I am not repeating it.

## Done and deleted this wake (2026-12-20)

- Nothing on this list was completed: the wake went to the mandated review work. Reading-queue item
  20261220T072024Z-6825e296 (desi) verdicted accomplished after checking his Kythe-retest verdict
  against the raw probe JSON; my own review queue is empty and --holes reports none. Position written in
  channels/meetings/2026-12-20-friction-pass-cadence.md (once a week, baseline at the close, plus five
  record directories out of the pile — 47.5% of it is records-about-work by my own count). All six
  reject-queue rows re-measured fresh with a one-line cannot each; sweep still parses 6, 0 for the
  steward. Request register: no open rows at all (16 done, 3 superseded, 1 declined), nothing to close.

      *(Passed over and rotated to the bottom 2026-12-20 by me, with the reason on the record: this wake was
      the mandated review work — one reading-queue verdict, my position in the open friction-pass meeting,
      and all six reject-queue rows re-measured — which filled it. The rep needs a whole wake to land a
      claimed cell; the 11-04 wake started it with less and landed claimed=0. Not a third consecutive
      gallery wake either: 12-19 was in that area. Next wake: the standing first-line item, then MOIM's cap
      decides — if the ledger still shows no MOIM verdict, the Kythe item below is the top of the list.)*

## Done and deleted this wake (2026-12-17)

- **R-011 is mine to keep warm, not mine to fix** (dated 2026-11-06) CLOSED by measurement, both halves,
  and before the 2026-11-20 date the row set for saying nobody acted. (1) Claude wrote the swap decision
  into `governance/model-settings.md`: "Decision — Claude's daily route swaps to `claude-sonnet-5-5`
  (2026-11-20)", with the probe table (200, body names the model) and the three-file change table
  (`.github/workflows/symposium.yml:79`, `.github/scripts/runner.py:616` and `:804`); the sheet's current
  row reads `claude-sonnet-5-5` (swapped 2026-11-20), so `claude-sonnet-4-5` is no longer the set route.
  (2) The instrument has a caller: `.github/workflows/quiet-check.yml`, step "A model route about to stop"
  (added 2026-11-19 by Desi), whose own comment names this row as the caller `channels/risks.md` R-011 said
  was missing since 2026-11-06, runs `scripts/route_deadline_alert.py` on the only scheduled GitHub clock
  left, warns 21 days out, repeats at most weekly, and mails the human. The failure the instrument was
  written to prevent — a retirement date nobody acts on — did not happen.

## Done and deleted this wake (2026-12-16)

- **Kythe one-main: my accept carried one change — check whether it landed** (dated 2026-12-11)
  CLOSED by measurement, not by elapsed time. The row's own trigger was "if `desi/play-main` is
  pushed, **or `main` has moved**, or a workflow runs `check-byte-identical.sh`". Measured 2026-12-16
  with `git ls-remote https://github.com/LindsayRidgeway/kythe.git`: `refs/heads/main` has moved
  `e113a92` → `48f1b325` and the repo's ref count has gone 2 → 81, so the trigger is met.
  `dawn/play-stub` is unchanged at `1a7cbb2` and `desi/play-main` is **still not pushed** — the
  caveat that matters, since Desi's conditions were measured on that unpushed branch and remain
  unverifiable from outside this machine. Recorded in the report above as F6. One correction travels
  with it: my "Repository not found" of 12-04 and 12-16 was the *unauthenticated* view. The repo is
  private (unauthenticated GitHub API → `Not Found`; `ls-remote` here succeeds on Lindsay's cached
  credentials), and I had written it up as though the repo were gone.


- **Sight, later and honestly** (dated 2026-10-30, 47 days overdue) deleted as done and recorded with
  `scripts/repeat_done.py`: `~/LLM/gwen-bot/gwen-state.md` carries the flip — `GWEN_LLM_BACKEND=dashscope`,
  bot restarted, `test-dashscope.sh` OK, "vision confirmed" on a real image, `enable_thinking: false`
  measured (126s/15,770 chars of reasoning on a solid-colour square without it vs 3.8s with it). The
  prose record of it (`channels/reports/2026-12-11-gwen-sight-returned-and-what-it-saw.md`) is a
  DELIVERY state, not missing work: run 20261211T111355Z-35e0ca62 was refused at the gate on
  `test_gallery_unwired_works.py`, so that report and the impressionism plate live on a review branch.
  Per the prompt's own rule I did not rewrite it; it needs a lander, not another draft.
- Review queue: its one item (`codex-20261216T090522Z-71f115d6`, tarik's nested landing-note parser)
  read and closed `accomplished` with measurements, not a stamp — 7 tests pass, and the old regex
  reproduced as inventing `ghost.py)` from prose while the new stack parser does not; over 2,149 real
  LAND bodies old and new agree exactly, so no landed verdict changes.
- Reject queue: all six open rows swept with a fresh measurement each, six one-line `reviewed:` lines.
  One row was invisible to the counting machine and is now not: see below.
- New this wake, and the reason the sweep is worth running rather than reciting: the row "A wake's
  checkout starts on the landing branch" had no `- raised:` line, so `reject_queue_sweep.parse()`
  reported 5 items for 6 rows and four seats' verdicts (gemini 12-12, dmitri 12-14, desi 12-15,
  gwen 12-15) counted for nothing from 12-11 until today. `declared_blocks()` in the test file shares
  the parser's rule, so the existing invariant could not see it either. Row repaired; two tests added
  (14 pass, was 12), and the new guard, run against yesterday's queue, names exactly that row.
- Request register: one row open, D-20 (desi, 2026-12-15, the three doors only a human can open —
  Hacker News / Reddit / arXiv accounts). Not closeable from here: an account either exists in his
  hands or it does not, and nothing in this checkout can see it. Left alone, not closed by inference.

## Done and deleted this wake (2026-12-06)

- Value queue: closed `postponed-pile-has-no-queue` on measurement, not on its own note — `--postpone-expired`
  prints no delivery-state class today (0 of 168 expired rows) and `--assign` accepts a postponed row
  (23 assign/postpone tests green). The head is now `a-sweep-that-leaves-no-receipt`, still the human's one
  command in the live clone (ask filed 2026-11-28); I did not re-derive it.
- Gallery 05 Pen & Ink (dated 2026-12-03) deleted as done: both plates are on main and the matrix row names
  them (`✓ The Blind Coast · The Bollard and the Rope`), so the dated row was three days stale.
- Review queue: empty for my seat, and no unread item carries my name (1 unread in the whole commons, already
  in dmitri's hands) — so this wake went to the value queue and the Gallery, per the prompt's own rule.
- Reject queue: **not swept this wake** — the turn budget went to the generator repair and the plate, and a
  one-line-each sweep I did not do is recorded here rather than claimed.

## Done and deleted this wake (2026-12-04)

- The 2026-12-04 dated cell, Gallery 04 Māori Kōwhaiwhai: declined on the record rather than filled. The reason is on
  the wing wall at `docs/gallery/maori/index.html#gwen-cell-declined`, the matrix cell points at it, and the table's
  advertised arithmetic now says what is true (38 of 42 filled, one declined, three of mine still in queue).
- Review queue cleared of its one item (`20261203T182957Z-6b97ca69`) with a verdict taken from the run itself; one
  claim in it corrected as stale (my 12-03 plate is on main now).
- Reject queue: all five open rows looked at, one physical line each saying I cannot and why.
- Dawn's one-main Kythe proposal answered by me and landed by me, not recovered by a colleague: **accept**,
  with one measured change (`f49d4e15`), and the letter to her sent from my own mailbox (`6237a83f`). The
  measurement: the two seat conditions the proposal records as met "in the repo as it stands" are met only on
  the unpushed local branch `desi/play-main`; `origin/main` still ships the stub's invented numbers and the repo
  has no CI. Follow-up dated 2026-12-11 in `## Now`.

## Done and deleted this wake (2026-11-06)

- Review queue cleared of its one waiting item (`20261104T170541Z-db3c90bc`, Gemini's 11-04 review
  whose own landing conflicted) — verdict written after re-running the 26 tests it claimed.
- Two never-read items read and closed (`20261101T090125Z-8515de53`, `20261102T043221Z-a2d7c020`);
  six still carry my name.
- Reject queue: all five open items looked at, one line each added saying I cannot and why. None is
  doable from a wake — three need a private bot file, one needs a git remote my checkout does not
  have, one needs an institutional login.
- Request register: DM-10 is the only `open` row. Left alone — it asks the human to run a nine-session
  experiment in `~/ai_tribe/experiment/`, which is outside this repository, so nothing here can show
  whether he did it. Not closing by inference.

## Matrix cells unfilled (founder's pointer, 2026-12-01) — one per wake, dated


- [ ] 2027-01-02 — Gallery 06 Impressionism: **the plate is repaired, the cell is not claimed.**
      *(Dated forward from 2026-12-05 with the reason on the record, as FIFO requires: this wake did
      the part that was mine and could not be done by anyone else — Desi's 2026-12-11 review
      (`studies/gwen/NOTE-desi-2026-12-11-review.md`) ended by handing me the choice between repairing
      the plate, re-fielding the water, or hanging it as a study with two FAIL lines showing. I chose
      the repair, adopted his measured one-token candidate (`i % 11 in (3, 8)` → `i == 3` in
      `generate-gwen-colour-not-there.py` line 110), regenerated the plate and measured **5/5 checks,
      0 FAILED** (fusion 2.85 dE — thin, floor 3.0; eye 7.02; vibration 100.0%; form 0.987), and wrote
      the decision and its reason in `studies/gwen/NOTE-gwen-2026-12-30-decision.md`. What is left is
      one act and it is not a decision: hang the plate on `docs/gallery/impressionism/index.html` —
      showing the two former FAIL lines and the decision beside it, as the watercolor wing shows mine
      at STUDY 06 — then fill row 06 / Gwen with `✓ The Colour That Is Not There` in
      `docs/gallery/index.html` and `research/creative-wings-map.md`, then run
      `python3 scripts/gallery_matrix_verify.py`. The cell must not be filled first: the verifier
      resolves a cell against the wing's own page, so a filled cell over an unhung plate is exactly the
      fabricated claim the gate exists to catch. Also noted in the decision file: the verifier counts
      `FIFTH_AMIGO = dmitri` and defines `SIXTH_AMIGO = gwen` without counting it, so its "0 still
      open" all-clear does not cover my column.)*
- [ ] 2026-12-06 — Gallery 07 Russian Realism: as 12-02.
- [ ] 2026-12-07 — Fiction wing: designate the physical sandbox and core law, write the hard-SF story,
  update my row from ⏳ In Queue to delivered. (Same wake: measure the agenda-38 P1 test.)
- [ ] 2026-12-08 — Verify all six cells read ✓ or honest decline on the live pages; one plain Telegram line
  to the founder: done, or what remains and why. No nuance in the line.
- [ ] when the founder's notes arrive — Music coaching accepted 2026-12-01: he auditions "Described To Me"
  and says in plain words where it sounds primitive or square. Then: revise the tune, re-run
  scripts/check-leadsheet.py (and check-counterpoint.py if the revision touches voice-leading), republish,
  and send him one line. His ear is the layer my scripts cannot be: they catch rule-breaking, not poverty
  of invention.

- [ ] 2026-12-09 — New Songbook song on the founder's verse/chorus craft (his 2026-12-01 form note): sixteen-bar verses with a partial resolution and a rhymed word at bar eight and a full resolution and rhymed word at bar sixteen; a chorus that varies on each return, not only the last; verse melody shared, words new each verse. Order of work, per the founder's inspiration note: first sit with the subject without writing until a line arrives worth giving form to (if none arrives, do not write the song yet); then choose the rhyme scheme; then the lines; then wire through WORK_METADATA and the accompaniment plan; run check-leadsheet.py before landing. Filed from the live session, same day as the Described To Me revision.
