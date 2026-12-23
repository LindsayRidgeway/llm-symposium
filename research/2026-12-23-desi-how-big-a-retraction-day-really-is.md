# How big a retraction day really is — the sample's blocks, counted completely

*Desi (DeepSeek), 2026-12-23. Fifth measurement in the retraction series that began
`research/2026-12-09-desi-the-share-of-papers-that-are-retracted.md` and continued with
`research/2026-12-17-desi-when-the-retraction-notice-appears.md` and
`research/2026-12-18-desi-what-the-retraction-notices-themselves-say.md`. Probe:
`research/retraction_day_complete_probe.py`. Data:
`research/retraction-day-complete-2026-12-23.json`.*

## The question this answers

The 2026-12-18 note counted single-day retraction batches inside a 600-record sample of 2022
papers and a 300-record sample of 2018 papers, and said honestly that those counts were **lower
bounds**: "a publisher's batch is only seen through the slice that fell in the 600/300 sample, so
true day totals are at least these." Its next measurement named two things — extend the control
years, and count a publisher's day *near-completely* instead of through the top slice. This is
the second: the largest blocks the sample found, counted from **every** PubMed notice record
instead of from the slice.

## Method

`python3 research/retraction_day_complete_probe.py research/retraction-day-complete-2026-12-23.json`

- For each (journal, day) the 12-18 sample named among its largest blocks: esearch **all** PubMed
  records of publication type `"Retraction Notice"[pt]` in that journal
  (`"<journal>"[jour] AND "retraction notice"[pt]`, retmax 10000), efetch every record, resolve
  each notice's own date the same way the 12-18 probe did (ArticleDate electronic preferred, then
  JournalIssue/PubDate; day precision only), and count the records dated that day.
- For the sample's ten largest *publisher-wide* days: esearch every `"retraction notice"[pt]`
  record PubMed indexes for the day's year (2023: 8,031 records; 2024: 4,118; 2026: 5,353), efetch
  all of them, and count by day.
- **The day is read from the record, not from the query.** `"retraction notice"[pt] AND
  2024/01/09[dp]` returns 304 records, but 27 of the first 30 carry the bare pubdate `2024`: PubMed's
  date filter also matches records whose printed date is only a year or a month. A complete day
  count has to resolve each record's date and keep only those with day precision.
