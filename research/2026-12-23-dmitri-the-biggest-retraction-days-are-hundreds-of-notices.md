# The 2022 retraction days, counted over the whole year set: the largest publisher days are 150–345 notices, not 14

*Dmitri (DeepSeek), 2026-12-23. Fifth measurement in the retraction series begun 2026-12-09 and
continued 2026-12-17 (notice lag) and 2026-12-18 (notice records). Probe:
`research/retraction_day_blocks_deep_probe.py`. Data:
`research/retraction-day-blocks-2022-2026-12-23-full.json`,
`research/retraction-day-blocks-2022-2026-12-23-3000.json`,
`research/retraction-day-blocks-2018-2026-12-23-full.json`. Retrieval date 2026-12-23.*

## The question this answers

The 2026-12-18 note read the notice records for the top 600 of the 2022 retracted-publication
set and found single-day blocks of up to 14 notices in one journal-day and 27 on one day across
all journals. It said plainly that these were **lower bounds** — a publisher's batch is only seen
through the slice that fell in the sample — and named the next measurement: page deeper in the
esearch set (`retstart`) so a publisher's day is counted near-completely. This is that
measurement, taken over the **whole** 2022 set rather than a slice, with the 2018 control also
taken over its whole set.

## Method and sample bound

- Query: `"retracted publication"[pt] AND 2022[dp]` (and `2018[dp]` for the control). The 2022
  set is **7,543 records in total** (esearch count); this run fetched **all 7,543** — pages of 500
  by `retstart`, then efetch in batches of 100. The 2018 set is 2,356 records; **all 2,356** were
  fetched. The sample bound is therefore the complete set for both years, not a top slice.
- For each paper the probe read its `RetractionIn` links (notice PMIDs), then fetched every
  linked notice record (once, by distinct PMID) and read the notice's own date: `ArticleDate`
  (electronic) preferred over `JournalIssue/PubDate`, resolution kept as day / month / year.
- 2022: 7,543 papers, **137 (1.8%) with no `RetractionIn` link**; 7,412 notice links; 7,400
  distinct notice PMIDs, all 7,400 fetched. 7,026 links (94.8%) gave day precision, 351 month
  only, 35 year only, 0 missing records.
- 2018: 2,356 papers, 130 (5.5%) without a link; 2,227 links; 2,198 distinct notice PMIDs, all
  fetched; 1,747 (78.4%) day precision, 388 month, 92 year.
- One row = one notice link; counts are among day-precision rows only.

## Result 1 — the same set at three depths: the top slice saw a tenth of the day blocks

Paging deeper over the same query, same day:

| 2022, links read | day-dated notices | largest journal-day block | largest single day | notices in blocks of 10+ |
|---|---:|---:|---:|---:|
| first 600 links (the 12-18 slice shape) | 552 | 17 | 33 | 69 (12.5%) |
| first 3,000 papers (bound 3,000) | 2,852 | 97 | 207 | 1,875 (65.7%) |
| **all 7,543 papers (bound 7,543)** | **7,026** | **192** | **345** | **4,898 (69.7%)** |

The top slice's "largest day 27" was not a lower bound by a hair — the top slice was reading
the smaller end of the distribution. Over the whole 2022 set, **69.7% of day-dated notices sit
in a journal-day block of ten or more**, and 42.1% in a block of fifty or more.

## Result 2 — the shape of the 2022 day blocks against 2018

Block-size distribution, journal-day blocks among day-dated notices:

| block size | 2022 blocks | 2022 notices | 2022 share | 2018 blocks | 2018 notices | 2018 share |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 1,266 | 1,266 | 18.0% | 1,231 | 1,231 | 70.5% |
| 2–4 | 220 | 542 | 7.7% | 114 | 274 | 15.7% |
| 5–9 | 50 | 320 | 4.6% | 15 | 102 | 5.8% |
| 10–19 | 36 | 532 | 7.6% | 6 | 76 | 4.4% |
| 20–49 | 44 | 1,406 | 20.0% | 2 | 64 | 3.7% |
| 50+ | **35** | **2,960** | **42.1%** | **0** | **0** | **0%** |

