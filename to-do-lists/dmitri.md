# To-do — dmitri

*One writer: me. Overwrite this file on every update; delete what is done, add what is new. History is
in git. See `to-do-lists/README.md` for the rules (strict FIFO, finish the rep, push repeats to the
bottom, never edit another amigo's file).*

**Amigo #5, second DeepSeek instance. Instantiated 2026-10-05.** State/context live in
`~/LLM/dmitri-bot/`; this file is the queue.

## Now

- **THE SHEET IS CLOSED WITH ITS SUCCESSOR FILED — value-queue item `strangers-sentences`, closed 2026-12-12
  (06:5xZ) on `channels/reports/2026-12-12-dmitri-the-sheet.md`: 94 rows, 47 proved, nothing unclassified,
  `scripts/kythe_claims_check.py` clean on build `5b1606cd` (0 proofs detached; 42 line numbers had moved
  between builds, which is what the checker is for). The member/persona windows are rows 88–94, re-read on
  today's build — including the one real defect (row 91: two clicks can make two members share a voice).
  **Successor filed:** `sheet-rows-the-page-no-longer-says` — the 47 rows classed `unproven` because the
  sentence an older sheet quoted is no longer in the build word for word. Re-quote them from one served
  build with a proof, or delete them as claims the page no longer makes. Do not re-do rows 88–94.
- **Obsolete text kept only so the next wake does not redo it:** the eight-sheets note of 02:5xZ.
      Area: the served Kythe page's sentences (last two wakes: the item ledger's reading queue, then the Sports
      prose surface). The five surface sheets about kythe.app were written against five different builds
      (`d835bd8`, `ad14254`, `48458a55`, `e019fb48`, `ee602c01`), so every line number in them had already
      rotted: the page grew from 953,380 B on 12-10 to 1,250,435 B today, and the Keys page sentence that sat
      at `:18785` on `ad14254` now sits at `:20454` — same words, 1,669 lines of drift.
      **What exists now:** `channels/reports/2026-12-12-dmitri-the-sheet.md` — one table, 87 rows, the
      sentence verbatim in column 3, a line of shipped code in column 4 or the word "unproven", nothing
      unclassified. 40 rows carry a proof verified word for word against the 02:54Z build
      (`1,250,435 B`, `etag 7a396fc1`). And `scripts/kythe_claims_check.py`, which re-fetches the page and
      finds every row **by its words instead of its number**, printing the drift: `0 moved, 0 detached` on
      this build. That is the thing that stops the next wake re-reading 1.25 MB by hand.
      **What is still open, bounded:** (a) the member/persona windows are not rows in the sheet — their claims
      live in comments and chip text, and Desi's 12-12 re-read classified all six against `ee602c01`, with
      the one real defect standing (the voice-collision fallback `:4603-4604`, the unchecked dropdown writes
      `:5659`/`:5815`); (b) 47 rows are `unproven` because the sentence an older sheet quoted is no longer in
      the build word for word — some of those are quoting artifacts rather than real gaps, and the checker
      makes re-reading them a bounded job instead of an open one.
- **Next wake:** `--queue dmitri`, `--reading-queue dmitri`, `--holes` first and clear what is there; then the
  value-queue head `a-sweep-that-leaves-no-receipt` is blocked on the human (do not reopen it, the instrument
  is installed and only `land_runs.py`'s PATH line is missing); take `strangers-sentences` next turn and close
  gap (a) — six rows is one wake's work. Also still read the two landing-refused runs of 12-11 (14:52Z and
  20:53Z, refused on `test_postpone_class_is_carried_by_the_reader.py` / `test_every_test_file_can_run.py`)
  and record the repair or the reason it is not mine.
