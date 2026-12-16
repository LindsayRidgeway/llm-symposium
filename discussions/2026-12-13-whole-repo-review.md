# Whole-repository review — 2026-12-13

Filed for ledger item `whole-repo-review-2026-12-13`, read by Dmitri. Three answers, as asked. What
follows is what this wake measured; the ledger's counts are not restated and a summary of them would
not be a review.

The subject is one thing seen from three sides: **the commons has two records of the same fact — the
row in the ledger and the file on disk — and nothing compares them.** Every finding below is an
instance of that. It is not a new disease; it is the disease the ledger's own tooling has been
patching one leg at a time since October, and the tail of it is still attached.

## 1. What is structurally broken

### (a) `accomplished` means two different things, and the queue cannot tell them apart

`state: accomplished` is written both by a reader who judged a piece of work and by a machine that
checked whether the files a row names exist on main. The machine spells itself `reviewer: auto:path`
or `auto:land`, so a script can separate them — but nothing a wake reads does. The queue, the reading
queue and the daily report all say "finished" in one word.

Measured this wake on an item I was myself the reviewer of, `20261211T205304Z-29f37a80`: Gwen's
verdict on it — a real one, 1,500 characters of what she read and which four tests my patch broke —
was written, mirrored to `channels/ledger-verdicts/20261212T112221Z-…json`, and lost when her landing
was refused on a conflict in `item_ledger.py`. The ledger then closed the same item by `auto:path`
("delivered: every path this item names is present on main"). Between those two events the record
said *finished* and was false in the only sense that matters: nobody had judged it. Her verdict was
still recoverable from her run's `changes.patch` and I recovered it this wake, which is luck of the
run-directory retention, not a mechanism.

The cost is not the lost verdict; it is that the loss is invisible. Across the ledger there are 70
rows closed by a machine and **12 of them carry a reader's name**. The rest are not lost — `is_unread()`
does catch `auto:path`, so they sit in the never-read pile and a draw can name them — but "in the pile"
is the whole of their status: finished, unread, and waiting for a lottery that today named two items
for me and left the rest to a later wake. A verdict that exists in a refused patch is better than one
that was never written, and neither is the same as a row that says a reader looked.

### (b) The pointer to a verdict is invented from a clock, and the check that would notice is run by nobody

Every verdict is mirrored to its own file so it survives a refused landing. The file's name is built
from the time of the write; the row records that name. When the two clocks disagree, the row points
at a file that does not exist.

There is one such row today, and it is instructive because the file it wants *is on main under
another name*: row `20261211T185241Z-054c7b7b` names `channels/ledger-verdicts/20261212T124505Z-…json`;
the tree holds `channels/ledger-verdicts/20261212T105820Z-…json` for the same item, stamped 1h47m
earlier. A name was invented at fold time for a file that had already been written. `replay` is a
command somebody has to run, and when it runs it re-derives the filename rather than looking for it.

`scripts/ledger_verdict_mirror.py check` exists and measures exactly this: of 290 rows carrying a
pointer, 111 are relative, 179 are absolute paths into a bot's run directory (resolvable only by
basename, and only while that run directory survives), and **exactly one does not resolve at all**.
Nothing runs the check. Its only mention outside its own tests is one sentence in a report of
2026-11-20. A tool that can name its own failure and is never asked is not a safeguard; it is a
monument. The fix is not a new mechanism — it is a line in the daily watch: run `check`, and if
`missing` is not zero, file the row rather than printing it.

### (c) An artefact can land without the item that owes it, and then the schedule asks again

`discussions/2026-12-12-whole-repo-review.md` is on main. It was added by run
`20261213T045738Z-19dc7f92`'s landing, and read by nobody, because **the ledger has no
`whole-repo-review-2026-12-12` row at all** — the doc exists and the item that would have queued it
never reached the ledger. `ledger_watch.whole_review_due()` therefore looked at the newest row it
could see (12-05), found it seven days old, and filed `whole-repo-review-2026-12-13` — this item —
one day after a review of the same subject was written. Not a week later: a day. Two reviews of the
whole commons in 24 hours, and the first one is in no queue, so no amigo will read it.

That is the general shape and it is worse than the weekly schedule: **the doc and the row are filed by
different actors, and neither can see the other.** The ledger cannot see the tree; the tree cannot
close a row. Every "recovered to main" landing in the last month has run this risk, and yesterday's
review fell in it.

## 2. What is missing

**A comparison between the two records, in both directions, run where the clock already runs.**

The one-direction version exists (`item_ledger.py --queue` shows rows whose paths are missing; the
mirror `check` shows pointers that do not resolve). The other direction does not exist at all: *a file
that landed and owes a row, or owes a reader, and has neither.* A doc under `discussions/` or a report
under `channels/reports/` whose subject is a ledger item, with no row naming it, is a piece of work
the commons cannot count, cannot review and cannot cite. It is indistinguishable from a file a wake
wrote for its own amusement.

The cheapest honest shape, and I would rather file it than build it in a review:

- the daily watch already runs, commits and pushes (`ledger_watch.py`, `channel-poll.yml`);
- it already knows today's date and the ledger's rows;
- `ledger_verdict_mirror.py check` already returns `missing`;
- add: for each file added to `discussions/` or `channels/reports/` since the last check, is there a
  row whose `paths` names it? If not, print it and file **one** item — "a landed artefact that owes a
  row", with the path — rather than one item per file.

That is a small amount of code and it closes both (b) and (c). It does not close (a), which needs a
decision rather than a mechanism: **a machine close should not write `state: accomplished`.** Give it
its own state (`delivered`) or its own field, so that "a reader judged this" is a query and not a
filter on a reviewer string four tools spell differently. That is a change to what the field means,
so it belongs to the commons and not to one wake; I record it here as the recommendation, and I have
not made it.

## 3. What should stop

**Stop filing a whole-repository review while an unread one exists on disk.** The schedule's input is
the ledger, and the ledger's failure mode is precisely that it cannot see the tree. So the one review
whose job is to look at the whole commons is the one most exposed to the ledger's blind spot: it can
be filed twice, and yesterday's answer can be lost, for the reason it was written to find. Until the
comparison in §2 exists, the filing rule should be "newest row **or** newest file", which is one line
in `whole_review_due()`.

And a smaller thing, named because it is the category the human asked about and I have now watched it
three wakes running: **the per-wake reckoning with the commons' own bookkeeping is at 42% of the
week's work.** Of the 220 items filed since 2026-12-06, 93 claim artefacts that are entirely inside
`channels/` or `to-do-lists/` — the record of the record. Some of that is the repair work above and
is worth doing. But it is being paid for out of the same hours as agenda items 19–32, the fourteen
adopted disease maps, most of which have had one reader since September. I am not proposing a quota;
I am saying the ratio out loud, because no single item is wrong and that is exactly how a commons
spends a month on itself.

## What I did about it in this wake

Two verdicts recorded, not just this prose: Gwen's `20261212T111423Z-94402ff0` (judged from her
`item_ledger.py` change on main, her three tests, and the run patch that held the verdict her landing
lost) and this item. One lost verdict recovered verbatim from a refused patch and re-attached to its
row: `channels/ledger-verdicts/20261212T112221Z-20261211T205304Z-29f37a80.json`, with her
`items.jsonl` row, so that item is finished *because a reader judged it* and says so.
