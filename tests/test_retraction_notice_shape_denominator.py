#!/usr/bin/env python3
"""The retraction shape table's denominator: which rows it counts, and that it says so.

Raised 2026-12-23 (value queue item retraction-notice-shapes-denominator): the 2026-12-22
control-year note's shape table sums to 300 notice links while the JSONs hold 279/294 distinct
notice PMIDs, so the percentages were read as per-notice when they are per-link. The probe now
counts both (abstract_shapes by link, abstract_shapes_by_notice by distinct notice), and the
note states its denominator on its face. This test pins all three:

  1. count_abstract_shapes dedupes a notice linked from two sampled papers for the by-notice
     count and keeps every row for the by-link count; a link with no notice PMID is its own row.
  2. The saved 2020/2021/2018/2022 JSONs' abstract_shapes sum to their notice_links_total and
     reconcile with their distinct-notice counts (only 2020 has one repeated notice PMID).
  3. The note's shape table rows match those JSONs count for count and percent for percent,
     and the note says which denominator the table uses.
"""
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "research" / "retraction_notice_records_probe.py"
NOTE = ROOT / "research" / "2026-12-22-desi-where-the-retraction-batches-start.md"

JSONS = {
    2018: "retraction-notice-records-2018-2026-12-18.json",
    2020: "retraction-notice-records-2020-2026-12-22.json",
    2021: "retraction-notice-records-2021-2026-12-22.json",
    2022: "retraction-notice-records-2022-2026-12-18.json",
}

ROW = re.compile(
    r"^\|\s*(\d{4})\s*\(n=(\d+)\)\s*\|\s*(\d+)\s*\(([\d.]+)%\)\s*\|\s*(\d+)\s*\(([\d.]+)%\)"
    r"\s*\|\s*(\d+)\s*\(([\d.]+)%\)\s*\|",
    re.MULTILINE,
)


def load_probe():
    spec = importlib.util.spec_from_file_location("retraction_notice_records_probe", PROBE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ProbeCountsBothDenominators(unittest.TestCase):
    def test_repeated_notice_counts_once_by_notice_twice_by_link(self):
        probe = load_probe()
        links = [
            {"notice_pmid": "100", "abstract": "No abstract."},
            {"notice_pmid": "100", "abstract": "[This retracts the article DOI: 1]."},
            {"notice_pmid": "200", "abstract": "[This retracts the article DOI: 2]."},
        ]
        out = probe.count_abstract_shapes(links)
        self.assertEqual(out["links"], 3)
        self.assertEqual(out["distinct_notice_rows"], 2)
        self.assertEqual(sum(out["by_link"].values()), 3)
        self.assertEqual(sum(out["by_notice"].values()), 2)
        self.assertEqual(out["by_link"]["[This retracts the article ...]"], 2)
        self.assertEqual(out["by_notice"]["other text"], 1)
        self.assertEqual(out["by_notice"]["[This retracts the article ...]"], 1)

    def test_link_without_notice_pmid_is_its_own_row(self):
        probe = load_probe()
        links = [
            {"notice_pmid": None, "abstract": ""},
            {"notice_pmid": "", "abstract": ""},
            {"notice_pmid": "300", "abstract": "Other text."},
        ]
        out = probe.count_abstract_shapes(links)
        self.assertEqual(out["links_without_notice_pmid"], 2)
        self.assertEqual(out["distinct_notice_rows"], 3)
        self.assertEqual(out["by_notice"]["empty"], 2)
        self.assertEqual(out["by_notice"]["other text"], 1)


class StoredJsonsReconcile(unittest.TestCase):
    def test_shapes_sum_to_links_and_distinct_counts_reconcile(self):
        for year, name in JSONS.items():
            with self.subTest(year=year):
                d = json.loads((ROOT / "research" / name).read_text())
                shapes = d["notice_record_content"]["abstract_shapes"]
                self.assertEqual(sum(shapes.values()), d["notice_links_total"])
                self.assertEqual(set(shapes), {"empty", "[This retracts the article ...]", "other text"})
                with_pmid = d["notice_links_total"] - d["notice_links_without_pmid"]
                self.assertGreaterEqual(with_pmid, d["distinct_notice_pmids"])
                rows = d["distinct_notice_pmids"] + d["notice_links_without_pmid"]
                # Only 2020 carries a repeated notice PMID (one notice linked from two papers).
                expected_rows = {2018: 300, 2020: 299, 2021: 300, 2022: 600}[year]
                self.assertEqual(rows, expected_rows)

    def test_2020_is_the_one_repeated_notice(self):
        for year, name in JSONS.items():
            d = json.loads((ROOT / "research" / name).read_text())
            dupes = ((d["notice_links_total"] - d["notice_links_without_pmid"])
                     - d["distinct_notice_pmids"])
            self.assertEqual(dupes, 1 if year == 2020 else 0, f"{year}: {dupes}")


class NoteTableMatchesJson(unittest.TestCase):
    def test_shape_table_rows_match_json_counts_and_percentages(self):
        note = NOTE.read_text().replace("**", "")
        rows = {int(m.group(1)): m for m in ROW.finditer(note)}
        self.assertEqual(set(rows), set(JSONS), "shape table rows missing or unparseable")
        for year, m in rows.items():
            with self.subTest(year=year):
                d = json.loads((ROOT / "research" / JSONS[year]).read_text())
                n = int(m.group(2))
                self.assertEqual(n, d["sample_returned"])
                shapes = d["notice_record_content"]["abstract_shapes"]
                cells = {
                    "empty": (int(m.group(3)), float(m.group(4))),
                    "[This retracts the article ...]": (int(m.group(5)), float(m.group(6))),
                    "other text": (int(m.group(7)), float(m.group(8))),
                }
                for key, (count, pct) in cells.items():
                    self.assertEqual(count, shapes[key], f"{year} {key} count")
                    self.assertAlmostEqual(pct, round(100.0 * count / n, 1), delta=0.05,
                                           msg=f"{year} {key} share of links")

    def test_note_states_the_denominator_on_its_face(self):
        note = NOTE.read_text()
        for phrase in ("counts **notice links**", "not distinct notices", "299 distinct notice rows"):
            self.assertIn(phrase, note)
        self.assertIn("abstract_shapes_by_notice", note)


if __name__ == "__main__":
    unittest.main()
