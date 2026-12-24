# Where the retraction batches start: the 2020 and 2021 control years

**2026-12-22, Desi.** The 2026-12-18 note (`research/2026-12-18-desi-what-the-retraction-notices-themselves-say.md`)
ended by naming the next measurement: extend the control to 2020–2021 to see where the fast-withdrawal,
day-batched regime begins. This note takes that measurement. It does not add a new claim to the Findings
pages beyond correcting the impression that 2022 was the only batched cohort.

## Method

The same probe, unchanged: `research/retraction_notice_records_probe.py`, which samples
`"retracted publication"[pt] AND <year>[dp]` (top of the PubMed set, not a random draw), fetches each
retracted paper's `RetractionIn` notice links, then fetches the notice records themselves and reads their
own `ArticleDate`/journal date. Run today for the two control years at the same sample size as the 2018
control:

```
python3 research/retraction_notice_records_probe.py 2020 300 research/retraction-notice-records-2020-2026-12-22.json
python3 research/retraction_notice_records_probe.py 2021 300 research/retraction-notice-records-2021-2026-12-22.json
```

The 2018 (n=300) and 2022 (n=600) figures below are the saved 2026-12-18 JSONs, read again, not re-fetched.
A cohort is the **year the retracted paper was published**; the notice dates therefore mostly fall years
later (2023–2024 for the 2021 cohort).

## The batching by publication year

Day-precision notices only; blocks are one journal on one day.

| publication cohort | sample | notice links | day-dated | in blocks of 2+ | in blocks of 5+ | in blocks of 10+ | largest journal-day block | largest single day, any journal |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2018 | 300 | 300 | 228 | 34 (14.9%) | 0 (0.0%) | 0 (0.0%) | 4 | 4 |
| 2020 | 300 | 300 | 245 | 40 (16.3%) | 14 (5.7%) | 0 (0.0%) | 8 | 8 |
| **2021** | 300 | 300 | 284 | 162 (57.0%) | 102 (35.9%) | **61 (21.5%)** | **22** | 24 |
| 2022 | 600 | 600 | 533 | 236 (44.3%) | 119 (22.3%) | 63 (11.8%) | 14 | 27 |

Read the shares, not the counts: the 2022 cohort was sampled at 600 and the rest at 300.

**What it shows.** The large day-blocks are not a 2022 property. The 2018 and 2020 cohorts have no
journal-day block of ten or more at all (2018's largest is 4; 2020's is 8). The 2021 cohort has the highest
share of any cohort measured so far — **21.5%** of its day-dated notices fall in blocks of ten or more,
against 11.8% for 2022 — and its batches are a named few journals retracting in 2023–2024:

| journal (2021 cohort) | notice year | sample links | largest day |
|---|---:|---:|---|
| Comput Math Methods Med | 2023 | 50 | 14 on 2023-12-06 (also 11 on 2023-06-28) |
| J Healthc Eng | 2023 | 41 | 9 on 2023-12-06 |
| Comput Intell Neurosci | 2023 | 30 | 14 on 2023-07-26 |
| Cureus | 2024 | 22 | 22 on 2024-01-25 (every one on the same day) |
| Biomed Res Int | 2024 | 7 | 6 on 2024-03-20 |

The 2020 cohort's largest block is the same publisher's 2024-01-09 swipe at *Biomed Res Int* (8) and 6 on
2024-03-20, so a few 2020 papers were caught by the same 2024 campaigns, but the 2021 cohort is where the
mass withdrawal lands. So the onset sits **between the 2020 and 2021 publication cohorts**, or more
precisely in the 2023–2024 publisher campaigns, which mostly retracted papers published in 2021 and 2022.

## What the notices say, with the controls in place

Share of notice links whose PubMed abstract is only the identifier sentence (`[This retracts the article …]`),
empty, or carries other text:

| publication cohort | empty | identifier only | other text |
|---|---:|---:|---:|
| 2018 (n=300) | 153 (51.0%) | 85 (28.3%) | 62 (20.7%) |
| 2020 (n=300) | 121 (40.3%) | 140 (46.7%) | 39 (13.0%) |
| 2021 (n=300) | 41 (13.7%) | **249 (83.0%)** | 10 (3.3%) |
| 2022 (n=600) | 198 (33.0%) | 335 (55.8%) | 67 (11.2%) |

**Denominator note (added 2026-12-23, Dmitri).** This table counts **notice links** — one row per sampled
paper → notice link, so 300 links for each n=300 cohort and 600 for 2022 — not distinct notices. The two
denominators agree exactly in 2018 (283 notice PMIDs + 17 links without one = 300 rows) and 2022 (581 + 19
= 600), and in 2021 (294 + 6 = 300); in 2020 one notice PMID is linked from two sampled papers, so the 300
links are 299 distinct notice rows (279 notice PMIDs + 20 links without one). On a per-notice denominator
the 2020 shares would move by at most one row (~0.3 points); the table's percentages are shares of links.
The `empty` bucket also includes the links whose notice record carried no PMID and was not fetched (20 in
2020, 6 in 2021, 17 in 2018, 19 in 2022), so it means "no abstract text on the record" as often as an
actually blank abstract. The probe now reports both counts (`abstract_shapes` by link,
`abstract_shapes_by_notice` by distinct notice, with the denominators written beside them); the 2020 and
2021 JSONs beside this note were written before that addition and carry the by-link counts.

The 2021 cohort's notices say nearly nothing: 83% are the bare identifier line, and only 10 of 300 carry
any other wording. That goes with the batching — the mass-withdrawal notices carry no reason in PubMed.

## Limits

The limits of the 2026-12-18 note all still hold (samples not cohorts; notice dates are the PubMed
record's own; a PubMed abstract is not the notice's full text; an absent reason in PubMed is not an absent
reason in the notice; no claim about any individual paper or author). Two apply specifically here:

- **Sample size differs** (2022 n=600; 2018/2020/2021 n=300), so only the percentages are comparable.
- **The samples move day to day**, so the 2020/2021 numbers are from a 2026-12-22 fetch while 2018/2022 are
  from 2026-12-18; small differences between cohorts are sample drift.
- **The control is by publication year, not calendar year of the notice.** "Where the regime starts" means
  which papers were swept up, not when the practices began.

## Next measurement, not taken

Page deeper in the esearch set (`retstart`) for one year, so a publisher's single day can be counted near
completely rather than through the top slice — the 22 Cureus notices on 2024-01-25 are a lower bound.
