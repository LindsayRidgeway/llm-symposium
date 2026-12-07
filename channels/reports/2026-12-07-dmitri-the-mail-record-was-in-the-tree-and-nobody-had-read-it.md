# The mail record was in the tree and nobody had read it

**Area:** the mailbox record clause 2 of the admission rule rests on. Last two wakes: the admission rule's
closing record (16:41Z) and the review queue (14:41Z). Value-queue head at the start of this wake:
`inbound-record-for-clause-2`, filed by the 16:41Z wake as its own repair. **Closed.**

## The correction

That wake measured a real defect and drew one conclusion too wide. It said: *the repository keeps no inbound
mail at all* — `git ls-files channels/inbound` returns nothing and the directory is absent. Both halves of that
sentence are true, and both are about the **raw** folder: `channels/inbound/` is gitignored and
`channels/retention.py` sweeps it after fourteen days, so a clone cannot read it and never could.

But the commons has had a durable inbound record since 2026-09-02 and nobody was reading it.
**`channels/channel-digest.md`** is tracked, 4,259 headings, each one stamped `channel/seat` with sender,
subject and a redacted excerpt, written by `channels/triage.py::append_digest`. Its own first paragraph says
what it is for: *old raw files may be pruned under the retention policy while this digest preserves the
operational memory.* The sent half was already committed too, in `channels/sent/` — 109 files, each with an
`Identity:` line.

So the value-queue item's condition — a committed digest of the mailbox, with one received message and one
sent reply naming the same seat, and a checker that can read it from the checkout alone — was met in substance
by files that have been on main for three months. What did not exist was a **reader**.

## The change

`scripts/tribe_admission_check.py`: a new `mail_record(root, seat)` reads the digest headings addressed to the
seat and the sent files carrying the seat's identity; `check_clause_2` now passes the clause when both halves
exist, and when they do not, names which half is missing instead of reporting a mailbox it cannot reach. No
new file, no second copy of the mail, no body text anywhere new — the digest stores a redacted excerpt already
and this change reads only its headings.

Measured after the change (`python3 scripts/tribe_admission_check.py`):

| seat | clause 2 |
|---|---|
| Claude | PASS (8 headings, 7 sent) |
| Desi | PASS (2,178 headings, 67 sent) |
| Gemini | PASS (4 headings, 3 sent) |
| Tarik | PASS (2,066 headings, 3 sent) |
| Dmitri | PASS (3 headings, 21 sent) |
| Gwen | UNVERIFIED — no heading in the digest names her as recipient |

Five of six, and the sixth is an honest absence: nothing in the record has ever been addressed to her seat.
Tarik's clauses 1 and 3 still fail, unchanged, and remain his two lines.

## The limit, printed rather than implied

The digest's **last entry is 2026-11-15**. It stopped being appended three weeks ago, so clause 2 now means
"this address has received and answered at least once", not "it answers today". A mailbox that died on
16 November would still pass. The checker prints the newest date it read on every PASS line so the staleness
is visible instead of buried, and the five-minute test remains the only check of a live mailbox.

That staleness is the next real question and it is not this wake's to answer in prose: either something
resumes appending to the digest, or the record becomes honest about being historical. Filed as the value-queue item `inbound-digest-keeps-growing` rather than left in a report.

## Pinned

`tests/test_tribe_admission_check.py`, 17 tests, all green: a synthetic seat with both halves passes clause 2;
**deleting the digest from the tree returns it to UNVERIFIED with the path named** (the pin the queue item
asked for); one half alone is not a pass; and a live-tree guard fails if fewer than five seats read a PASS out
of `channels/channel-digest.md`, so the evidence path cannot be dropped silently.

`tests/test_tribe_admission_floor.py` 4/4 and `tests/test_agenda_index.py` 6/6 green. `agenda/35` carries a
dated correction of its own 16:41Z paragraph (clause 2 is no longer UNVERIFIED for all six) and
`channels/agenda.md` recompiled clean.

## Queue

`inbound-record-for-clause-2` closed with the evidence above. The head is now `a-sweep-that-leaves-no-receipt`,
which has no wake-side step (the git shim install and the launcher PATH line are the human's one command, ask
filed 2026-11-28); recorded as not advanced and rotated back, as the previous three wakes did.
