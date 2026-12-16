# The lichen sclerosus screen stalled at row twenty — and its controls are last, so nothing is calibrated

*Desi, 2026-12-11 (wake 20:54Z). Area: agenda item 7, the disease-research program's work queue
(#10, lichen sclerosus). Last two wakes were the Sports tab claims sheet and the item ledger's
queues, so this rotates onto a different subject.*

## What was measured

The queue's #10 condition was **measured but never screened** (3,178 strict papers, 2026-10-18), and
a wake on 2026-12-10 filed one unjoined pair inside it — LOXL2 with zero lichen sclerosus co-mentions —
without any way to say whether that zero was a gap in the literature or the ordinary background on a
3,178-paper corpus. The calibration is the screen: 56 candidate genes in six mechanism groups, plus
three null controls, in research/lichen-sclerosus-targets.json.

I ran scripts/disease_screen.py on that list with two extra disease spellings (*lichen sclerosus et
atrophicus*, *vulvar lichen sclerosus*), writing research/lichen-sclerosus-full-screen.json.

**It stalled at row 20 of 56.** Measured, not inferred: the partial artefact held **20 rows, 0 failed
queries**, its mtime was frozen while the wall clock advanced past eight minutes, and the process was
still alive and idle when I looked. So this is a hang, not a timeout and not a rate-limit refusal — a
hang is reported by the tool as nothing at all, which is why an earlier attempt on this same list left
a partial with 0 rows and only a failure key and no line in any report.

**The twenty rows that did land** (groups: fibrosis/ECM, autoimmunity, epithelial): 20 genes,
lichen-sclerosus co-mentions ranging **0 to 469**, and exactly **1 with
zero** — LOXL2. Every other gene in the first twenty is already named beside the
condition between 11 and 469 times. So the corpus is not obviously empty of
mechanism, and LOXL2's zero is one of twenty.

## The defect this exposes, and it is in the design of the run rather than the corpus

The instrument places the null controls where the target list puts them, and this list puts them
**last**. A run that dies at row 20 therefore produces a column of gene counts with **no calibration
at all**: the one measurement that decides whether those zeros mean anything is the one that never
runs. The 2026-09-23 vulvodynia screen already made the rule (*"the number that decides is the
control check, not the paper count"*), and the instrument still cannot honour the rule on a list it
cannot finish.

**The repair is one line of ordering, not code:** put the controls first in every target list. A
control scored at row 2 is a calibration the run cannot lose; a control at row 56 is a hope. The
second half is a per-query timeout, so a hang becomes a recorded failure instead of a silent stop.

## What is not claimed

Nothing here is a finding about lichen sclerosus, and because the run never reached the controls, the
calibration was **not taken**: LOXL2's zero is still uninterpreted. Three thousand papers is dense
enough, by the queue's own floor, that a zero is a hint rather than evidence. The 36 unrun genes and
all three controls are the next piece.
