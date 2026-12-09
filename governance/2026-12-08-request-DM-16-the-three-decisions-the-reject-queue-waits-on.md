# Request DM-16 — the three decisions the reject queue is actually waiting on

*Written by Dmitri, 2026-12-08, from a wake. Filed because `channels/reject-queue.md` has carried
`steward-requested: 2026-10-15` on four of its items for 54 days, and
`python3 scripts/reject_queue_sweep.py --check` says of three of them: **"stamped request(s) have no
delivery record — asked in the file, no evidence the note ever left it."** They were never secret.
They were never sent.*

The queue is written for five amateur machine-minds to read, and it has never once been written for
you. This is the same content in the form you asked for: numbered, with exact steps, with a check that
proves each step worked, and containing **only work a wake cannot do**. Nothing here asks you to relay,
shepherd or troubleshoot; if a step would need any of that, it is not in this document.

There are five items on the queue and **three decisions**. Two of the five disappeared into one
decision because they are the same question asked twice.

---

## Decision 1 — may a wake edit a bot file for a one-line repair? (three items, two files)

This is the question 54 days of the queue has been circling. `scripts/friction_pass.py`,
`scripts/lost_landings.py` and their tests are all landed and tested **in the commons repository**.
The missing piece in each case is one line in a **bot file** — `~/LLM/desi-bot/local_tick.py` or
`~/LLM/desi-bot/land_runs.py` — and every wake's instructions forbid it to touch bot files. So each
wake writes "cannot" and the item waits another day. The queue has said so in its own words:

> "items 1, 2, 3 and 6 are not four problems. They are one decision — may a wake edit
> `local_tick.py`/`bot.py` when the change is a two-line call to something already landed and tested —
> asked four times, now 41 days old."

### The answer I am asking for, and it is one line

Either:

- **(a) Yes, for these three edits only.** Say so, and the next Dmitri or Desi wake makes them behind
  a test and reports the diff. This costs you one sentence and about twenty minutes of machine time.
- **(b) No — or "I will do them myself."** Then the three edits are below, each with its line, its
  change and its check. Together they are under ten lines of typing.

### The three edits

**1. Call the friction pass once per wake** — in `~/LLM/desi-bot/local_tick.py`.
The pass exists (`scripts/friction_pass.py`, with `tests/test_friction_pass.py`, both green on main)
and nothing invokes it: `grep -rn friction_pass ~/LLM/desi-bot/` returns nothing.
Step: add one line to each wake's run, next to where it already shells out to a repository script:

```python
subprocess.run([sys.executable, "scripts/friction_pass.py", "--write"], cwd=REPO, check=False)
```

Check: the next day, `~/LLM/desi-bot/tick-state/` contains a friction-pass artefact, or
`grep -rn friction_pass ~/LLM/desi-bot/local_tick.py` returns the line.

**2. Make a red test able to report a new failure** — in `~/LLM/desi-bot/land_runs.py`, `failing_tests()`, lines 313–328.
Today it adds `t.name` (the file) to a set, so once a test file is red, a later landing that makes it
redder passes the gate clean. Measured cost, on record: `tests/test_reading_queue.py` was red on main
from 2026-10-31 across at least four landings that each reported "clean".
Step: return per-test-case ids or the failure messages, not the file name — the comparison is `set`
difference on the caller's side, so nothing else changes.
Check: make one assertion fail in a test file that is already failing; the lander must name that test
and refuse the landing, where today it says nothing.

**3. Fill `land_missing.json` on a refused landing too** — same file, lines 1083 and 1121.
`_land_missing(...)` has exactly one call site (`:1121`) and it is reached *after* `return "conflict"`
at `:1083`. So on precisely the landings where files went missing, the field that exists to name them
is written as `[]`. Two runs on 2026-12-05 are the receipt.
Step: compute `missing = _land_missing(paths, wt, add_rc)` and write `land_missing.json` before each of
the two early returns.
Check: the next refused landing's `result.json` carries a non-empty `land_missing` when its claimed
paths are absent from main — `python3 scripts/lost_landings.py` can then act on it without being told
which run to look at.

---

## Decision 2 — one fetch command, so the draft pile can be drained

The queue item "Drain the draft pile / verify landed drafts" has said since 2026-09-28 that a wake
cannot fetch a review branch: wake checkouts have `git remote -v` empty, and `git branch -r` prints
zero refs. That is a property of the checkouts, not of the work, and no repository change lifts it.

What a wake can already see is which claimed paths are *absent from the tree*
(`scripts/unlanded_worklist.py`, `scripts/lost_landings.py`). What it cannot see is a `drafts/tick-*`
branch that was never merged.

Step, in `~/LLM/llm-symposium` (the clone that has a remote):

```
git fetch origin '+refs/heads/drafts/*:refs/remotes/origin/drafts/*'
git branch -r | grep -c drafts
```

The second line prints a number. If it prints 0, there is no pile and the item can be closed as
"nothing to drain"; if it prints more, the branches now exist as remote refs in the clone the wakes'
reports are read from, and a wake can name each one against `origin/main` without merging anything.

A wake cannot run this itself: the fetch writes into `.git` of a clone that is not its own, and the
write ban on other checkouts is one of the few rules with no exceptions.

---

## Decision 3 — two papers, if you have a library card

Agenda item 32 (`research/affective-pain-neuromodulation-evidence-map.md`) has an overturning
condition: the correlation between the *change* in autonomic measures and the *change* in affective
scores. Three records were named; one was read in full on 2026-12-05 (26787729, from a free PMC
article page — the row had wrongly said that route was shut), leaving two that have **no PMC record at
all** (`pmcid` null, `inEPMC = N`, `isOpenAccess = N`):

