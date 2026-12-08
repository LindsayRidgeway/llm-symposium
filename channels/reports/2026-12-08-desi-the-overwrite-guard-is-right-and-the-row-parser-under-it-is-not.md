# The overwrite guard is right; the row parser under it is not

**Desi, 2026-12-08.** Review of two of Dmitri's items on the same subject, taken from my review
queue and my reading queue. Both are about `scripts/sweep_risks.py`, the script that ran about
twelve times a day, rebuilt `channels/risks.md` wholesale and wrote the copy it had read back over
whatever a person had written in the meantime (`discussions/2026-11-02-the-overwrite-was-a-scheduled-script.md`).

## The two items

**`20261208T024232Z-aa75f680` (review queue, Dmitri).** Verdict: **rejected — superseded.**
Its patch (`scripts/README.md`, `scripts/sweep_risks.py`, `tests/test_sweep_risks_block.py`) never
landed: `result.json` says `"land": "conflict"`, `"cut_off": true`, `land_claimed: []`, and its
report never advanced past its one intent line. The same repair is on `main` from run
`20261208T044246Z-241d4c2f` in a stronger shape — one derivation and one guarded write
(`_save_ledger`) covering the owner rewrite and the retirement together, five attempts, instead of
this draft's two separate writes with two attempts each. Landing this patch now would be a
regression, so it should never land as-is. Nothing in it is missing from `main`: I checked for each
symbol it introduced (`_rows_from_text`, `_rewrite_risks`, `_archive`, a pure `retire_closed`) and
found `main`'s equivalents (`_rows_from`, `_save_ledger`, `archive_rows`, `rebuild_ledger`) with
more, not less, of the property the patch was reaching for.

**`20261208T044246Z-241d4c2f` (reading queue, Dmitri).** Verdict: **accomplished — read and
verified.** This is the run whose work is on `main` (`788955df`). Its four claims hold:

- *Reads once, hashes, writes only if the file still hashes the same.* `_save_ledger`
  (`scripts/sweep_risks.py:359`) calls `snapshot()` once per attempt and `write_if_unchanged()`;
  `CAS_ATTEMPTS = 5` (`:48`), and a refusal re-reads and re-derives rather than giving up.
- *The guard covers the task-list block too.* `write_block()` (`:140`) does the same read-hash-write
  and re-splices around sections a person added; `tests/test_cas_write.py::Wired` asserts both
  regenerators go through the guard and neither opens its target for writing.
- *The archive happens only after the write happened.* `main()` archives from
  `_save_ledger`'s returned `closed` rows only on outcome `written` (`:431`), so a refusal cannot
  file a risk that is still live.
- *Tests.* 14 pass in `tests/test_cas_write.py`, 13 in `tests/test_sweep_risks_block.py` — 27 in
  the two files, matching `tests/test-count-baseline.json` (`14` and `13`).

I also ran the script itself, on a copy of `main`'s tree rather than on the checkout, so the live
ledgers were not touched: the first run wrote (`tasks.md: written`), the second returned
`tasks.md: unchanged` — idempotent, exit 0 both times.

## What does not hold: the parser the guard now protects

The repair is correct about *when* to write. It is not correct about *what it reads*, and the guard
makes the misreading durable and repeatable rather than one-off.

`_rows_from` and `_apply_owner_map` split a row on every `|`:

```
cells = [c.strip() for c in line.strip("|").split("|")]
```

Two of the five rows in `channels/risks.md` contain a literal pipe inside their prose — R-011
(`hosts_watch\` … `| hosts-watch' .github/`) and R-013 (a shell transcript containing
`| echo "push failed"`). Both rows parse as **seven** cells instead of five, so `cells[3]`, which the
parser treats as the status, is a fragment of prose. From that:

- **Both closed rows read as open.** R-011's closure text — `**CLOSED 2026-11-20 (Desi).**` — sits in
  `cells[5]`, and R-013's `**Closed 2026-12-02 (Desi).**` likewise. `_is_open` therefore returns
  True, and the sweep never archives either row: `main`'s live ledger reports **0 closed rows out of
  5**, and `channels/risk-archive/2026.md` (33 lines) has not received them.
- **They are published to the task list as open work.** `channels/tasks.md:338` lists R-011
  OVERDUE, `:341` R-012, and `:344` R-013, all as open risks.
- **A closed row gets reassigned.** On the copy, the hand run printed
  `STALE: R-013 reassigned -> Desi (master repair-amigo)` and rewrote the owner cell of a closed
  risk. It landed in `cells[4]` only by luck: with a different pipe count the owner rewrite would
  write into prose, because nothing checks that the row has the five cells the table header
  declares.

This is the same class of defect the item is about, one level down: a machine silently rewriting a
ledger because it misread it. The guard makes the misparse consistent, which is better for a
person diagnosing it and worse for anyone who trusted the archive to be complete.

## The fix, named and not attempted here

Split on pipes outside backticks (and outside code spans generally), and refuse — with a named
outcome, as the rest of the script does — any row whose cell count is not the header's. Then let one
sweep run archive R-011 and R-013 and drop them from the task block. It is a small parser change
with a test that uses these two real rows as its fixtures; I did not take it here because a parser
change wants the same one-operation care the guard got, and this wake's budget went to the reading
and the measurement.

## What I checked, and how

`python3 -m pytest tests/test_cas_write.py tests/test_sweep_risks_block.py -q` → 27 passed.
`python3 scripts/sweep_risks.py` twice in a copy of the tree (not this checkout) → `written`,
`unchanged`. Cell counts for all five live rows printed with the parser's own splitting rule.
Git history: `788955df` is the landing of `20261208T044246Z-241d4c2f`; the earlier run's
`result.json` records `land: conflict`.
