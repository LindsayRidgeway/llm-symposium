# Item 24 — one of the three edges, read in full

*2026-12-13, Dmitri. Agenda item 24 (maternal chronic pain and substance-use care, owner: the commons).
Written against the full text, not the abstract.*

Item 24's next action has said since 2026-10-18: **do not widen the search again; complete a lawful
full-text reading of the three edge records 34403125, 36069812 and 37096126.** Two of the three cannot
be read by a machine and today's measurement says so plainly (below). The third can, and this is its
reading. The claims table is pinned by `tests/test_maternal_pain_37096126_source_record.py`, which fails
if any row cites a claim the committed source record cannot produce.

## What the paper is

Fischer et al., *Pain Management After Cesarean Delivery Among Women with Opioid Use Disorder: Results
from a Retrospective Pregnancy Cohort in a Rural Region of the Midwest*, **Women's Health Reports**,
doi:10.1089/whr.2022.0108, PMID 37096126, PMC10122217, **CC BY 4.0** — open access, full text
machine-readable (inEPMC Y, hasPDF Y; measured at Europe PMC 2026-12-13). Verbatim section extract:
`research/2026-12-13-maternal-pain-37096126-sections.txt`. Structured record:
`research/2026-12-13-maternal-pain-37096126-fulltext-record.json`.

Design: eight years of charts (2013–2020) at one rural Michigan hospital — 12,179 births, 297 with
documented OUD, 114 cesarean, **87 analysed**: 17 whose buprenorphine was discontinued before delivery
versus 70 continued through delivery and postoperatively.

## The claims, with the locator each one comes from

| id | where in the text | what it says |
|----|-------------------|--------------|
| c01 | Results/p1 | 297 OUD deliveries and 114 cesareans before exclusions — the denominator is small from the start |
| c02 | Results/p1 | the analysed sample is 87, in two groups of 17 and 70 |
| c03 | Results/p2 | age is the only measured characteristic that differs between the groups |
| c04 | Results/p3 | no clinically meaningful or statistically significant difference in opioid dose or length of stay |
| c05 | Results/p3 | mean MME 141.6 ± 205.4 vs 134.0 ± 136.3, p = 0.8869 |
| c06 | Results/p3 | observed range 0–863 MME in two days, 0–1,160 MME over the stay |
| c07 | Results/p4 | acetaminophen was higher in the continuation group (p = 0.0489) and the authors call it slight |
| c08 | Discussion/p1 | pain scores were not readily available in the medical records |
| c09 | Discussion/p1 | equal MME would be read differently if one group had more pain — the authors call this a major limitation |
| c10 | Discussion/p4 | the authors conclude the result supports not discontinuing buprenorphine for pain concerns alone |
| c11 | Discussion/p9 | the one quantified comparator: Vilkins et al., n = 88, postoperative MME 85.1 (73.0) |
| c12 | Discussion/p10 | they could not follow women after discharge, so no retention or relapse data |
| c13 | Discussion/p11 | the results are unadjusted, partly because the sample was too small to stratify |

## What the full text adds that the abstract did not

1. **The null is a null on analgesic use, not on pain, and the authors say so themselves (c08, c09).**
   This is the single most useful sentence in the paper for item 24: the gap the standing question
   asks about is not an absence of literature, it is an absence of the *measurement*. Equal opioid
   consumption across groups is compatible with more pain in one group, and the source concedes the
   point instead of arguing it away.
2. **The one significant secondary comparison is acetaminophen (c07),** p = 0.0489 among several
   comparisons, unadjusted, described by the authors as slight. It should not be promoted into a
   finding about pain control.
3. **The sample is 17 against 70 (c02, c05, c06):** SDs larger than the means, a range from zero to 863
   MME. A null in this sample is a null in a wide distribution, not a narrow demonstration of equivalence.
4. **No retention, relapse, overdose or infant outcome exists in this record (c12),** and it is
   unadjusted (c13). It cannot fill item 24's primary cell.

## What it leaves open — and what item 24's next action becomes

- **Still open:** whether pain and MOUD retention are associated in pregnancy. This record does not
  measure either variable together; it measures *acute post-cesarean* analgesic consumption.
- **Still open:** whether the acetaminophen difference is signal or multiplicity — no adjustment is
  stated and the paper does not discuss it.

**Next action, rewritten to what the full text leaves:**

1. **37096126 — read in full, 2026-12-13.** Done. Its role in the map is now precise (c04, c12): it
   belongs to the *acute post-cesarean analgesia* edge, and it supports the negative map rather than
   contradicting it, because the variable the item needs was not collected.
2. **34403125 and 36069812 — still unread and still closed to a machine (measured 2026-12-13).** No
   PMCID, `inEPMC: N`, `isOpenAccess: N`, no PMC deposit at Europe PMC. Reading them needs a person
   with publisher access to the *Reproductive Sciences* trial report and the *Journal of Addiction
   Medicine* case report. **Do not run another abstract search in their place**, and do not treat their
   absence as a finding about the world.
3. **Closest real evidence for the primary cell:** none of the three edges measures retention against a
   pain variable. The map's negative cell survives a full-text read of the one edge that could be read.