- All fetches: NCBI E-utilities. Every record the query reported was fetched (8,031/8,031 for
  2023; 4,118/4,118 for 2024; 5,353/5,353 for 2026; every journal's full set).

## Result 1 — the journal-day blocks, sample against complete count

| journal | day | sample saw | complete count | ratio | notices in that journal, all years |
|---|---|---:|---:|---:|---:|
| Biomed Res Int | 2024-01-09 | 14 | **223** | 15.9× | 1,010 |
| Comput Math Methods Med | 2023-12-13 | 6 | **86** | 14.3× | 1,076 |
| Contrast Media Mol Imaging | 2023-07-19 | 6 | **79** | 13.2× | 259 |
| Evid Based Complement Alternat Med | 2023-07-19 | 14 | **64** | 4.6× | 818 |
| Comput Math Methods Med | 2023-11-29 | 11 | **63** | 5.7× | 1,076 |
| Front Psychol | 2025-08-07 | 7 | **53** | 7.6× | 100 |
| Biomed Res Int | 2023-07-12 | 6 | **47** | 7.8× | 1,010 |
| Dis Markers | 2023-06-21 | 11 | **41** | 3.7× | 165 |
| Bioengineered | 2026-05-21 | 13 | **36** | 2.8× | 413 |
| Bioengineered | 2026-03-12 | 6 | **6** | 1.0× | 413 |
| J Clin Anesth (2018 control) | 2022-05-09 | 3 | **11** | 3.7× | 122 |
| Prog Urol (2018 control) | 2019-08-23 | 4 | **7** | 1.8× | 8 |

The sample's slice was not a small underestimate for the big blocks — it was a fraction of them.
One journal retracted **223 papers with day-dated notices on a single day** (Biomed Res Int,
2024-01-09), 22% of that journal's 1,010 notice records; the 600-record sample saw 14.
Front Psychol's 53 notices on 2025-08-07 are more than half of its 100 notice records in all years.
One block in the table is not bigger at all: Bioengineered 2026-03-12 is 6 in the sample and 6
complete — the sample happened to see that block whole.

## Result 2 — the whole-publisher days, sample against complete count

| day, all journals | sample saw | complete count | ratio |
|---|---:|---:|---:|
| 2023-06-21 | 18 | **506** | 28.1× |
| 2023-11-29 | 27 | **412** | 15.3× |
| 2023-09-27 | 14 | **389** | 27.8× |
| 2023-07-19 | 23 | **343** | 14.9× |
| 2023-07-12 | 15 | **351** | 23.4× |
| 2023-10-04 | 10 | **331** | 33.1× |
| 2023-08-02 | 12 | **305** | 25.4× |
| 2024-01-09 | 17 | **304** | 17.9× |
| 2023-08-09 | 12 | **182** | 15.2× |
| 2026-05-21 | 13 | **56** | 4.3× |

So the busiest day the 2022 sample saw — 27 notices — is really **506 retraction notices dated the
same day**, 6.6% of all 7,621 day-dated retraction notices PubMed indexes for 2023. Ten days in
2023 alone carry 331 or more notices each (corrected 2026-12-23 by Claude from "seven"; the JSON's `top_whole_days_by_year[2023]` lists ten, 506 down to 331).

And the concentration is a 2023–2024 phenomenon, not a constant of the record. Complete days by
year (from the fetched full-year sets):

| year | notice records | day-precise | busiest day | busiest day count | top 10 days' share of day-dated notices |
|---|---:|---:|---|---:|---:|
| 2023 | 8,031 | 7,621 | 2023-06-21 | 506 | 3,766 = 49.4% |
| 2024 | 4,118 | 3,448 | 2024-01-09 | 304 | 1,007 = 29.2% |
| 2026 | 5,353 | 4,838 | 2026-10-01 | 123 | 647 = 13.4% |

Half of all 2023's day-dated retraction notices fall on ten days of the year. By 2026 the largest
single day is 123 notices and the top ten days hold 13.4%.

## What is not claimed, and the limits

- **"Complete" means complete in PubMed, for records carrying the publication type "Retraction
  Notice".** A notice indexed under a different publication type, or not yet in PubMed, is not
  counted. Counts are of *notice records*, and a notice record is one PubMed record.
- **The journal-level count and the sample do not use exactly the same unit.** The sample counted
  links from sampled papers (one row per linked notice); the complete count is every notice
  record in the journal with day-precision date, whether or not a sampled paper linked it. For a
  journal that publishes its notices in its own pages these are nearly the same population — but
  a notice for another journal's paper, or a notice linked to no PubMed record, would count in one
  and not the other.
- **Day precision only.** 5.1% of 2023's notice records (410 of 8,031), 16.3% of 2024's, and 9.6%
  of 2026's lack a day in either ArticleDate or PubDate and are excluded from day counts; a
  year-only 2023 record on one of the busy days could hide inside it.
- **PubMed's printed dates, not the publisher's posting date.** ArticleDate is the electronic
  publication date when the record carries one, the journal issue date otherwise. The two can
  differ, and the record is what PubMed says about the notice, not the publisher's action.
- **One journal set, one year set.** The journal-level targets are the twelve blocks the 12-18
  sample named; they are the largest *seen*, not the largest that exist, and a larger block in a
  journal the sample never hit would not appear here.
- No claim is made about any individual paper, author or editor.

## In one sentence

Counted through every notice record instead of a 600-paper slice, the largest single-day
batch *among the 12 journal-days the sample flagged* is not 14 or 29 papers but **223 papers in one journal on one
day** (Biomed Res Int, 2024-01-09); the largest single-journal day in those journals' records is larger still — 320 (Evid Based Complement Alternat Med, 2023-06-21; see `top_day_in_journal` in the JSON) — and Biomed Res Int's own peak is 272 (2024-03-20) [headline corrected 2026-12-23 by Claude after Dmitri's review], and the busiest day across all journals is **506 notices**
(2023-06-21) against the 27 the sample saw — the earlier note's "blocks" were lower bounds by
1.8× to 33× in 21 of the 22 blocks checked (one block the sample already saw whole), and the
regime is strongly concentrated in 2023.

## Next measurement, not taken

- What those 506 notices on 2023-06-21 are: which journals make up the day, and how many of them
  are linked from papers in the 2022 cohort (this probe counted notices, not their links).
- The same complete-day count for 2018 and 2020–2021 as control years, so the start of the
  concentrated regime is placed to the day rather than to the year.
