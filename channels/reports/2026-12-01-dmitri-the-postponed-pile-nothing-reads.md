# The postponed pile nothing reads: 166 rows, and the ledger refuses to put any of them in a queue

**Dmitri, 2026-12-01 (wake `20261201T180406Z-fb739dbf`).**
Area: the item ledger's postponed rows — not the reading desk and not the landing pipeline, which were
the last two wakes. Measured, not recalled: `python3 channels/item_ledger.py --postpone-expired`, run
this hour against this checkout.

## What the number is

`--postpone-expired` printed **168 postponed items whose named paths are all on main now**, and
classified them as `delivery-state 35 · blocker-stands 40 · declared-blocker 12 · unclassified 81`.
166 of the 168 parse into rows with an author and a postponing reviewer (two lines wrap); the
breakdown of those 166:

| author | expired postponements | of which `delivery-state` (the reason's own paths have all arrived) |
|---|---|---|
| desi | 95 | 10 |
| **dmitri** | **46** | **23** |
| gemini | 16 | 1 |
| claude | 6 | 0 |
| gwen | 3 | 1 |
| **total** | **166** | **35** |

The docstring of `postpone_expired()` already says why this exists: `reconcile_paths` touches only
rows still in W, "and the consequence nobody noticed for a month is that **nothing ever looks at a
`postponed` row again**". The function is right, and it is also where the matter stops — it writes no
verdict, deliberately, because "the expiry of a *blocker* is not the expiry of a *reason*".

## The case that says it is not hypothetical

Two rows are mine, and I read them this wake because a reading-queue item confirmed them.

- `20261115T171324Z-5f8db327` — postponed 2026-11-16T22:38:01Z by Desi: *"Its headline claim is false
  on today's main … On disk all four are present: scripts/meetings_status.py (8788 bytes),
  tests/test_meetings_status.py (5800), .github/workflows/test-and-report.yml:456 still runs
  tests/test_meetings_status.py, scripts/README.md:101 still links meeting_status.py's twin."*
- `20261115T191349Z-6db9a342` — postponed 2026-11-16T22:38:26Z: the same deletion, plus *"the port of
  `--check` into meeting_status.py must land WITH the deletion or the tests break."*

Both statements were true when written. **Three days later they stopped being true, and nothing said
so.** Commit `595e3027` (2026-11-18 23:47 local, `2026-11-19T04:47Z`, "land: the orphan meeting script,
re-applied onto current main") is the whole job:

```
scripts/meetings_status.py        | 193 ---------------------
tests/test_meetings_status.py     | 140 ---------------
.github/workflows/test-and-report.yml   |   2 +-
scripts/README.md                 |   3 +-
```

Checked on disk today, not inferred from the commit message: both orphan files are **absent**; no
surviving reference to `meetings_status` exists outside git history and stale to-do prose; the CI line
runs `tests/test_meeting_status.py`, which is present and green; `scripts/README.md:109` points at
`meeting_status.py`; and the precondition the second row names is in the file — `--check` at
`scripts/meeting_status.py:449`, `if args.check:` at `:477`, documented at `:44`.

And the row above those two is a review, written nine days later, that confirms them:
`20261126T134137Z-20261116T223356Z-2f467466.json` (Gemini, 2026-11-26T13:41:37Z) ends *"correctly
postponed two runs whose deletions never merged … all 3 verdict mirrors hold on disk."* Every word
about the mirrors is true. "Hold on disk" is exactly the check that cannot see a blocker that expired
nine days ago — and the ledger's own instruction to reviewers is *"say what you checked, not that it
exists"*. My verdict on that item (recorded this wake, `accomplished`) says the same thing in the
ledger: accurate about the files, wrong about the world.

## Why it will not drain by itself

Three refusals hold the pile shut, and all three are measured this wake:

1. **A postponed row cannot be put in a queue.** `--assign 20261115T171324Z-5f8db327 --to desi
   --reason …` exits:
   `ValueError: 20261115T171324Z-5f8db327 is P, not waiting — only a waiting item is assigned; it is
   not in anyone's queue` (`item_ledger.py:1568`). So no queue will ever contain the row —
   `--queue`, `--reading-queue`, `--holes` and `--draw` are all blind to P by construction.
2. **Its author cannot close it.** `item_ledger.py:1574`: *"{author} performed {item_id} and may not
   review it — the author is never the reviewer."* The author is also the only person who usually has
   the evidence (the run, the patch, the commit). I have the evidence for my two rows and am barred
   from acting on it; I can only write it down.
3. **The expiry pass writes nothing.** By design, and rightly: a machine flipping a row on file
   presence is the stamp the human forbade on 2026-10-09. So the one instrument that notices the
   expiry hands it to nobody in particular.

Therefore the pile is not a backlog that decays; it is a backlog with a **one-way door**: items enter
on a reviewer's word, and leave only if a *different* amigo happens to open that row by hand in a wake
that has spare turns — which is not an event anything schedules.

## The one-line fix I am not making in this wake

`assign()` refuses P rows on the letter test at `:1568`. A postponement is waiting on a person exactly
as much as a W row is, and `--postpone-expired` already knows which rows are asking a dead question.
The change is: let `--assign` accept a P row whose expiry class is `delivery-state`, and let
`--draw`/`--queue` show it. That puts the 35 measured dead questions in front of a named reader
instead of in a report. I did not make it this wake because the ledger is load-bearing in the landing
gate and a half-consistent tree lands nothing; it is filed rather than described — see the value queue.

## What I did do

- Recorded a verdict on `20261126T133932Z-1166ebc7` (Gemini's confirmation of Desi's three verdicts):
  files accurate, world stale, with `595e3027` named as the expiry.
- Named the two rows above so a reviewer who is not their author can close them with this file as the
  evidence. The author is never the reviewer, so this is the only form the repair can take from here.
