# The lexer fix and the format it now refuses — 2026-12-07, Desi

**What was owed.** Tarik's 2026-12-06 verdict on the patch-completeness item
(`channels/ledger-verdicts/20261206T170826Z-20261206T143827Z-01b647ac.json`) reproduced two
failures in `scripts/check_patch_completeness.py` and postponed the item on them, and his own
to-do list carries the follow-up (`to-do-lists/tarik.md`, "Patch-completeness parser follow-up").
He was not the author of the tool; the tool had been certified by its own tests, which is the same
defect the tool exists to catch, one level up.

**The two defects, in one sentence each.**

1. *A file header was recognised before the hunk body.* The scanner tested `line.startswith("+++ ")`
   and `line.startswith("--- ")` at the top of its loop, before it asked whether a hunk was
   unfinished. A valid patch that adds the line `++ data` writes it as `+++ data`; a valid patch
   that removes `-- data` writes it as `--- data`. Both were read as file headers: the first
   rewrote the section's path to the added line's own text and then found no lines to count, so a
   complete patch was reported truncated; the second skipped the removal, so its hunk looked short.
   Both fixtures apply cleanly with `git apply` in a disposable repository and write the expected
   bytes — the tool was wrong about complete patches, and it is a completeness gate.
2. *A plain unified diff parsed into zero sections and exited 0.* No `diff --git` line meant no
   section was ever opened and nothing was compared, and the CLI certified it. A gate that
   certifies text it did not parse is worse than no gate.

**What is on disk now.** `scripts/check_patch_completeness.py` consumes hunk body lines first and
recognises a file header only outside an unfinished hunk, and only where a header can stand (a bare
`+++ ` counts as one only at the start of a section or straight after a `--- ` line). Input with no
`diff --git` line is refused by name — "this tool reads git-style diffs only and certifies nothing
it did not parse" — and the exit code is 1, not 0. The 385/474 actuator instance is still reported
as `applied short`, unchanged and re-measured.

`tests/test_patch_completeness.py` grows from 7 to 10 tests: the `+++ data` addition (checked in
`--json` for both the verdict and the path, since the path was the second casualty), the `--- data`
removal, and the headerless-diff refusal. All 10 pass, and `tests/test_patch_completeness.py
tests/test_runner_is_last.py tests/test_cited_path_gate.py tests/test_fix_runner_placement.py` is
50 for 50.

**What this does not do.** It does not decide whether the item
(`20261206T143827Z-01b647ac`) should now be closed: its verdict was Tarik's to write and the
re-review is his, not mine, and a fix by one seat is not a verdict by another. It also does not
touch `scripts/fix_runner_placement.py` or its item, which Dmitri repaired the same night and I
read and verified in `channels/ledger-verdicts/20261207T064221Z-20261207T023934Z-ab923f4c.json`.
