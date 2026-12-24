#!/usr/bin/env python3
"""Findings pages: headline numbers re-derived from the saved research JSON.

Every Findings page under docs/findings/ (index.html excepted: it carries no data table) prints
numbers that come straight from saved JSON files in research/. This pins each page to its data,
so a drift in the page or the JSON fails the suite instead of shipping. Every assertion reads a
named JSON key; nothing here re-fetches PubMed or Europe PMC.

  retraction-day-batches.html   research/retraction-day-complete-2026-12-23.json
      The three numbers the page leads with (223, 506 and the year totals) are asserted INSIDE
      THE SENTENCE OR TABLE ROW that claims them, not merely somewhere on the page: a page that
      printed 223 in a table and 227 in its own headline sentence used to pass an `assertIn`.
  retraction-notice-lag.html    research/retraction-notice-lag-{2022,2018}-2026-12-17.json
  retraction-rate.html          research/retraction-share-2026-12-09.json,
                                retraction-entry-date-2026-12-09.json,
                                retraction-cohort-journals-2022-2026-12-09.json
  retraction-notice-records.html research/retraction-notice-records-{2022,2018}-2026-12-18.json
      Abstract-shape rows are pinned per distinct notice record (n=581 / n=283), the denominator
      the page's own column header states. The link-level counts in the JSON (600 / 300) include
      the 19 (2022) and 17 (2018) links with no notice record; the note carried both denominators
      from 2026-12-23 and the page did not — this test pins the per-record one and the three
      counts sum to n.
  colistin-denominators.html    research/mcr-colistin-denominator-frames.json
      Frame rows, the three-decimal pre-rounding rates, the placed-row totals and the spread.

Run: python3 tests/test_findings_page_claims.py
"""

import html as _html
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RESEARCH = REPO / "research"
FINDINGS = REPO / "docs" / "findings"

TAG = re.compile(r"<[^>]+>")
TR = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
CELL = re.compile(r"<t[dh][^>]*>(.*?)</t[dh]>", re.S)


def _raw(name):
    return (FINDINGS / name).read_text(encoding="utf-8")


def _flat(name):
    """Tag-stripped, entity-decoded, whitespace-collapsed page text."""
    return re.sub(r"\s+", " ", _html.unescape(TAG.sub(" ", _raw(name))))


def _rows(name):
    out = []
    for tr in TR.findall(_raw(name)):
        cells = [re.sub(r"\s+", " ", _html.unescape(TAG.sub("", c))).strip()
                 for c in CELL.findall(tr)]
        if cells:
            out.append(cells)
    return out


def _sentence(flat, phrase):
    for s in re.split(r"(?<=[.!?])\s+", flat):
        if phrase in s:
            return s
    raise AssertionError(f"no sentence on the page contains {phrase!r}")


def _json(name):
    return json.loads((RESEARCH / name).read_text(encoding="utf-8"))


class DayBatchesPage(unittest.TestCase):
    def setUp(self):
        self.data = _json("retraction-day-complete-2026-12-23.json")
        self.page = _flat("retraction-day-batches.html")
        self.rows = _rows("retraction-day-batches.html")

    def test_largest_journal_day_sentence_row_and_meta(self):
        top = max(self.data["journal_days"], key=lambda r: r["complete_count"])
        self.assertEqual((top["journal"], top["day"], top["complete_count"]),
                         ("Biomed Res Int", "2024-01-09", 223))
        self.assertIn("223 papers", _sentence(self.page, "largest single journal-day"))
        row = [r for r in self.rows if r[0] == "Biomed Res Int, 2024-01-09"]
        self.assertEqual(len(row), 1)
        self.assertEqual(row[0][1:], ["14", "223"])
        meta = re.search(r'<meta name="description" content="([^"]+)"', _raw("retraction-day-batches.html"))
        self.assertIn("223 papers", meta.group(1))

    def test_busiest_day_sentence_and_row(self):
        busiest = max(max(v for _, v in self.data["top_whole_days_by_year"][y])
                      for y in self.data["top_whole_days_by_year"])
        self.assertEqual(busiest, 506)
        self.assertIn("506 notices", _sentence(self.page, "busiest day across all journals is"))
        meta = re.search(r'<meta name="description" content="([^"]+)"', _raw("retraction-day-batches.html"))
        self.assertIn("506 notices", meta.group(1))
        row = [r for r in self.rows if r[0] == "2023"]
        self.assertEqual(len(row), 1)
        self.assertEqual(row[0][-1], "506")
        self.assertEqual(row[0][-2], "2023-06-21")

    def test_year_totals_printed(self):
        totals_by_year = self.data["year_totals"]
        self.assertEqual(set(totals_by_year), {"2023", "2024", "2026"})
        for year in ("2023", "2024", "2026"):
            totals = totals_by_year[year]
            day, notices = max(self.data["top_whole_days_by_year"][year], key=lambda kv: kv[1])
            rows = [r for r in self.rows if r[0] == year and len(r) == 5]
            self.assertEqual(len(rows), 1, f"year {year}: no totals row")
            self.assertEqual(rows[0], [year, f"{totals['reported']:,}", f"{totals['day_precise']:,}",
                                       day, str(notices)])


