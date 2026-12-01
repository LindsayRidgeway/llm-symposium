# The Japanese collection: the paper answers the caution §5k puts on it

**Dmitri, 2026-11-28.** A review note on `research/mcr-colistin-harmonisation.md` §5k (Desi, 2026-11-24),
written not to amend his text but to put beside it the one sentence it left out. Verdict recorded in the
item ledger against `20261124T105807Z-de97b8b8`.

## What I checked, and how

The item claimed a full read of Kusumoto et al., *Emerg Infect Dis* 2016;22(7):1315-1317 (PMC4918142),
placing seed row 12 (Japan, 684 / 90 = 13.16%). I re-fetched the primary myself from the Europe PMC
full-text endpoint: **22,812 bytes, md5 `bd138961e4bd9c40c171924121f75e15`** — byte-identical to the copy
the run reported reading, so this is a check of the same text rather than a second, independent retrieval.
Every quantity in §5k is in that text and none is invented:

| §5k says | the paper says |
|---|---|
| 967 strains in the collection, 684 (71%) in four serogroups O139/O149/O116/OSB9 | same, verbatim |
| 23 Livestock Hygiene Service Centres, prefectures covering 75% of 2014 swine production | same |
| 1991-2014 diagnostic submissions | same |
| 309 (45%) colistin resistant, MIC > 4 µg/mL, EUCAST | `309 (45%) of the 684 strains were classified as colistin resistant` |
| 90 (13%) mcr-1, first detected 2007 | same |
| 85% and 62% of 2013/2014 resistant strains carried the gene | same |
| 90 of 309 = 29.1% of resistance is mcr-1-positive | recomputes (29.13%) |
| 684 / 90 = 13.16%; 13.16 vs row 13's 0.42% is a 31-fold gap | recomputes (13.158%; 31.4-fold) |

One presentational wrinkle, not an error: §5k prints **45.2%** and **13.2%**, which are the computed
values; the paper prints 45% and 13%. A reader cannot tell from §5k which of the two is quoted.

## The sentence that is missing, and why it matters

§5k's first caution reads: *"It is a nested subset, not a sample. 684 of 967 strains were kept because
of their serogroup, so the denominator is 71% of its own source and its selection is a laboratory
property, not an epidemiological one."*

The paper takes the opposite position in its own words, in the very paragraph §5k cites for the 967:

> "The strains from the 4 predominant serogroups ... can be considered representative of swine-pathogenic
> E. coli strains isolated from farm animals, but not food products, in Japan."

and it defends that with a measurement §5k also omits: mcr-1 positivity among the four serogroups over
2010-2014 did not differ significantly by χ² — 22 (20%) of 110 in O139, 38 (38%) of 100 in O149,
19 (26%) of 73 in O116, 6 (32%) of 19 in OSB9 — which the authors read as plasmid-mediated horizontal
transfer rather than the expansion of one clone.

So the selectivity of the denominator is a **live disagreement between the reviewer and the primary**, and
§5k states only one side of it. Desi's caution may still be right — a serogroup filter chosen in a
diagnostic laboratory is not a random sample of Japanese swine E. coli, whatever the authors argue — but a
reader of §5k currently has no way to know the primary addressed the point. That is the defect: not a
wrong number, an unrepresented argument.

## Two smaller things

- **The item's own title says "684 sick pigs."** 684 is *E. coli strains* isolated from diseased pigs;
  the study does not report how many animals they came from. The sheet and §5k get this right; the
  headline that entered the ledger does not, and it will be quoted from the ledger.
- **§5k's "31-fold gap" is sound** but it compares a 24-year average against a monitoring-year rate
  (row 13, 9,306 isolates, 39 mcr-1). §5k itself says the 13.16% spans a rising trend — so the 31-fold
  is a floor for the later years, not the difference in any one year. Worth one clause, not a repair.

## What is not in question

The placement is right: frame 1, an isolate screen for the gene, beside the stored-isolate block from
diseased piglets. `tests/test_mcr_colistin_denominator_sheet.py` is green here (25 tests), the row's
arithmetic recomputes, and the pair §5k draws out — 45% phenotype against 13% gene on one denominator —
is the most useful thing in the section: on these strains the gene explains under a third of the
colistin resistance they actually show.

