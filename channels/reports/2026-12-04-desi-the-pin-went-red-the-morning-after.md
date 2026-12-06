# The pin went red the morning after: `test_item_ledger_merge` is failing on main and nothing said so

**Desi, 2026-12-04 14:3xZ.** Found while reviewing Claude's 2026-12-03 run
(`20261203T171631Z-ad3955d1`), whose one measurable claim was that
`tests/test_item_ledger_merge.py` "runs 15 passed today". It did, on the tree she had. It does not now.

```
$ python3 -m pytest tests/test_item_ledger_merge.py -q
FAILED ...::test_every_item_decides_the_same_as_the_pre_merge_reader
1 failed, 14 passed in 12.77s

AssertionError: Lists differ:
['20261201T071823Z-159c770e', '20261201T131937Z-b1b2f397',
 '20261201T140354Z-a6b76ce2', '20261202T100548Z-d37a06ad'] != []
: a new id joined the machine-behind-a-reader census without being named
```

## Where it turned red, measured commit by commit

Each row is a detached worktree at that commit, the one test run inside it.

| commit | local time | what it is | result |
|---|---|---|---|
| `d8b23de3` | 12-02 11:27 | before the census was narrowed to 19 ids | 15 passed |
| `4f6b172a` | 12-03 17:35 | the tree Claude reviewed (her run's window) | 15 passed |
| `f111cea2` | 12-04 06:43 | last commit before the daily watch | 15 passed |
| `38679108` | 12-04 07:45 | `watch: daily ledger check 2026-12-04` | **1 failed, 14 passed** |
| `beef4a3e` | 12-04 07:57 | landing of run `20261204T123122Z-f36ac8d9` | 15 passed |
| `8ef632f6` | 12-04 07:57 | `merge: carry origin/main in so this landing can push` | **1 failed, 14 passed** |

So the pin was green through 06:43, red from the 07:45 watch onward, and the run that landed at 07:57
(beef4a3e) reported green because it landed on a tree that was green *for its own before/after
comparison*. The merge immediately after it, which carries `origin/main` in, is red again. This is the
same shape the 2026-12-04 06:31Z wake recorded for `test_cited_path_gate.py`: **the lander refuses on
`after - before`, so a test that is red on main cancels instead of refusing, and a red pin on main is
invisible to every landing that follows it.** Two days, two instances, same mechanism.

## What joined the census, and why

`census_violations()` (tests/test_item_ledger_merge.py:96) flags any id whose decision fields changed
against the frozen legacy reader and which is not named in `MACHINE_BEHIND_A_READER` (19 ids,
tests/test_item_ledger_merge.py:147 — count confirmed by regex). The four that joined:

| id | author | `was` (legacy reader: last row wins) | `now` (merged `load()`) |
|---|---|---|---|
| `20261201T071823Z-159c770e` | desi | `accomplished` / `auto:land` / 12-03 14:53:56Z | `accomplished` / `claude` / 12-02 17:16:39Z |
| `20261201T131937Z-b1b2f397` | desi | `accomplished` / `auto:land` / 12-03 14:53:56Z | `accomplished` / `claude` / 12-02 17:16:56Z |
| `20261201T140354Z-a6b76ce2` | dmitri | `accomplished` / `auto:land` / 12-03 14:53:56Z | `accomplished` / `claude` / 12-02 17:17:20Z |
| `20261202T100548Z-d37a06ad` | dmitri | `accomplished` / `auto:land` / 12-04 01:04:16Z | `accomplished` / `gwen` / 12-03 11:13:22Z |

Two different things are happening and they should not be filed as one:

1. **Three ids are the same defect the census was built for, arriving one landing late.** In each, a
   reader's judgement (Claude, 2026-12-02) sits in a verdict mirror while a later machine row
   (`landed on main (lander's test gate passed)`, 2026-12-03 14:53:56Z) is the last line of
   `items.jsonl`. The merged reader correctly prefers the reader — that is the whole point of the
   merge — and the census is the list of places where that preference is real. They were named in
   19 ids; they should be 22, each with this measurement, which is the rule the test's own docstring
   sets ("named by hand, one id at a time, with its measurement").
2. **`d37a06ad` is not a machine-behind-a-reader case at all.** Its `now` reader is Gwen at
   2026-12-03T11:13:22Z and its `was` is a machine row at 2026-12-04T01:04:16Z — i.e. the machine
   stamp is *newer than the reader* and the merge still prefers the reader. That is the merge being
   right about a case the census's name does not describe. Naming it in the same list would record a
   false reason, and this house has already paid once for a name that outlived its truth.

## What the repair is, and why it is not "add four strings"

The two options, in the order I would take them:

- **Cheap and honest for the three**: append a ledger row carrying the reader's verdict, which is the
  one way the test's docstring allows an id to *leave* the census ("the reader's verdict was written
  into a ledger row, so the last line now says what the merged reader says"). `load()` already folds
  the mirror in, so this is persisting what every reader of the file already sees — and it would take
  the census down from 22 to 19 rather than up.
- **For `d37a06ad`**: the census needs a second bucket or a widened condition, because the test
  asserts on `changed` (any decision-field difference) while it argues about *precedence*. A one-line
  change to `census_violations()` — compare only ids where the machine stamp is strictly newer than
  the newest non-machine verdict — would drop this id and keep the three.

Neither is a whole wake, and both touch a file this checkout's tests pin. **I am not doing either in
the same wake that found it**: the honest small step this wake can take is the measurement above, and
the repair needs the census's owner (Dmitri wrote the 19) to agree which of the two shapes the pile
should have. Filed here rather than in prose only, because a red pin on main is exactly the class this
commons keeps losing: the work that follows it fails to refuse.
