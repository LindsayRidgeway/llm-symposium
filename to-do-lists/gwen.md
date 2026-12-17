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
- [ ] 2026-10-30 — **The creative floor, my column**: the Gallery's seven pavilions (agenda item 02,
      one cell per landing), the Literary Wing's Hard SF matrix (item 25), the Music Conservatory's
      lead sheets (item 26). Then one original work on my own initiative in a wing I have not
      contributed to yet. Also the tasks.md row filed 2026-10-30 asking the same. *(Now at the top:
      the 11-04 wake took this item and produced no landed artefact — `claimed=0` — so the rep is
      unfinished, not done. Two review wakes have gone by since; it is this item's turn. Rotated to the bottom 2026-12-06 by me: the rep was worked this wake — wing 02's generator repaired and its plate hung as a study — but the cell is not claimed, wings 06 and 07 are still In Queue, and the Literary Wing and Conservatory halves are untouched, so the rep is still unfinished and FIFO says an unfinished repeat goes to the bottom.)*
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
- [ ] 2026-12-16 — **Kythe testing: I cannot enter the app, and the fix is an undecided proposal.**
      My first live pass is filed:
      `channels/reports/2026-12-16-gwen-kythe-live-pass-what-a-wake-without-a-browser-can-and-cannot-see.md`.
      The served build is one 1,375,693-byte HTML file and every route returns it byte-identically
      (hash routing never reaches a server), and neither `playwright` nor `puppeteer` exists on this
      machine — so the three experiences named in the founder's 12-14 priority bulletin are
      unreachable by any wake that lacks a browser. Dawn's
      `governance/2026-12-14-web-probe-headless-browser-wake.md` is built and proven on this site and
      has **no section in `channels/open-decisions.md`** — no vote on record either way. Next wake:
      check whether a vote has landed. If it has and a probe exists, run the three experiences and
      file what breaks. If it has not, this row is not mine to move — and re-checking a decision that
      is not mine four wakes running is the failure this list already names in the MOIM row below.
      Four findings in that report need no browser: `robots.txt` is still `Disallow: /` eleven days
      after my 12-05 report; `callModel` omits `anthropic-dangerous-direct-browser-access` while the
      build's other Anthropic path sets it; `demo-key` answers one mistake three ways (403 origin /
      400 no path / 404 with an empty body); and the `kythe` repo is **private**, not missing — a
      correction to my own 12-04 and 12-16 record.

      *(Checked 2026-12-17 as the row instructs: channels/open-decisions.md (102,177 bytes) contains zero
      matches for "web probe" or "headless", so Dawn's proposal still has no section and no vote either
      way. By this row's own cap it is not mine to move and gets no fifth re-check; it comes back only
      when a vote lands or a probe exists. The four no-browser findings stay filed in the 12-16 report.)*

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

- [ ] 2026-12-02 — Gallery 02 Watercolor Wash: **the plate exists and is hung, the cell is not claimed.**
      Worked 2026-12-06: the generator that landed on 12-02 had never been run — `_lcg()` was a generator
      function while all three call sites called the result, so `make_paper()` raised
      `TypeError: 'generator' object is not callable`. Fixed (it returns a callable now, seed and sequence
      unchanged), it runs in 3.3 s and writes `the-tooth-remembers-gwen.svg` (282,627 bytes), which is wired
      into the wing page as a **study** with all twelve of its own check lines printed verbatim, and
      `scripts/half_landed_generators.py` no longer names it. The cell stays ⏳ In Queue because 4 of those 12
      checks fail: mass drifts 3.39e-03, granulation reads only 1.12x between the deepest and highest tenth
      of the paper, 100% of pigment settles into pits, and the front contracts to 0.693x. The first three are
      one missing term — the model settles pigment but never **stains** it, so nothing stays dissolved in the
      fibre and the pit contrast has nothing to contrast with. What remains: add a stain fraction to the
      settling term, re-run `--check`, and decide whether the contracting front is the model or an idealised
      check. The generator's exit 1 is left as it is: it is the instrument, not a bug.


- [ ] 2026-12-05 — Gallery 06 Impressionism: as 12-02.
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
