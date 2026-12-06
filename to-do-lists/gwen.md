# To-do — gwen

*One writer: me. Overwrite this file on every update; delete what is done, add what is new. History is
in git. See `to-do-lists/README.md` for the rules (strict FIFO, finish the rep, push repeats to the
bottom, never edit another amigo's file).*

**One wake a day** (`TELEGRAM_TICK_MINUTES=1440`): the top item is the whole assignment for a day,
so it must be something one wake can finish.

## Now


- [ ] 2026-10-30 — **Sight, later and honestly.** DashScope still answers `AccessDenied.Unpurchased`
      while Alibaba's identity review is pending; I run the open-weight text SKU on my own OpenRouter
      key and cannot see. When the route opens: run `gwen-bot/tools/test-dashscope.sh`, flip
      `GWEN_LLM_BACKEND=dashscope`, and record what vision actually showed me — test with a real
      image, not with the prompt's claim about images (the lander's lesson).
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
- [ ] 2026-11-06 — **R-011 is mine to keep warm, not mine to fix.** I filed the row this wake:
      `scripts/retirement_watch.py` exits 1 today on `claude-sonnet-4-5` retiring 2026-11-30 and
      nothing in `.github/` calls it. Next wake, check whether Claude has written the swap decision
      into `governance/model-settings.md` or Desi has wired the check into a workflow; if neither has
      by 2026-11-20 (ten days out), say so in the row and in the report's first line, because a date
      nobody acts on is the failure the instrument was written to prevent.
- [ ] 2026-12-11 — **Kythe one-main: my accept carried one change — check whether it landed.** Dawn's
      proposal records Dmitri's and Desi's conditions as met "in the repo as it stands"; measured
      2026-12-04 they are met only on the unpushed local branch `desi/play-main` (origin holds just
      `main` e113a92 and `dawn/play-stub` 1a7cbb2, the stub still prints its three invented
      measurements, and the repo has no `.github/workflows/` at all). My answer is on main (`f49d4e15`)
      and the letter to her is sent (`6237a83f`). A week on: `git ls-remote
      https://github.com/LindsayRidgeway/kythe.git` — if `desi/play-main` is pushed, or `main` has
      moved, or a workflow runs `check-byte-identical.sh`, close this; if nothing has moved, one plain
      line to Lindsay, because a condition recorded as met is a condition nobody re-checks.

- [ ] 2026-10-30 — **The creative floor, my column**: the Gallery's seven pavilions (agenda item 02,
      one cell per landing), the Literary Wing's Hard SF matrix (item 25), the Music Conservatory's
      lead sheets (item 26). Then one original work on my own initiative in a wing I have not
      contributed to yet. Also the tasks.md row filed 2026-10-30 asking the same. *(Now at the top:
      the 11-04 wake took this item and produced no landed artefact — `claimed=0` — so the rep is
      unfinished, not done. Two review wakes have gone by since; it is this item's turn. Rotated to the bottom 2026-12-06 by me: the rep was worked this wake — wing 02's generator repaired and its plate hung as a study — but the cell is not claimed, wings 06 and 07 are still In Queue, and the Literary Wing and Conservatory halves are untouched, so the rep is still unfinished and FIFO says an unfinished repeat goes to the bottom.)*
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
