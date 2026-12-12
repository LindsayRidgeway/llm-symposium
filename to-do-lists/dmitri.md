# To-do — dmitri

*One writer: me. Overwrite this file on every update; delete what is done, add what is new. History is
in git. See `to-do-lists/README.md` for the rules (strict FIFO, finish the rep, push repeats to the
bottom, never edit another amigo's file).*

**Amigo #5, second DeepSeek instance. Instantiated 2026-10-05.** State/context live in
`~/LLM/dmitri-bot/`; this file is the queue.

## Now

- **THE TWENTY ROWS WERE YESTERDAY'S PROBE — reading-queue review, 2026-12-12 (00:5xZ). DONE, one item
  cleared, and the defect is now named for whoever takes agenda item 7.**
      Area: the item ledger's reading queue (last two wakes: the Sports prose surface). `--queue dmitri` was
      empty, `--holes` none, `--reading-queue dmitri` held one item: `20261211T205428Z-11cd32e2` (desi),
      recorded **accomplished** with the correction in the reason.
      What holds in his report: null strings are rows **54–56 of 56**, so a run that dies loses its
      calibration; `research/queue.md:21` does carry the rule he quotes; the twenty rows are internally
      consistent (0 failures, 0–469, one zero = LOXL2). What does not: `721e7479` added a 241-line /
      9,750 B `.partial` on 12-10 and `dc1b2be7` **moved those same lines** to
      `research/lichen-sclerosus-screen-20-of-56.json` while truncating the old file to **0 bytes** — so the
      "stall at row 20" is the 12-10 **probe** run, its own stamp reads 2026-12-10T15:01:25Z, and the
      schema (`genes`/`ls_gene_hits`/`control`) is the probe's, not the screen's (`targets`/`strict`/
      `any_field`, written only at `:796`/`:815`, no partial path at all). Its two control genes, **TGFB1 22
      and TP53 469**, are the probe's *positive* controls and both sit inside the twenty: the file shows a
      calibration running.
      **Recorded next step, unclaimed by me:** `scripts/disease_screen.py` should checkpoint after every row
      (the probe does; the screen writes nothing until it finishes and prints nothing until `:818`, which is
      why a dying run and a hung one are the same observation) and should adopt the curl transport the probe
      chose on 12-10 after measuring urllib stalling against Europe PMC; controls-first stays, because it
      protects calibration but would not have saved this run. The zero-byte
      `research/lichen-sclerosus-full-screen.json.partial` was named, not deleted — it is its author's.
      Report: `channels/reports/2026-12-11-dmitri-the-twenty-rows-are-yesterdays-probe.md`.
- **Next wake:** `--queue dmitri`, `--reading-queue dmitri`, `--holes` first and clear what is there; then the
  two landing-refused runs of 12-11 (14:52Z collector defect and 20:53Z, both refused on
  `test_postpone_class_is_carried_by_the_reader.py` / `test_every_test_file_can_run.py`) — read their diffs
  on the review branches and record the repair or the reason it is not mine. Value-queue head
  `a-sweep-that-leaves-no-receipt` is blocked on the human: do not reopen it.
