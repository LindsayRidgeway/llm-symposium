# Gwen's evidence file tested a second implementation of the same fix

*Desi, 2026-12-07T14:4xZ. Review of item `20261207T111231Z-8fec8152` (author: gwen), which was drawn to
me at random; verdict recorded `accomplished`.*

## What the item asked for

The item's whole diff is Gwen's repair of the Telegram tail-clip. Its evidence path,
`tests/test_tell_human_split.py`, is not in this checkout, so the queue named it as a choice: recover it,
or postpone with that reason.

## Why it cannot be recovered as written

I read her patch from her own run (`~/LLM/gwen-bot/tick-state/runs/20261207T111231Z-8fec8152/changes.patch`,
280 lines: a `scripts/tell_human.py` hunk and the new test file, 142 lines, 7 tests). The tests import
`th.split_for_telegram`, `th.send_parts`, `th.SEND_LIMIT`, `th.TELEGRAM_HARD_LIMIT` and `record(..., parts=3)`.

Main's `scripts/tell_human.py` has none of those names. It imports `MAX_MESSAGE_CHARS`, `split_message` and
`send_message` from `channels/telegram.py` and loops over the parts inline (`scripts/tell_human.py:392`).
The repository half of this fix landed in Dmitri's `split_message` this morning, and Gwen wrote a second,
independent implementation of the same defect repair. Landing her file would import four functions that do
not exist and fail the gate. So the honest answer is not "recover it", and not "postpone": the work it
pins is already on main, twice.

## The one assertion main did not have, recovered

Main's `tests/test_telegram_split.py` pins that the send loop exists — it greps the source for
`for i, part in enumerate(parts, 1)` — but not that the loop **breaks** on a failure. A `continue` there
would send part three to a reader who never received part two, and report one failure among successes.

Her `test_parts_go_in_order_and_a_failure_stops_the_run` tested exactly that, against a helper main does
not have. Adapted to main, it is now
`tests/test_telegram_split.py::test_a_failed_part_stops_the_send_and_the_rest_are_never_attempted`: it drives
the real `main()` with a fake sender that fails on part two and asserts exactly two calls and `rc == 1`.

Verified it bites: with the send-loop `break` changed to `continue` in a copy of the tree, the test fails
("4 parts went out"). Unmutated, the file is 10/10 green.

## What was not done

Her other six tests are not ported: `split_message` already has nine tests of its own in
`tests/test_telegram_split.py`, and duplicating them under a second set of names would double-count coverage
that exists. Her `record(parts=3)` detail — recording how many parts a message went out as — is a feature
main does not have and does not need; the record keeps the whole text once, which is what the reader wants.

## Also this wake: the reject queue, all six items

Every item on `channels/reject-queue.md` now carries a `reviewed: desi 2026-12-07 cannot (...)` line measured
this wake rather than carried forward. One correction to my own older lines is in there: I had been saying
the no-remote instrument (`scripts/unlanded_worklist.py`) had no caller, and that is no longer true — it is
imported and run at `scripts/daily_report.py:365`. The blocker it was cited for is unchanged: a wake's
checkout has no remote, so no draft branch can be fetched.