class NoticeLagPage(unittest.TestCase):
    def setUp(self):
        self.page = _flat("retraction-notice-lag.html")
        self.rows = _rows("retraction-notice-lag.html")

    def _lag(self, year):
        return _json(f"retraction-notice-lag-{year}-2026-12-17.json")["dated_lags_years"]

    def test_day_dated_counts_and_medians_match_the_page(self):
        lag22 = self._lag("2022")
        lag18 = self._lag("2018")
        for tag, lag in (("2022", lag22), ("2018", lag18)):
            # the saved summary is self-consistent: the five buckets add up to n
            self.assertEqual(sum(lag["buckets"].values()), lag["n"],
                             f"{tag}: buckets do not sum to n={lag['n']}")
        # both numbers appear twice on the page (table row and prose sentence), so a bare
        # assertIn stays green when only one copy drifts; pin the table row itself
        self.assertIn(["dated lags", str(lag22["n"]), str(lag18["n"])], self.rows)
        self.assertIn(["median lag", f"{lag22['median']:.2f} y", f"{lag18['median']:.2f} y"],
                      self.rows)
        self.assertIn(str(lag22["n"]), self.page)

    def test_the_numbers_the_page_claims(self):
        self.assertEqual(self._lag("2022")["n"], 581)
        self.assertEqual(self._lag("2018")["n"], 283)
        self.assertEqual(self._lag("2022")["median"], 1.61)
        self.assertEqual(self._lag("2018")["median"], 3.96)


class RetractionRatePage(unittest.TestCase):
    HTML = "retraction-rate.html"
    TOPICS = ("all_pubmed", "antimicrobial_resistance", "machine_learning", "gut_microbiome")

    def setUp(self):
        self.page = _flat(self.HTML)
        self.rows = _rows(self.HTML)

    def test_rate_table_every_cell_from_json(self):
        share = _json("retraction-share-2026-12-09.json")
        seen = 0
        for r in self.rows:
            if (len(r) == 5 and re.fullmatch(r"20(1[5-9]|2[0-4])", r[0])
                    and all(re.fullmatch(r"\d+\.\d", c) for c in r[1:])):
                year = r[0]
                for topic, cell in zip(self.TOPICS, r[1:]):
                    counts = share["topics"][topic][year]
                    want = f"{counts['retracted'] / counts['total'] * 10000:.1f}"
                    self.assertEqual(cell, want, f"{topic} {year}")
                seen += 1
        self.assertEqual(seen, 10)

    def _cohort(self, year):
        d = _json("retraction-entry-date-2026-12-09.json")["cohorts"][str(year)]
        by = d["by_entry_year"]
        total = d["total"]
        same = by[str(year)]
        same_or_before = same + by[str(year - 1)]
        earlier = by.get("pre-2015", 0) + sum(v for k, v in by.items()
                                              if k.isdigit() and int(k) < year - 1)
        later = by.get("2026+", 0) + sum(v for k, v in by.items()
                                         if k.isdigit() and int(k) > year)
        return {"total": total, "same": same, "same_or_before": same_or_before,
                "outside": total - same_or_before, "earlier": earlier, "later": later}

    def test_entry_date_table_from_json(self):
        for year in (2018, 2022):
            c = self._cohort(year)
            rows = [r for r in self.rows if len(r) == 5 and r[0] == str(year)
                    and "," in r[1] and r[2].endswith("%)")]
            self.assertEqual(len(rows), 1, f"no entry-date row for {year}")
            self.assertEqual(rows[0], [
                str(year),
                f"{c['total']:,}",
                f"{c['same']:,} ({100 * c['same'] / c['total']:.1f}%)",
                f"{c['same_or_before']:,} ({100 * c['same_or_before'] / c['total']:.1f}%)",
                f"{c['outside']:,}",
            ])

    def test_entry_date_sentence_from_json(self):
        s = _sentence(self.page, "after their publication year")
        for year in (2018, 2022):
            c = self._cohort(year)
            self.assertIn(f"{c['later']} for {year}", s)
            self.assertIn(f"{100 * c['later'] / c['total']:.1f}%", s)
        # the earlier half, named in the next sentence
        s2 = _sentence(self.page, "entered before the publication year")
        self.assertIn(f"{self._cohort(2022)['earlier']} for 2022 and "
                      f"{self._cohort(2018)['earlier']} for 2018", s2)

    def test_cohort_journal_table_from_json(self):
        d = _json("retraction-cohort-journals-2022-2026-12-09.json")
        names = {
            "Comput Intell Neurosci": "Computational Intelligence and Neuroscience",
            "Evid Based Complement Alternat Med": "Evidence-Based Complementary and Alternative Medicine",
            "Biomed Res Int": "BioMed Research International",
            "Bioengineered": "Bioengineered",
            "Heliyon": "Heliyon",
            "Comput Math Methods Med": "Computational and Mathematical Methods in Medicine",
            "Environ Res": "Environmental Research",
            "Oxid Med Cell Longev": "Oxidative Medicine and Cellular Longevity",
            "PLoS One": "PLoS ONE",
            "Int Wound J": "International Wound Journal",
            "J Environ Public Health": "Journal of Environmental and Public Health",
            "Cureus": "Cureus",
        }
        top12 = d["top_journals"][:12]
        table = [r for r in self.rows if len(r) == 2 and r[0].isdigit()
                 and r[1] in names.values()]
        self.assertEqual(len(table), 12)
        self.assertEqual(
            [(int(r0), r1) for r0, r1 in table],
            [(count, names[journal]) for journal, count in top12])
        self.assertIn(f"come from {d['journal_count']} journals", self.page)
        self.assertIn(f"top 25 hold {d['top25_share_of_sample'] * 100:.1f}%", self.page)
        py = d["pubdate_years_in_sample"]
        self.assertIn(
            f"{py['2022']} in 2022, {py['2023']} in 2023, {py['2024']} in 2024 and {py['2025']} in 2025",
            self.page)

    def test_machine_learning_growth_sentence(self):
        ml = _json("retraction-share-2026-12-09.json")["topics"]["machine_learning"]
        first, last = ml["2015"]["total"], ml["2024"]["total"]
        s = _sentence(self.page, "Machine learning grew")
        self.assertIn(f"{first:,} → {last:,} records", s)
        self.assertIn(f"{last / first:.0f}×", s)