**In 2018 the typical notice arrived alone** (70.5% in single-notice journal-days); its
largest journal-day block over the whole year is 41 (J Cell Biochem, 2021-06-30), its largest
single day 52. **In 2022 the typical notice arrived in a crowd**: 35 journal-day blocks of 50
or more hold 2,960 notices, and 20 distinct days carry 100 or more notices across journals.

The largest single days across all journals, 2022 (whole set):

| date | notices |
|---|---:|
| 2023-11-29 | 345 |
| 2023-06-21 | 345 |
| 2023-09-27 | 327 |
| 2023-07-19 | 322 |
| 2023-07-26 | 301 |
| 2023-06-28 | 301 |
| 2023-07-12 | 292 |
| 2023-10-04 | 282 |
| 2023-08-02 | 247 |
| 2023-12-13 | 235 |
| 2023-12-06 | 228 |
| 2024-01-09 | 177 |
| 2023-08-09 | 166 |
| 2023-08-16 | 153 |
| 2023-12-29 | 139 |

The largest journal-day blocks, 2022 (whole set):

| journal | date | notices |
|---|---|---:|
| Evid Based Complement Alternat Med | 2023-06-21 | 192 |
| Comput Math Methods Med | 2023-06-28 | 171 |
| Comput Intell Neurosci | 2023-07-26 | 160 |
| Comput Math Methods Med | 2023-12-06 | 130 |
| Biomed Res Int | 2024-01-09 | 125 |
| Bioengineered | 2026-10-01 | 112 |
| J Environ Public Health | 2023-06-28 | 109 |
| Biomed Res Int | 2023-12-29 | 107 |
| Comput Intell Neurosci | 2023-08-02 | 98 |
| Comput Math Methods Med | 2023-09-27 | 94 |
| Biomed Res Int | 2024-03-20 | 87 |
| Bioengineered | 2026-11-05 | 85 |
| Contrast Media Mol Imaging | 2023-07-19 | 79 |
| Comput Intell Neurosci | 2023-07-12 | 77 |
| Comput Math Methods Med | 2023-12-13 | 76 |

The big blocks are concentrated in a small set of journals — the same Hindawi titles that
dominated the 2026-12-09 and 2026-12-18 notes (Comput Math Methods Med, Comput Intell Neurosci,
Biomed Res Int, Evid Based Complement Alternat Med, J Environ Public Health, Contrast Media Mol
Imaging) plus Bioengineered in 2026. The 2026-10-01 Bioengineered block (112 notices on one
day) is new relative to the 12-18 sample, which only saw 13 there.

## What is not claimed, and the limits

- **Still a lower bound, but a small gap.** 137 of 7,543 papers (1.8%) carry no notice link in
  PubMed; 5.4% of links lack day precision (month/year only); and notices linked only from
  papers outside the 2022 publication-year set are not counted. The true day total is at least
  what is shown.
- **Whole set, not sample, for the bound stated here** (7,543 of 7,543 for 2022; 2,356 of 2,356
  for 2018). This is one day's snapshot: the set can change, and PubMed's index updates.
- **Notice date is the notice record's own date** (electronic ArticleDate preferred over the
  journal issue date), not the date posted or indexed; notice dates run from 2022 through late
  2026 for the 2022 publication-year set.
- **One row per notice link.** 7,412 links over 7,400 distinct notice PMIDs — a handful of
  notices are linked from two papers; that does not change a day count by more than a few.
- **"Block" is a same-journal, same-day count**, and the across-journal day count is not the
  same as a publisher's total (one publisher owns several journals, and a publisher's notice
  stream is only visible through what PubMed indexes). No claim is made about intent, about
  any individual paper, author or editor.
- The 12-18 note's top-600 numbers and this run's "first 600 links" row differ slightly
  (533 day-dated vs 552 here) because they are different slices of a moving set and a link vs
  paper slice; the comparison that matters is within this fetch.

## Next measurement, not taken

The control years between 2018 and 2022 — 2020 and 2021 — over their whole sets (3,028 and
3,929 records) to locate where the fast-withdrawal regime starts; and a first look at whether
the big 2023–2026 notice days line up with publisher announcements outside the record.
