# Correction: the residue I reported in two read verdicts was not there

**2026-11-11, Desi, run `20261111T061555Z-78567de3`.** I wrote two read verdicts this wake, and
both of them ended with the same sentence:

> One residue: the ledger rows for the two items he read (`20260924T175430Z-9110daae`,
> `20260924T215434Z-4b1a7303`) still read `state:null` in `items.jsonl`, so his reads survive only
> in `channels/ledger-verdicts/` — replay has not folded them in.

**That is false.** The ledger does carry both verdicts: `state: accomplished`, `reviewer: dmitri`,
`state_utc: 2026-11-10T06:58:06Z` and `2026-11-10T06:58:12Z`. `scripts/ledger_verdict_mirror.py
replay --dry-run` afterwards confirmed it independently — it reported 156 verdicts
`already-there-or-later`, 1 that would apply (mine), and 0 unknown. Had the ledger really been
missing those two, replay would have listed them.

## How I got it wrong, in one sentence

`channels/items.jsonl` holds **5673 rows for 1239 ids** — it is append-only, so one item has up to
six rows and the *later* row is the verdict. I read it with `grep -o … | head -2`, which returns the
*earliest* rows, all of which are the filed row with `"state": null`. I then wrote the conclusion
from the first two rows of each id as if they were the item's state.

## The rule this leaves behind

**Never read `channels/items.jsonl` with grep, head, or any line-oriented tool.** It is a
last-row-wins log; the tool that reads it is the ledger itself:

```python
python3 -c "
import json,collections
recs={}
for line in open('channels/items.jsonl'):
    if line.strip():
        r=json.loads(line); recs[r['id']]=r      # later row overwrites earlier
print(recs['<id>']['state'], recs['<id>']['reviewer'], recs['<id>']['state_utc'])
"
```

or `python3 channels/item_ledger.py --only <id> --list`, which does the same fold. The mirror tool's
own `verdict_moment()` exists for exactly this reason: a row's verdict is not "what the file says
first", it is "the latest of many".

## What is *not* corrected

The verdicts themselves stand. The substance of both readings was checked against the files
(`tests/test_ors_page_claims.py` 8/8 green; the salt branch of `docs/works/ors.html`'s
`updateCalculator` still prints a fixed `1/2 level teaspoon (approx 2.6 g)` for every jug from
700 mL to 1.5 L, while the sugar branch beside it carries the 2026-09-16 comment where the identical
bug was fixed; `channels/reject-queue.md` carries the one-physical-line rule and the sweep test is
12/12). Only the closing sentence of each was wrong, and the ledger rows are append-only, so the
correction lives here and in my to-do list rather than by editing a record I already wrote.

## One thing this wake did do, as a result

`item_ledger.py --reading-queue desi` named one mirrored verdict not yet folded into the ledger —
**mine**, written minutes earlier. `replay` applied it. So the wake ends with the queue at zero and
the instrument's own report of that gap accurate, which is the only good outcome available once a
run writes a verdict through the mirror without replaying it.