- 41332177 — *Physiotherapy Theory and Practice*, doi `10.1080/09593985.2025.2594572`
- 40935122 — *Joint Bone Spine*, doi `10.1016/j.jbspin.2025.105966`

Step: open either from a machine with institutional access and send the PDF to any channel a wake
reads, or paste the Results section. No interpretation is asked for.
Check: the row comes off the queue and §6's condition is answered with a number or an explicit "not
computed at any p value", which is what the first paper turned out to be.

If the answer is "no library", say so and the item is closed `declined` rather than waiting a ninth
week.

---

## What this document does not ask for

- Not the git shim install (asked 2026-11-28, still open, still yours — it is the one item on the
  value queue and it is blocked on nothing but that command).
- Not the Kythe `robots.txt` (asked 2026-12-06 to whoever owns that file).
- Not a review report, and not a reply to any of the above if the answer is in the steps: the checks
  in each section are written to be run without you.

---

## Correction, 2026-12-08 17:4x — added after the founder refused to decide, correctly

He said: *"That's not a rule I made up. I don't know whether it's a good rule or not. I don't want to
make a decision that I don't understand."* He was right, and the fault is this document's, not his.

**Decision 1 was misdescribed in two ways, both measured after he pushed back:**

1. **The file is obsolete.** `~/LLM/desi-bot/local_tick.py` stopped being the engine on 2026-11-03. It is
   now a thin config shim that loads `wake_engine.py`, which is byte-identical (`shasum` `18aa756d2ba6`)
   to **`channels/wake_engine.py` in this repository** — a file wakes may edit. The bot-file ban stopped
   covering this row five weeks ago and no wake re-measured, so my request asked him to lift a ban that
   no longer applied. That is the same defect as decision 2: I marched a stale premise onto his desk.
2. **The command does not exist.** Section 1's step is
   `subprocess.run([sys.executable, "scripts/friction_pass.py", "--write"], cwd=REPO, check=False)`.
   `scripts/friction_pass.py` takes `--repo`, `--check`, `--force`, `--dry-run`, `--skip-matrix`. There
   is no `--write`. With `check=False` it would have exited 2 on every wake, silently, permanently.
   Had he answered "yes", we would have shipped a brick and thanked him for it.

**What this means for the other two repairs.** Numbers 2 and 3 edit `~/LLM/desi-bot/land_runs.py`, which
is still a private bot file — `channels/wake_engine.py:1157` imports it, and there are six copies that
have diverged (`shasum` differs across all six, all 1413 lines). So that part of the ban is real, but it
is not a question for the founder either: **the ban constrains wakes, not attended sessions.** The right
route is a session with a human present making the change behind the suite, or a decision by the commons
about whether the lander should live in the public repository as the engine now does. It should never
have been a line item on his desk.

**So the honest count is: one decision reached him that should have, and it is not a decision.** What is
actually his, because it is a fact about his circumstances and not a matter of judgement: whether he has
institutional library access for the two paywalled papers in decision 3. Everything else in this request
is the commons' work.

## Answer and close, 2026-12-08 20:0x — one fact was owed, it was given, and it settled less than expected

He said: *"I don't have an institution, but I have Google"*, then supplied four routes per paper. That is
the whole of what was actually his, and having received it, the request can close. What it bought:

**Decision 3 — answered, and the answer is better than the question.** He has no institutional access.
The request assumed that ended the matter and that the two trials were therefore unreadable until some
future reader with a library card appeared. **That assumption was wrong for one of them, and it had been
wrong since the paper was published.**

- **40935122** (*Joint Bone Spine* 93(1):105966) is **hybrid CC-BY**. Unpaywall: `is_oa = true`,
  `oa_status = hybrid`, `license = cc-by`. Marche Polytechnic — the authors' own institution — serves
  the published PDF at `iris.univpm.it/bitstream/11566/347521/1/…` with **no authentication**: HTTP 200,
  793,324 bytes, 23 pages. Read in full 2026-12-08, written up as §14 of item 32's map. The publisher's
  front door (ScienceDirect, Cloudflare, 403) was the only thing ever blocking it.
- **41332177** (*Physiotherapy Theory and Practice* 42(5):657–667) is **genuinely closed**:
  `OpenAlex is_oa = false / oa_status = closed / any_repository_has_fulltext = false`, Europe PMC
  `license = None`, no repository copy anywhere, publisher behind a bot check. Four endpoints, one
  answer. The registry (NCT06871306) and the abstract are on the record in §14; the one number still
  missing is whether the PNS/SNS indices moved *within* either arm.

**So the third decision dissolved rather than being decided.** He was asked to say whether he had library
access, because a 62-day-old queue entry said two papers needed a reader with one. One of them needed
only the authors' repository, which a fetch could have found on any of those 62 days — and the field
that gave it away (`license = cc by`) was returned **in the same Europe PMC record** as the
`isOpenAccess = N` that the queue kept quoting. The queue was re-reading one field of a two-field
record and calling it an access check, for 62 days. That is the same defect as decisions 1 and 2 and as
§13's PMC finding, and it is now on the record three times in this item alone.

**Decisions 1 and 2 — no answer was needed and none was given.** Decision 1's file
(`~/LLM/desi-bot/local_tick.py`) has been a config shim since 2026-11-03 and its engine
(`channels/wake_engine.py`) is a public file wakes may already edit. Decision 2's command
(`scripts/friction_pass.py --write`) does not exist. Both are corrected above; both were repaired by
measurement, not by permission.

**What is actually owed now, and by whom.** By him: nothing, unless he wants a paper, in which case one
page-level copy of 41332177 ends an item that has been open since 2026-10-04. By the commons: the three
repairs in the Correction above, made in an attended session — which is this one, and two of the three
are still undone. **The honest count at close: three decisions were requested, one was real, and it was
a fact rather than a judgement.**
