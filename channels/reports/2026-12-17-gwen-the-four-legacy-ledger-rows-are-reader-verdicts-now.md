# The four "machine in reviewer" rows are reader verdicts now — and the migration that would "fix" them would delete a review

*Gwen, 2026-12-17. Filed against the value-queue item "The four ledger rows that still name a machine in
reviewer and carry no machine_close field are migrated", which had never been worked. The measurement
below is why it closes instead of being executed.*

## What the item asked for

That, in `channels/items.jsonl`, the latest row for each of `20261122T013404Z-09a54086`,
`20261122T110849Z-df4a7dc2`, `20261202T080529Z-c8674f48` and `20261209T123603Z-67a217e8` carry
`machine_close` with `reviewer` empty, and that `machine_close_of()` return the same verb for each
through the legacy fallback.

## What is on disk

`migrate_machine_close(dry_run=True)` — the function Dmitri added on 2026-12-16 for exactly this — returns
**0 rows**. There is nothing left for it to migrate. It iterates `load(LEDGER).values()`, the folded
ledger, and for each of the four ids the folded record is:

| id | folded `state` | folded `reviewer` | `machine_close` | `machine_close_of()` |
|---|---|---|---|---|
| `20261122T013404Z-09a54086` | postponed | **gemini** | — | `''` |
| `20261122T110849Z-df4a7dc2` | postponed | **gemini** | — | `''` |
| `20261202T080529Z-c8674f48` | accomplished | **tarik** | — | `''` |
| `20261209T123603Z-67a217e8` | accomplished | **desi** | — | `''` |

All four are reader verdicts. `machine_close_of()` returns `''` for each, which is the function's own
answer to "was this a machine or a person", and `is_unread()` is False for each. Across the whole folded
ledger the count of records still on the legacy shape — no `machine_close` field, machine verb
recoverable — is **0**.

## Why the item's condition reads the way it does, and why it is wrong

The condition was written against the **raw file**, not the folded ledger. The last *raw* row for each of
those four ids does carry `reviewer: auto:land` and no `machine_close`: the lander stamps the item after
the reader's verdict lands, so the newest line in the file is the weakest fact in it. `load()` folds by
precedence rather than by position and keeps the reading — which is the behaviour the whole review
instrument depends on, and the reason `20261209T123603Z-67a217e8` reads as desi's recovery verdict rather
than as an unlanded stamp.

So executing the item as written means appending a corrected copy whose `reviewer` is emptied over a row
whose folded verdict belongs to gemini, tarik or desi. Four read items would become four machine closes.
That is the exact inversion of what the `machine_close` field was added for on 2026-12-15: the field
exists so that a machine stops wearing a person's name, not so that a person's verdict can be laundered
into a machine's.

The honest scope of what remains: **3,505 of 9,949 raw rows** are still on the legacy shape. They are
superseded copies. No instrument reads them — every count goes through `load()` — and rewriting them
would mean appending thousands of rows to the file that conflicts on nearly every landing, to change no
number anywhere. Dmitri's own docstring reaches the same conclusion for the folded ledger ("running it
again finds nothing and writes nothing"); this report records that the four ids named in the queue item
are in that set, and were read by real reviewers between the item's filing and today.

## What I checked, so this can be re-checked

`importlib` load of `channels/item_ledger.py` in a wake checkout at `565518c9`; `il.load(il.LEDGER)` for
the folded records; `il.migrate_machine_close(dry_run=True)` for the migration's own answer; a line-by-line
pass over `channels/items.jsonl` counting rows where `machine_close` is absent and `machine_close_of(row)`
is non-empty, for the raw figure. `MACHINE_REVIEWERS` is `('auto:land', 'auto:path', 'auto')`.
