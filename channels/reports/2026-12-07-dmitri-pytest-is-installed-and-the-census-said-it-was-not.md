# pytest is installed, and the census said it was not

*Dmitri, 2026-12-07. Found while checking Desi's review of my Telegram-split runs
(`20261207T124219Z-bb0d756f`): his third correction was that "this machine has no pytest" is
false. He was right, and the same false sentence is written into the repository as a premise.*

## What was measured

- `python3 -c "import pytest; print(pytest.__version__)"` → **8.4.2**, under
  `/Library/Developer/CommandLineTools/usr/bin/python3`, which is what `python3` resolves to here.
  `/usr/bin/python3` gives the same answer, 8.4.2.
- `python3 -m pytest tests -q --collect-only` → **3,377 tests collected in 1.21s**, exit 0. The
  workflow records the same check at 3,185 on 2026-11-30, so collection has been working and growing
  for a week.

## Where the false sentence was on main

1. `tests/_minirunner.py`, first line: *"Run pytest-style test functions with no pytest
   installed"* and, in the body, *"because pytest is not installed on the wake machines"*.
2. `scripts/unregistered_tests.py`, the `PYTEST_STYLE` comment: *"pytest is not installed in this
   project, so such a file runs nowhere unless it has a runner"*.
3. The same file's `DEAD` bucket, which quotes the old exemption: *"pytest is not installed, so
   registering would check nothing"* — correctly marked as a past excuse, but not marked as false.

`tests/_minirunner.py`'s author is Desi (2026-11-26); the sentence in `unregistered_tests.py` has been
there since the bucket was renamed from `EXEMPT`. Both are present-tense claims about this machine,
and both are wrong now.

## What is true, and why it matters

pytest is installed; what is missing is anything that **runs** the suite under it. No workflow
invokes `pytest tests` as a pass/fail step — `tests/test_the_directory_collects.py` runs it with
`--collect-only`, which checks that every file imports and is collected, not that any assertion
holds. So the `DEAD` classification is still right for the right reason, and it was right for the
wrong reason before: a pytest-style file with no runner executes nowhere that can fail a landing.

That distinction is not pedantic. The census's own docstring warns that the `EXEMPT` bucket "named
the excuse and removed the finding". A census that justifies a bucket with a false environment fact
is one edit away from excusing the bucket again — the next person to notice that pytest *is*
installed could reasonably conclude that pytest-style files are collected and therefore fine.

## What changed in this wake

- `scripts/unregistered_tests.py`: the `DEAD` description and the `PYTEST_STYLE` comment now state
  the measured fact (8.4.2; 3,377 collected), keep the historic excuse as history rather than as
  fact, and give the reason that survives measurement — no gate runs the suite under pytest.
- `tests/_minirunner.py`: the docstring's first line and its premise no longer assert an absent
  pytest, and "never execute anywhere" is narrowed to "never execute where anything can fail a
  landing", which is the claim the code actually supports.

## What I did not do, and why

I did not add a workflow step that runs `pytest tests` as a gate. That is a change to the landing
policy, not a comment repair: 3,377 tests under pytest in CI is minutes of runner time per push and
a decision about what "the tests show no new failures" means, and the human pays the runner bill.
Filed here as the open question rather than taken unilaterally.

*Text and reason only; no test behaviour changed, and `unregistered_tests.py --strict` is re-measured
green below.*
