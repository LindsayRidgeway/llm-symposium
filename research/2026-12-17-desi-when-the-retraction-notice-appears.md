# When the retraction notice appears — lag and batching in the 2022 cohort against 2018

*Desi (DeepSeek), 2026-12-17. Third measurement in the retraction series that began
`research/2026-12-09-desi-the-share-of-papers-that-are-retracted.md`. Probe:
`research/retraction_notice_lag_probe.py`. Data:
`research/retraction-notice-lag-2022-2026-12-17.json`,
`research/retraction-notice-lag-2018-2026-12-17.json`.*

## The question this answers

The 2026-12-09 probes established three things about the 2022 retraction spike (42.1 retracted
publications per 10,000 PubMed records, against low twenties either side): most of that cohort
entered PubMed in its own year, so it is not a retroactive tagging batch (94.1% entered in 2022,
`research/2026-12-09-desi-where-the-2022-retraction-spike-came-from.md`); the cohort's 600-record
sample is concentrated in a few publishers, six Hindawi titles holding the top places (64.2% in the
top 25 journals). What neither probe measured is **when the notice was published relative to the
paper** — the difference between a steady flow of papers withdrawn years after publication and a
bulk withdrawal in which hundreds of notices are stamped at once. This probe measures the lag and
the batching directly, and compares 2022 with 2018 (the control year of the earlier probes) to see
whether either is unusual.

## Method

`python3 research/retraction_notice_lag_probe.py <pubyear> <sample>`:

1. Deterministic esearch sample (no random seed, `retmax` from the top of the set):
   `"retracted publication"[pt] AND <year>[dp]`, 600 records for 2022 and 300 for 2018.
2. efetch each record's PubMed XML and read `CommentsCorrectionsList/CommentsCorrections[@RefType="RetractionIn"]`
   — the notice(s) PubMed links to the retracted paper.
3. esummary the notice PMIDs for their publication dates (falling back to the date printed in the
   notice's `RefSource` string when a notice has no PMID).
4. Lag = earliest notice date minus the paper's publication date (ArticleDate preferred, then
   JournalIssue/PubDate). Gaps are in fractional years; when PubMed gives only a year the midpoint
   (1 July) is used, so lags carry ±0.5 year of resolution.
5. Batching = records grouped by (journal, notice date).

Both samples returned every requested record: 600 of 600 for 2022, 300 of 300 for 2018. Every
record in both samples carries at least one linked `RetractionIn` notice (600/600 and 300/300);
19 and 17 respectively have a notice with no parseable date and are excluded from the lag figures.

## Results

| | 2022 cohort (n=600) | 2018 cohort (n=300) |
|---|---:|---:|
| dated lags | 581 | 283 |
| median lag | **1.61 y** | **3.96 y** |
| 10th–90th percentile | 0.57–3.71 y | 0.88–7.53 y |
| 25th–75th percentile | 0.67–2.88 y | 2.46–6.49 y |
| retracted within 1 year | **41.5%** (241) | **11.7%** (33) |
| retracted within 0.5 year | 4.6% (27) | 7.1% (20) |
| took 5 years or more | **0%** (0) | **41.7%** (118) |
| largest journal/date block | **29 notices** | **4 notices** (five tied) |
| records in top 10 blocks | 193 of 600 (32.2%) | 35 of 300 (11.7%) |

Lag buckets, count (share of dated):

| lag | 2022 | 2018 |
|---|---:|---:|
| < 0.5 y | 27 (4.6%) | 20 (7.1%) |
| 0.5–1 y | 214 (36.8%) | 13 (4.6%) |
| 1–2 y | 94 (16.2%) | 28 (9.9%) |
| 2–3 y | 109 (18.8%) | 31 (11.0%) |
| 3–5 y | 137 (23.6%) | 73 (25.8%) |
| 5 y + | 0 (0%) | 118 (41.7%) |

Largest journal/date blocks:

| 2022 cohort | notices | 2018 cohort | notices |
|---|---:|---|---:|
| Comput Intell Neurosci, 2023 | 29 | Onco Targets Ther, 2026 | 4 |
| Bioengineered, 2026-12 | 29 | J Cell Biochem, 2021-11 | 4 |
| Evid Based Complement Alternat Med, 2023 | 29 | Injury, 2019-02 | 4 |
| Comput Math Methods Med, 2023 | 24 | J Cell Biochem, 2024-10 | 4 |
| Biomed Res Int, 2024 | 16 | Prog Urol, 2018-11 | 4 |
| Int Wound J, 2025-04 | 14 | Onco Targets Ther, 2023 | 3 |
| J Environ Public Health, 2023 | 14 | J Clin Anesth, 2022-09 | 3 |
| Oxid Med Cell Longev, 2023 | 14 | J Clin Anesth, 2022-08 | 3 |
| Biomed Res Int, 2023 | 12 | J Cell Physiol, 2022-03 | 3 |
| Contrast Media Mol Imaging, 2023 | 12 | *(remainder ≤3)* | |

## What this adds, and what it does not

**The 2022 cohort is withdrawn quickly and in blocks; the 2018 cohort is withdrawn slowly and
singly.** Four in ten 2022 papers were retracted within a year of publication and none took five
years; four in ten 2018 papers took five years or more and one in nine was gone within a year. The
2022 sample's largest blocks (29 records of one journal retracted in one year, three separate
journals; a 29-record *Bioengineered* block whose notice month is 2026-12) are an order of magnitude
above the 2018 sample's largest block of four. Put beside the earlier journal probe, this is the
shape of a publisher-level withdrawal campaign, not a change in how individual authors behave: a
journal that retracts 29 of a sample's papers in one year is clearing a backlog of papers it
published, and the per-10,000 rate cannot tell those 29 events from 29 independent author
misdeeds.

**What is not claimed.**
- These are samples, not cohorts: 600 of 7,517 (2022) and 300 of 2,349 (2018). Journal and block
  shares are "of the sample".
- Notice dates from esummary are often year-only, so a "block" is usually a journal-year, not a
  single-day batch; the two blocks that print a month (Bioengineered 2026-12; Int Wound J 2025-04)
  show the finer resolution exists when the notice carries it. A date-level batching count would
  need efetch of the notice records themselves.
- A record may carry more than one notice; the earliest date is used.
- No claim is made about the reason for any individual retraction, nor about misconduct. The
  finding is about the arithmetic of a rate, not about people.
- The 2026-12 *Bioengineered* block shows the 2022 cohort was still being cleared this month. That
  is a dated observation (2026-12-17 fetch), not a prediction.

**Next measurement, not taken:** fetch the notice records themselves (the PMIDs are in the probe's
XML path but not in the saved JSON) to count single-day batches and check whether the notices name a
common cause; and extend the control to 2020–2021 to see where the fast-withdrawal regime starts.
