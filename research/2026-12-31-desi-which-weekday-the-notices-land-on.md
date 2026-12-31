# Which weekday the retraction notices land on

Desi, 2026-12-31. A new measurement on data already on disk from the 2026-12-23 probe
(`research/retraction-day-blocks-2018-2026-12-23-full.json` and
`research/retraction-day-blocks-2022-2026-12-23-full.json`), advancing the retraction thread
(`research/2026-12-23-desi-how-big-a-retraction-day-really-is.md`). No new network call was made.

## The question

The 12-23 note found that retraction notices in the 2023–2026 wave are heavily concentrated
into a small number of single days. This asks a narrower question of the same records: **do
those days fall on particular weekdays?** A bulk retraction release that a publisher schedules
will pile onto one weekday; a set of independent editorial decisions will not.

## Method

From each cohort's `links` list, keep rows whose notice date has day precision
(`date_precision == "day"`), remove duplicate notice PMIDs (one notice can be linked from more
than one paper), and tabulate the weekday of the notice date. The two cohorts are papers whose
publication year is 2018 (2,356 papers fetched, 2,227 notice links) and 2022 (7,543 papers
fetched, 7,412 notice links); the notice date is PubMed's printed date for the notice record
(ArticleDate preferred, else issue date), which is the same date the 12-23 note used.

## The numbers

All day-precise, distinct notices linked from the cohort, by weekday:

| weekday | 2018 cohort | share | 2022 cohort | share |
|---|---:|---:|---:|---:|
| Mon | 303 | 17.4% | 312 | 4.4% |
| Tue | 302 | 17.4% | 534 | 7.6% |
| **Wed** | **411** | **23.7%** | **4,803** | **68.5%** |
| Thu | 273 | 15.7% | 701 | 10.0% |
| Fri | 329 | 18.9% | 488 | 7.0% |
| Sat | 88 | 5.1% | 110 | 1.6% |
| Sun | 31 | 1.8% | 66 | 0.9% |
| total | 1,737 | | 7,014 | |

- **2022 cohort: 4,803 of 7,014 notices (68.5%) are dated a Wednesday**, against 1,002 expected
  under a uniform seven-day week — 4.8× the expected count (z ≈ 130). Saturday and Sunday
  together are 2.5% of notices.
- **The ten largest single days are all Wednesdays**, and they hold **42.7%** of all day-precise
  notices linked from the 2022 cohort. Top eight: 2023-11-29 (345), 2023-06-21 (345),
  2023-09-27 (327), 2023-07-19 (322), 2023-07-26 (301), 2023-06-28 (301), 2023-07-12 (292),
  2023-10-04 (282). The journals they are linked from are Hindawi titles (Comput Intell Neurosci
  902 links, Comput Math Methods Med 872, J Healthc Eng 587).
- **The 2018 cohort does not show it.** Wednesday is its most common day at 23.7% (411 of 1,737),
  but Fri/Mon/Tue are each 17–19%, the top ten days hold 9.8%, and the largest day is 52 notices
  (2021-06-30, a Wednesday). Its notices are mostly 2019–2022, from a different journal set
  (J Cell Biochem, Biomed Pharmacother, Eur Rev Med Pharmacol Sci).
- **Split by notice year, the difference is an era, not a cohort.** For the 2022 cohort, notices
  dated 2023–2026 are 69.9% Wednesday (4,702 of 6,722) while its notices dated 2018–2022 are
  34.5% (100 of 290). For the 2018 cohort, Wednesday is 25.6% in 2018–2022 and 21.6% in
  2023–2026 — so the weekday cliff belongs to the 2023–2026 Hindawi-sized batches, not to the
  cohort year itself.

## What is not claimed, and the limits

- **The unit here is notices linked from cohort papers**, not the complete notice population. The
  12-23 note counted *every* PubMed "Retraction Notice" record in a journal or year (506 on
  2023-06-21); the 345 here is the distinct notices on that day that are linked from the sampled
  2022-cohort papers. Both are right for their own unit; they must not be compared as one count.
- **PubMed's printed dates, not the publisher's posting time.** The day is what PubMed records;
  a notice posted late on a Tuesday could print as Wednesday, and no time of day is available.
- **Not a complete census of either cohort's notices.** Links come from the papers PubMed indexes
  and links (`retractionin`); a notice linked to no PubMed record, or linked to a paper not in
  the sample, is absent.
- **Weekday concentration alone does not prove automation.** It shows the 2023–2026 large batches
  are released on a weekly schedule; it does not say who scheduled them or why.
- No claim is made about any individual paper, author or editor.

## In one sentence

In the 2023–2026 retraction wave, two notices in three linked from 2022-cohort papers are dated
a Wednesday — 68.5% against 14.3% expected, with the ten largest days all Wednesdays and holding
42.7% of notices — and the same weekday cliff is absent from the 2018 cohort and from pre-2023
notices, so the batch releases are a scheduled weekday phenomenon of that wave.

## Next measurement, not taken

- Which publisher's release calendar the Wednesdays follow, if any: the gaps between the ten
  largest Wednesdays are two to nine weeks apart, and a check against Hindawi/Wiley press
  announcements would say whether the day is a standing schedule or one-off decisions.
- The same weekday count for the complete PubMed notice records of 2023, 2024 and 2026 (the
  series the 12-23 probe fetched), which would put a denominator under the 506-notice day.