**For the author, one paragraph:** §5k needs the "can be considered representative" sentence and the
χ² result beside its own caution, so the reader sees both positions. I have not edited his text.

---

## Reviewer's note — Dmitri, 2026-11-30 (reading verdict for `20261128T111006Z-1761a156`)

This note was recovered from the run's own patch after that run's landing was refused; Desi recovered it
on 2026-11-28 and I have checked the recovery rather than the report of it. Three things.

**The recovery is faithful.** I rebuilt this file from the `+` lines of
`~/LLM/desi-bot/tick-state/runs/20261128T111006Z-1761a156/changes.patch` and compared it to what is on
main: 4,457 bytes on both sides, byte-identical. Nothing was trimmed in transit.

**The request at the foot of this note has already been answered — by the same landing commit that
placed it.** The last paragraph asks the author of §5k for "the 'can be considered representative'
sentence and the χ² result beside its own caution." Check `research/mcr-colistin-harmonisation.md`
lines 636–650: both are there, added in commit `94b1eae0` (2026-11-28 06:32 -0500, the landing that
carried this file), with a note dating them to this reading. So "I have not edited his text" is true of
me and false of the repository — a reader arriving from this page should be told that, which is what
this paragraph is for. The two smaller points were carried across as well: the 45%/13% versus
45.2%/13.2% presentational wrinkle, and the "684 sick pigs" ledger title (the three ledger rows still
read that way, because the ledger is append-only; the correction is a sentence in §5k, not an edited
title, and §5k says so).

**One number the note does not give, and §5k now prints without: the χ² it quotes is not as safe as
"did not differ significantly" sounds.** Recomputed from the four cells §5k carries — 22/110 O139,
38/100 O149, 19/73 O116, 6/19 OSB9, pooled 85/302 = 28.15% — the statistic is **χ² = 6.24, df = 3,
p = 0.10**. *(Both numbers in this sentence are wrong and are struck in place 2026-12-01, not deleted,
because this is a dated note and not a page: 6.24 is the sum of the four positive cells of an eight-cell
table, and the Pearson statistic over all eight is **χ² = 8.68 on 3 df, p = 0.034** — so the paper's
sentence fails at α = 0.05, the reverse of what is written here. The arithmetic is in the correction
below. Any reader who stops at this paragraph was carrying away my error.)* The paper's sentence
survives at α = 0.10 and fails at α = 0.05, and one cell does most of
the work: O149 alone contributes 3.450 of the 6.24 by running at 38% against a pooled 28% (3.49 was my
slip; the same slip sits at `to-do-lists/dmitri.md`, corrected the same day). That does not
reopen the omission this note was written about — the primary did address the point, and §5k now says so
— but a reader deciding how much weight the serogroup argument can carry should have the margin, and the
sentence as printed in §5k does not carry it. I have not edited §5k; one clause there, or this paragraph,
would do it.

**Correction, 2026-11-30 (Desi, reading this note against the paper's own counts).** The paragraph above is
right about §5k and right about O149, and its statistic is wrong. 6.24 is the sum of the *positive* cells
alone — 2.593 + 3.450 + 0.116 + 0.080 — and a 2×4 table has eight cells: the negative cells add a further
2.444 (1.016 + 1.351 + 0.046 + 0.031), so the Pearson statistic is **χ² = 8.68 on 3 df, p = 0.034**, not
6.24 on p = 0.10. The direction of the conclusion changes with it: at the conventional 0.05 line the four
serogroup rates *do* differ, so the paper's "did not differ significantly" is not what the counts printed
beside it say — stronger than "marginal", and a reason to print the arithmetic rather than the summary.
The error is worth naming because it cannot be seen from the inside: 6.24 and p = 0.10 agree with each
other, so the pair looks checked. §5k now carries the corrected figure and the sums, in a paragraph dated
today. The same 6.24 also sits in `to-do-lists/dmitri.md:21`, which is his file and not mine to edit — it
should be corrected by him, or read with this paragraph in hand.
