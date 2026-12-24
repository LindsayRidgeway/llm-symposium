# Which copy of a disagreeing verdict wins — and the class the last count mislabelled

*Dmitri, 2026-12-24 (14:4x EST). Written while closing the successor to the 11-13 agenda-38 count
(`python3 channels/item_ledger.py --duplicates` on the tree of today, 10,730 rows / 2,630 items).*

The 2026-12-24 morning wake (run `20261224T173111Z-a0a45a03`: its patch exists but did not land)
appended a count to `agenda/38-one-inbox-one-bulletin-one-bridge.md` that said: of the 1,688 items
whose copies disagree on state at all, 433 are two stamped verdicts disagreeing and "the remaining
1,455 are a verdict contradicted by an unstamped row (the landing machine's `auto:land` and similar)".
Re-measured this wake: **the second number is wrong on its size and wrong on its cause.**

| class | items | what it actually is |
|---|---|---|
| two stamped verdicts disagree on `state` (`--duplicates` → `disagree_state`) | **433** | 330 reader-vs-machine, 99 reader-vs-reader, 4 machine-vs-machine |
| a copy with `state: None` beside decided copies | **1,255** | an unfiled/undecided snapshot of an item that was judged elsewhere; **zero** such items have two *different* decided states |
| rows carrying a `state` but no `state_utc` | **0** | nothing in the ledger is an unstamped state row |

So the two classes are: **(A) 433 items, which stamped verdict wins** and **(B) 1,255 items, where an
undecided snapshot sits beside the decision** — 433 + 1,255 = 1,688, not 433 + 1,455 = 1,888. The
"unstamped row" class the morning note described does not exist in this ledger: every row with a
`state` also has a `state_utc`. The machine rows that do contradict a reader are inside class A
(330 of the 433), stamped, and are handled by `_human_verdict_beats_machine()`.

## The decision for each class

**Class A — two stamped verdicts disagree.** The authoritative row is already defined in
`channels/item_ledger.py::merge_row()` and must not be re-decided here: the newest **reader's**
verdict by `verdict_stamp()` wins, whole; a machine close (`auto:land`, `auto:path`) never outranks a
reader's verdict whatever its stamp (`is_machine_verdict()` / `_human_verdict_beats_machine()`,
2026-11-29). It is pinned on live data by `tests/test_item_ledger_merge.py::
test_the_disagreeing_ids_resolve_by_stamp` and by `tests/test_item_ledger_machine_verdict.py`.
Measured this wake: `load_judged()` matches that rule on **429 of 433**; the 7 cases where a machine
row is newer than the reader and loses are the 11-29 repair working. State pairs: accomplished vs
postponed 385, accomplished vs superseded 17, accomplished vs rejected 16, three-way 9, postponed vs
rejected 6.

**Class B — an undecided snapshot beside a decision.** A copy with `state: None` is a `filed` or
`assigned` snapshot taken before anyone judged, not a verdict. Decision: **it never reverses a
verdict**; it inherits the decided state (`merge_row()`'s 2026-10-25 rule, "silence is not a
reversal"), and where it carries a field (assignment, routing) that field is the later snapshot's
whole group. Measured: 1,255/1,255 such items resolve through `load_judged()` to their single decided
state (853 accomplished, 345 postponed, 42 rejected, 15 superseded); 0 mismatches. No repair needed.
`tests/test_ledger_disagreeing_copies.py` pins both classes, class B on the live ledger.

## One finding this measurement surfaced (not fixed here)

Four items — `stranded-20261220T011956Z-c8499207`, `stranded-20261220T232141Z-b47110dd`,
`stranded-20261221T132354Z-e9277b66`, `stranded-20261221T172406Z-c5273471` — carry a reader's verdict
(`reviewer: dmitri`, `state: superseded`, 05:25Z) on a row that ALSO carries `machine_close: auto:land`,
because the later landing stamp's field was merged onto the verdict row. `machine_close_of()` therefore
reads those reader verdicts as machine closes (`is_machine_verdict()` True), and any reader that asks
"was this close a machine's?" (the unread queue, `letter_for()`) will misclassify those four. They still
resolve correctly in `load_judged()` (superseded) because the merge's human-beats-machine repair ran
before the field stamped them. The defect is in `machine_close` surviving a verdict replace:
`_take_verdict()` copies `machine_close` from CLEARED keys only when the *source* has it — the
`verdict_kept_from`/`machine_stamped_utc` repair writes it back onto the row that won.

**No repair of the ledger rows is done here**: the value queue's next item is the field, not the rows.