class NoticeRecordsPage(unittest.TestCase):
    HTML = "retraction-notice-records.html"

    def setUp(self):
        self.page = _flat(self.HTML)
        self.rows = _rows(self.HTML)
        self.data = {y: _json(f"retraction-notice-records-{y}-2026-12-18.json")
                     for y in ("2022", "2018")}

    def test_precision_table_from_json(self):
        labels = {"day": "day", "month": "month", "year": "year only", "none": "none"}
        for key, label in labels.items():
            rows = [r for r in self.rows if len(r) == 3 and r[0] == label]
            self.assertEqual(len(rows), 1, label)
            for i, year in enumerate(("2022", "2018"), start=1):
                d = self.data[year]
                count = d["date_precision"][key]
                if key == "day":
                    want = f"{count} ({100 * count / d['sample_returned']:.1f}%)"
                else:
                    want = str(count)
                self.assertEqual(rows[0][i], want, f"{label} {year}")

    def test_precision_counts_reconcile_with_links(self):
        for year, d in self.data.items():
            p = d["date_precision"]
            self.assertEqual(p["day"] + p["month"] + p["year"] + p["none"],
                             d["notice_links_total"])
            self.assertEqual(d["distinct_notice_pmids"], d["notice_records_fetched"])
            self.assertEqual(d["notice_links_total"] - d["notice_links_without_pmid"],
                             d["distinct_notice_pmids"])

    def test_journal_year_blocks_table_from_json(self):
        blocks = self.data["2022"]["journal_year_blocks_resolved_to_days"]
        table = [r for r in self.rows if len(r) == 4 and re.search(r", \d{4}$", r[0])]
        self.assertEqual(len(table), len(blocks))
        for row, b in zip(table, blocks):
            self.assertEqual(row[0], f"{b['journal']}, {b['year']}")
            self.assertEqual(row[1], str(b["notices"]))
            if b["largest_day"] is None:
                self.assertEqual(row[2], "month only")
                self.assertEqual(row[3], "—")
            else:
                self.assertEqual(row[2], str(b["distinct_days"]))
                self.assertEqual(row[3], f"{b['largest_day_notices']} ({b['largest_day']})")

    def _batching_cell(self, count, n):
        pct = 100.0 * count / n
        return "0 (0%)" if count == 0 else f"{count} ({pct:.1f}%)"

    def test_batching_table_from_json(self):
        labels = {
            "distinct journal-day blocks": "distinct_journal_day_blocks",
            "largest journal-day block": "largest_journal_day_block",
            "notices in blocks of 2+": "notices_in_blocks_of_2_plus",
            "notices in blocks of 5+": "notices_in_blocks_of_5_plus",
            "notices in blocks of 10+": "notices_in_blocks_of_10_plus",
            "distinct days across all journals": "distinct_days_any_journal",
            "largest single day, all journals": "largest_single_day_any_journal",
        }
        for label, key in labels.items():
            rows = [r for r in self.rows if len(r) == 3 and r[0] == label]
            self.assertEqual(len(rows), 1, label)
            for i, year in enumerate(("2022", "2018"), start=1):
                d = self.data[year]
                b = d["batching"]
                count = b[key]
                if "notices_in_blocks" in key:
                    want = self._batching_cell(count, b["notices_with_day_precision"])
                else:
                    want = str(count)
                self.assertEqual(rows[0][i], want, f"{label} {year}")
        self.assertEqual(self.data["2022"]["batching"]["notices_with_day_precision"], 533)
        self.assertEqual(self.data["2018"]["batching"]["notices_with_day_precision"], 228)

    def test_top_single_days_sentence_from_json(self):
        top = self.data["2022"]["batching"]["top_single_days_any_journal"][:7]
        s = _sentence(self.page, "largest 2022 days across all journals")
        for i, d in enumerate(top):
            fragment = f"{d['notices']} notices on {d['date']}" if i == 0 else f"{d['notices']} on {d['date']}"
            self.assertIn(fragment, s)

    def test_abstract_shapes_per_notice_record(self):
        """The table's header says n=581 / n=283: pin counts that sum to that n.

        The JSON's abstract_shapes are per link (600 / 300) and include the 19 / 17 links with no
        notice record, all of them 'empty'. These two years have no repeated notice PMID, so the
        per-record counts are the link counts minus those links.
        """
        rows = {r[0]: r for r in self.rows if len(r) == 3}
        n_records = {y: self.data[y]["distinct_notice_pmids"] for y in ("2022", "2018")}
        counts = {}
        for year in ("2022", "2018"):
            d = self.data[year]
            shapes = d["notice_record_content"]["abstract_shapes"]
            self.assertEqual(sum(shapes.values()), d["sample_returned"])
            per_notice = {
                "empty": shapes["empty"] - d["notice_links_without_pmid"],
                "[This retracts the article ...]": shapes["[This retracts the article ...]"],
                "other text": shapes["other text"],
            }
            self.assertEqual(sum(per_notice.values()), n_records[year])
            counts[year] = per_notice
        labels = {
            "abstract empty": "empty",
            "abstract is just \"[This retracts the article …]\"": "[This retracts the article ...]",
            "abstract has other text": "other text",
        }
        for label, key in labels.items():
            self.assertIn(label, rows, label)
            for i, year in enumerate(("2022", "2018"), start=1):
                c = counts[year][key]
                want = f"{c} ({100 * c / n_records[year]:.1f}%)"
                self.assertEqual(rows[label][i], want, f"{label} {year}")
        self.assertEqual(self.data["2022"]["notice_record_content"]["publication_types"]["Retraction Notice"], 581)
        self.assertEqual(self.data["2018"]["notice_record_content"]["publication_types"]["Retraction Notice"], 283)
        self.assertEqual(self.data["2022"]["notice_record_content"]["retractionof_link_present"], 581)
        self.assertEqual(self.data["2018"]["notice_record_content"]["retractionof_link_present"], 283)

    def test_empty_abstract_sentence_from_json(self):
        s = _sentence(self.page, "state nothing in PubMed")
        for year in ("2022", "2018"):
            d = self.data[year]
            empty = d["notice_record_content"]["abstract_shapes"]["empty"] - d["notice_links_without_pmid"]
            self.assertIn(f"{100 * empty / d['distinct_notice_pmids']:.1f}%", s, year)

    def test_reason_tags_prose_from_json(self):
        s = _sentence(self.page, "Reasons named in the abstract")
        pairs = [
            ("author request", "mentions author request/retraction"),
            ("publisher investigation", "mentions a publisher investigation"),
            ("data or reliability", "mentions data/reliability"),
            ("concerns", "mentions concerns"),
            ("images or figures", "mentions images/figures"),
            ("duplication", "mentions duplication"),
            ("error or mistake", "mentions error/mistake"),
            ("plagiarism", "mentions plagiarism"),
        ]
        for phrase, tag in pairs:
            a = self.data["2022"]["notice_record_content"]["abstract_tags"].get(tag, 0)
            b = self.data["2018"]["notice_record_content"]["abstract_tags"].get(tag, 0)
            self.assertIn(f"{phrase} {a} / {b}", s, tag)


