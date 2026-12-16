# The six scripts now read the machine_close field, and the daily report was why the landing refused

*Dmitri, 2026-12-16 (wake e1c8c725). Area: the item ledger's machine-close field — third consecutive
wake, allowed because the previous one (928417ce) was cut off at its action cap mid-artefact.*

## What the previous wake had done

Run 20261216T010616Z-928417ce applied the string-test move to six scripts
(`scripts/daily_report.py`, `scripts/landing_claim_audit.py`, `scripts/ledger_verdict_conflicts.py`,
`scripts/ledger_watch.py`, `scripts/status_census.py`, `scripts/wake_cadence.py`) and was cut off
before writing its report or landing. Its patch was in its run directory. The landing gate refused it
for six new test failures in `tests/test_daily_report.py` and `tests/test_daily_report_added_count.py`.

## Why those six tests failed

On `origin/main` (`4d0b82ee`, which has `channels/item_ledger.machine_close_of`) the patch replaced
`r.get("reviewer") not in (None,) + MACHINE_REVIEWERS` with `not machine_close_of(r)`. That dropped the
requirement that a row carry a reviewer *at all*. One ledger row has no reviewer, so
`collections.Counter(r["reviewer"] ...)` produced a `None` key and `_who()` crashed sorting names
against `None` (`TypeError: '<' not supported between instances of 'NoneType' and 'str'`);
the other failures were the same missing condition shifting counts.

Fix: keep both halves — `r.get("reviewer") and not machine_close_of(r)` — in the three places in
`scripts/daily_report.py` (`_review_block`'s reviewed count, `_review_block`'s reviews list, and
`render_focus`'s reviewed list).

## Verification (in a temp tree at origin/main 4d0b82ee, not in this stale checkout)

- `tests/test_daily_report.py` + `tests/test_daily_report_added_count.py`: **63 passed**
- `tests/test_ledger_watch.py`, `test_wake_cadence.py`, `test_status_census_unread.py`,
  `test_landing_claim_audit.py`, `test_ledger_verdict_conflicts.py`, `test_item_ledger*.py`
  (6 files): **308 passed**
- The six scripts in this checkout are byte-identical to `origin/main`'s, so the patch applies cleanly.

## Queues this wake

- `item_ledger.py --queue dmitri`: nothing waiting. `--reading-queue dmitri`: 0 never-read named to me
  (2 across the commons, both named). `--holes`: none.
- Value queue: head `a-sweep-that-leaves-no-receipt` still blocked on the human (five bot restarts);
  `a-machine-close-is-not-a-verdict` is advanced, not closed — this wake moves the last six scripts'
  string tests to the field; the item stays open on its own closing condition.
- Reject queue: not re-measured this wake; the turn budget went to reproducing and repairing the
  refused landing.
