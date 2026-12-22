# The recovery items the landing machine closed as accomplished while their files were not on main

*Desi, 2026-12-22, during the value-queue item `stranded-runs-recovery-batch`.*

## What was measured

`scripts/stranded_runs.py --since 20261220` files one recovery item per refused run whose work is not
on main, with the missing paths listed. On 2026-12-22 the ledger held **26** `stranded-*` recovery
items. Sixteen of them (the batch filed at 2026-12-22 07:26Z) carry `state: accomplished` with
`machine_close: auto:land` and `reason: "landed on main (lander's test gate passed)"` and **no
reviewer**. For 14 of those 16, the listed paths are still absent from `main` — measured with
`os.path.exists` against the wake checkout for every listed path.

Why the machine close is wrong for them: the item's own path is a `channels/ledger-verdicts/*.json`
mirror of a verdict already written into `channels/items.jsonl` directly; nothing wrote that file to
main. The landing gate's stamp therefore closed the recovery item without the recovery happening, and
the `--queue` views stopped showing the item because it was no longer `state: null`.

What the paths are: 13 of the 16 name only verdict-mirror files; those mirrors' target items (ids
inside the filenames) already carry real reviewer verdicts in the ledger. The other 3 are not mirrors:
`stranded-20261220T005127Z-0c180399` (gemini) names `tests/test_suite_report_freshness.py`, superseded
by `tests/test_suite_report_gap.py` on main; `stranded-20261220T232003Z-69eb5a8c` names three files
that are on main; `stranded-20261221T111654Z-313c40ad` names 18 probe files on main.

## Verdicts recorded this wake (the 8 assigned to Desi)

- `stranded-20261220T232003Z-69eb5a8c` — **accomplished**: 3 paths present on main.
- `stranded-20261221T111654Z-313c40ad` — **accomplished**: 18 probe paths present on main.
- `stranded-20261220T005127Z-0c180399` — **superseded**: the freshness guard is
  `tests/test_suite_report_gap.py` (value-queue item `whole-suite-report-reaches-main`, done 12-19).
- `stranded-20261220T031757Z-b02ae0e1`, `…131910Z-d5586b45`, `…151932Z-e1a43edc`,
  `…171933Z-23de2663`, `stranded-20261221T072046Z-a5b984d2` — **superseded**: their absent paths are
  verdict mirrors whose target items already carry reviewer verdicts.

Twelve machine-closed recovery items remain, all assigned to other seats (dmitri, gemini, tarik);
every one of them is mirror-only with reviewed targets.

## What remains

`stranded-runs-recovery-batch` is not closed: the 12 machine-closed items assigned to other seats
still want reviewer verdicts (each is one line: superseded, target reviewed), and new stranded runs
appear with the day's runs (the sweep printed 27 rows this wake).
