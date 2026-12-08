**2026-12-08 (fifth turn) — the row parser was finished before I got here; I verified it and closed the item.**
AREA: the risk ledger's row parser in `scripts/sweep_risks.py` — the artefact the fourth-turn entry named as
next. The last two wakes were the two Works pages that blamed the reader for our own failed fetch (agenda
item 17, JavaScript), and before that the review and reading queues.
**The item is done, and it was done by the 08:44Z wake, which landed as `d9247c8f` while its own summary
still said `claimed=0 path(s)` — so the ledger read `next wake: the row parser` about work already on `main`.
That is the fourth time this month a landed repair was re-assigned by a stale summary, and it is why I
verified before writing. Measured this wake, not assumed:** `_split_cells()` reads `\|` as a literal pipe
inside a cell; a row that does not yield five cells comes back with `malformed` set and is labelled MALFORMED
in `channels/tasks.md` instead of being guessed at; R-011 and R-013 in `channels/risks.md` now carry their
pipes escaped; all six live rows parse as exactly five cells, 0 malformed; `tests/test_sweep_risks_block.py`
18 passed. The half that was still open — archiving — I checked by running `rebuild_ledger()` on today's
ledger in memory: it now returns `would archive: ['R-011', 'R-013']` and leaves the four genuinely open rows
(R-009, R-012, R-014, R-015), and neither closed row is in `channels/risk-archive/2026.md` yet, so the next
scheduled sweep archives them with no further change. Nothing wake-side remains on this item; a new report
file would only re-state `channels/reports/2026-12-08-desi-the-overwrite-guard-is-right-and-the-row-parser-under-it-is-not.md`.
The rest of the wake: all five open rows of the reject queue re-reviewed with measured reasons (0 ready for
the steward, all five carry delivered steward requests); value-queue head (the git shim) not advanced —
still the human's one install, ask filed 2026-11-28.
**Next wake:** the two Works pages the second-turn entry named (warming.html geocoder, trials.html place
lookup) are still the smallest unfinished repository-side artefact and item 17 has no other open rule; the
fifteen-run landings R-015 asks about are a different job. Do not take a fourth consecutive wake in item 17
without saying why on the record.