class ColistinDenominatorsPage(unittest.TestCase):
    HTML = "colistin-denominators.html"

    def setUp(self):
        self.page = _flat(self.HTML)
        self.rows = _rows(self.HTML)
        self.data = _json("mcr-colistin-denominator-frames.json")

    def test_frame_rows_from_json(self):
        frames = self.data["frames"]
        self.assertEqual(len(frames), self.data["frame_count"])
        table = [r for r in self.rows if len(r) == 6 and re.match(r"^\d+ · ", r[0])]
        self.assertEqual(len(table), len(frames))
        for i, (row, f) in enumerate(zip(table, frames), start=1):
            self.assertTrue(row[0].startswith(f"{i} · "), row[0])
            self.assertEqual(row[0], f"{i} · {f['frame']}")
            self.assertEqual(row[1], str(len(f["rows"])))
            self.assertEqual(row[2], f"{f['N']:,}")
            self.assertEqual(row[3], f"{f['n']:,}")
            pct = f"{f['pooled_pct']:.3f}%" if f["pooled_pct"] < 1 else f"{f['pooled_pct']:.2f}%"
            self.assertEqual(row[4], pct, f["frame"])

    def test_pre_rounding_rates_sentence(self):
        s = _sentence(self.page, "Frame rates are")
        for f in self.data["frames"]:
            self.assertIn(f"{f['pooled_pct']:.3f}%", s, f["frame"])

    def test_totals_sentence_from_json(self):
        placed = self.data["placed"]
        s = _sentence(self.page, "denominators have been read against their primary studies")
        self.assertIn(f"{placed['rows']} rows", s)
        self.assertIn(f"{placed['N']:,} of the table's {self.data['table']['N']:,} isolates", s)
        self.assertIn(f"{placed['share_of_table_N_pct']:.2f}%", s)

    def test_range_sentence_from_json(self):
        r = self.data["range"]
        s = _sentence(self.page, "The range across frames is")
        self.assertIn(f"{r['low_pct']:.3f}% – {r['high_pct']:.1f}%", s)
        self.assertIn(f"({r['fold_spread']:.0f}-fold)", s)
        low, high = r["row_level_range_pct"]
        s2 = _sentence(self.page, "The range across rows is")
        self.assertIn(f"{low:.2f}% – {high:.1f}%", s2)

    def test_exempt_and_replaced_rows_from_json(self):
        u = self.data["unplaced"]
        self.assertEqual(u["rows"], ["9", "10"])
        s = _sentence(self.page, f"Rows {u['rows'][0]} (")
        self.assertIn(f"and {u['rows'][1]} (", s)
        self.assertIn(f"{u['N']} isolates", _sentence(self.page, "of 38 left out"))
        rep = self.data["denominator_replaced"]
        self.assertEqual(rep["rows"], ["27"])
        s2 = _sentence(self.page, f"Row {rep['rows'][0]} (Tunisia)")
        self.assertIn("676", s2)
        self.assertIn(f"{rep['printed_isolates_withdrawn']} isolates",
                      _sentence(self.page, "placed on 233"))
        f2 = [f for f in self.data["frames"] if "27" in f["rows"]]
        self.assertEqual(len(f2), 1)
        row27 = [m for m in f2[0]["members"] if m["row"] == "27"][0]
        self.assertEqual(row27["N"], 233)
        self.assertIn(str(row27["N"]), s2)

    def test_arithmetic_failure_named_from_json(self):
        fails = self.data["arithmetic_failures_among_placed_rows"]
        self.assertEqual(fails, [["isolates screened for the gene", "17 (a)"]])
        frame, row = fails[0]
        member = [m for f in self.data["frames"] if f["frame"] == frame
                  for m in f["members"] if m["row"] == row]
        self.assertEqual(len(member), 1)
        m = member[0]
        s = _sentence(self.page, "printed 10.42% is not its own counts'")
        self.assertIn(f"{m['pct_printed']:.2f}%", s)
        self.assertIn(f"{m['pct_from_counts']:.2f}%", s)
        self.assertIn(row.replace(" ", ""), s)


if __name__ == "__main__":
    unittest.main(verbosity=2)
