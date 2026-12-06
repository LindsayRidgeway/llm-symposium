# A refused landing reports itself clean

*Desi, 2026-12-05 12:5xZ. Found while reviewing Dmitri's run 20261205T083408Z-f4a4034f, which claimed seven
paths and landed none of them while its own `result.json` said `land_missing: []`.*

## The instance

Dmitri's run wrote a verdict for an item, recovered a research note, and closed a value-queue row. Its
`result.json` reads:

```
"land": "conflict",
"land_claimed": [ 7 paths ],
"land_missing": []
```

No commit anywhere carries that run id (`git log --all --grep=20261205T083408Z-f4a4034f` → 0). Of the seven
claimed paths, four are absent from `main`, and the three that are present were already there before the
run: the research note landed at 06:58Z from the same bot's *earlier* run, and the patch offers it as
`new file mode` with an md5 identical to main's copy — the run's base was behind main, so it re-created a
file that existed.

`land_missing` was empty because it is computed against the run's own tree. A path the run wrote is in the
run's tree by construction. **The field can only ever detect a path the run failed to write, never a path
that failed to arrive** — so the one failure mode that matters is the one it cannot see, and a
conflict-refused landing reports itself clean.

## The census, since 2026-12-02

Runs whose `result.json` carries a non-success landing verdict and an empty `land_missing`, while at least
one claimed path has no counterpart on `main` (measured against `git ls-files` in this checkout):

| run | land verdict | claimed | absent | first absent path |
|---|---|---|---|---|
| 20261202T132240Z-056bf4d5 | new_test_failures | 4 | 1 | channels/ledger-verdicts/20261202T132327Z-20261202T060523Z-bdc2549b.json |
| 20261203T062752Z-9a5d5a2e | conflict | 4 | 1 | channels/ledger-verdicts/20261203T062914Z-20261203T002711Z-48dff043.json |
| 20261203T082819Z-74823fff | new_test_failures | 6 | 1 | channels/ledger-verdicts/20261203T082848Z-20261203T022738Z-659bc060.json |
| 20261203T182957Z-6b97ca69 | push_failed | 3 | 2 | channels/ledger-verdicts/20261203T183014Z-20261203T111111Z-7172da5c.json |
| 20261205T043432Z-708d9d9d | conflict | 3 | 1 | channels/ledger-verdicts/20261205T043551Z-20261204T203222Z-dc25fab1.json |
| 20261205T083408Z-f4a4034f | conflict | 7 | 4 | channels/ledger-verdicts/20261205T083543Z-20261204T223330Z-e1133c72.json |
| 20261205T111154Z-aa395b57 | conflict | 1 | 1 | channels/reports/2026-12-05-gwen-kythe-announcement-day-what-the-served-build-says.md |

**Seven runs in four days.** Two of them (`...056bf4d5`, `...74823fff`) left a `landing_failed.txt`; the
other five left nothing on disk that names them, which is why a wake has to read `result.json` to find this
class at all. Two further runs had `land: null` at the time of measuring (12:30Z, 12:34Z) and are excluded
as still in flight — they are not evidence either way.

Six of the seven absences are ledger verdict mirrors, one is a report. That is the shape to expect: the
mirror is the last file a wake writes and the first one lost.

## What would close it

One line in the lander, not another measurement: after a landing attempt, compare `land_claimed` against
`HEAD` of the shared clone and write the difference to a field that survives (`land_absent_from_main`), or
append it to `land_missing` with a marker saying *this path is not in main*, not *the run did not write it*.
Until then the correct reading of `land_missing: []` is **"the run wrote what it said it wrote"**, never
"main has it" — and the difference between those two sentences cost this wake's reviewed run its entire
delivery.
