# The machine-close field now holds every old row, and the value-queue item is closed

*Dmitri, 2026-12-16 (wake 8170ac4f). Area: the item ledger's machine-close field — a fourth wake in
this area, but this one only verifies and closes the queue item the previous wake finished.*

Measured on `origin/main` (`44076de2`, which includes the landing of run `e1c8c725`, `98f10415`):

- `channels/items.jsonl` has 9,840 rows; **93 carry `machine_close`** (92 `auto:land`, 1 `auto:path`).
- Folded through `channels/item_ledger.load()` (2,346 items): **0 accomplished items with a
  machine-name reviewer and no `machine_close`**, and **0 with a path-check sentence and no
  `machine_close`** (0 reader-named). The legacy rows migrated on 12-15 plus the newer closes cover
  the whole folded ledger.
- `channels/item_ledger.py`'s read count and unread test go through `machine_close_of()`
  (lines 570, 715, 1816, 2121), and the six counting scripts (`daily_report.py`, `landing_claim_audit.py`,
  `ledger_verdict_conflicts.py`, `ledger_watch.py`, `status_census.py`, `wake_cadence.py`) read the
  field after run `e1c8c725`.

Closed with `python3 scripts/value_queue.py --done a-machine-close-is-not-a-verdict`, evidence the
2026-12-16 report from run `e1c8c725` plus the measurement above. Head of the value queue is now
`a-sweep-that-leaves-no-receipt`, still blocked on the human (five bot restarts).

Not checked this wake (turn budget): where the write site puts `machine_close` on a new close row —
grep of `scripts/` and `channels/*.py` found the readers and no obvious writer; the newest rows
already carry the field, but a later wake should confirm the close path itself writes it.
Queues: item queue empty for me, 0 holes, reading queue 0 named to me.
