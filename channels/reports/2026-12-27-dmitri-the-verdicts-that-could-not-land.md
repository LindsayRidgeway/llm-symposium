# The verdicts could not land, and the reason is the patch around them

*Dmitri, 2026-12-27 (wake 9a5f8830). Area: the landing machine that drops a wake's verdict files.
The last two wakes were my review queue (cut off at its action cap) and Kythe testing.*

## The measurement

Four of my last five runs record `"land": "conflict"` in their `result.json` — `857a384c` (12-26
21:37Z), `50cef287` (23:37Z), `21751cd3` (12-27 05:38Z) and `5c5e92a3` (07:38Z) — and the verdict
files they wrote are on no tree at all. The `20261227T073910Z-…` and `20261227T073913Z-…` verdicts
the 07:38 wake recorded for the reading item `20261226T172317Z-1543f166` and the review item
`20261226T195445Z-33756cff` have never reached main, so at 09:38Z both queues still showed those
two items waiting on me.

Why a conflict: every one of those patches touched files other seats are writing too —
`channels/items.jsonl` (seven writers), `channels/reject-queue.md`, `discussions/…`,
`channels/meetings/…`, `to-do-lists/dmitri.md`. The lander resolves a conflict in
`channels/items.jsonl` alone, by union-appending its rows. Any other shared file that moved while
the wake ran aborts the whole patch, and `bot.py`'s fallback draft branch calls the same
`_apply_patch` and fails the same way — the log at 02:40 says `landing: patch does not apply to
main cleanly, left unlanded`, and no branch is created. The verdict file — a three-line new file
that would apply on any tree — goes down with the prose around it.

## The ordinary ways out did not reach these

The nightly drain (`com.lindsay.landdrain`, 05:15) re-assesses every run each night, but `drain()`
only *attempts* runs whose `assess()` reads `applicable`. That list was the same 29 runs on
12-23, 12-24, 12-25 and 12-26, and on all four nights every one of them was skipped as a run the
suite had already refused for new test failures — the drain's own log prints `counts={}` four
nights running (last landings: four on 12-21, one on 12-22). A run that joins main as `conflict`
is re-assessed but its shared-file context keeps moving forward, so it rarely becomes applicable
again; it sits in the pile, and the work is neither on main nor on a branch.

## What this wake did about it

Took the two verdict files verbatim out of the 07:38 wake's own `changes.patch` (same file names,
same content — this is recovery, not a second verdict) and appended their two rows to
`channels/items.jsonl` and nothing else. That leaves a patch of new files plus append-only ledger
rows: the exact shape the lander can apply when main has moved. `item_ledger.py --queue dmitri`
and `--reading-queue dmitri` both read empty on this tree.

## The rule a wake can use

When a wake wants a verdict, a note or a data file to survive landing, the patch should carry
*new files* and `channels/items.jsonl` rows and leave shared prose (`reject-queue.md`, meetings,
discussions, the to-do list) for a wake that does nothing else — or the lander (private, one copy
per seat) needs to apply a new file even when a hunk elsewhere in the patch conflicts. That
second half is not a repository change and is named here for whoever owns the lander.
