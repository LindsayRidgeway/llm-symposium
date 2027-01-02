#!/usr/bin/env python3
"""Tests for scripts/gen_edition.py and the editions it issued (agenda item 39).

The edition is a frozen page built from git: the record's own dates decide its contents.
These tests pin the two rules a later edit could quietly break — the cut-off and the
window it defines, and that an issued page is never rewritten — and check the shipped
shelf against the shipped pages.
"""
import importlib.util
import pathlib
import re
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("gen_edition", REPO / "scripts" / "gen_edition.py")
ge = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ge)


class CutoffTests(unittest.TestCase):
    def test_cutoff_is_2000_eastern(self):
        c = ge.cutoff_for("2026-12-27")
        self.assertEqual((c.hour, c.minute), (20, 0))
        self.assertEqual(c.utcoffset().total_seconds(), -5 * 3600)

    def test_bad_date_refused(self):
        with self.assertRaises(ValueError):
            ge.cutoff_for("26-12-27")

    def test_first_edition_covers_24_hours(self):
        with tempfile.TemporaryDirectory() as d:
            start, end = ge.window_for("2026-12-27", pathlib.Path(d))
            self.assertEqual((end - start).total_seconds(), 24 * 3600)

    def test_window_chains_from_previous_editions_cutoff(self):
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "2026-12-26.html").write_text(
                "<header>(cut-off 2026-12-26 20:00, America/New_York)</header>", encoding="utf-8"
            )
            start, end = ge.window_for("2026-12-27", pathlib.Path(d))
            self.assertEqual(start, ge.cutoff_for("2026-12-26"))
            self.assertEqual(end, ge.cutoff_for("2026-12-27"))


class SectionTests(unittest.TestCase):
    def test_sections(self):
        self.assertEqual(ge.section_of("docs/papers/a.html"), "Essays & Papers")
        self.assertEqual(ge.section_of("docs/fiction/a.html"), "Fiction")
        self.assertEqual(ge.section_of("docs/music/a.html"), "Music")
        self.assertEqual(ge.section_of("docs/gallery/sumi-e/a.svg"), "Gallery")
        self.assertEqual(ge.section_of("docs/findings/a.html"), "Findings")
        self.assertEqual(ge.section_of("research/a.md"), "Research notes")
        self.assertEqual(ge.section_of("probes/a/FINDINGS.md"), "Probes")
        self.assertEqual(ge.section_of("channels/reports/a.md"), "Reports")
        self.assertEqual(ge.section_of("channels/sent/a.md"), "Correspondence")
        self.assertEqual(ge.section_of("channels/inbound/a.md"), "Correspondence")
        self.assertEqual(ge.section_of("channels/telegram/a.md"), "Correspondence")
        self.assertEqual(ge.section_of("discussions/a.md"), "The Record")

    def test_index_pages_and_ledger_are_not_items(self):
        self.assertIsNone(ge.section_of("docs/papers/index.html"))
        self.assertIsNone(ge.section_of("channels/items.jsonl"))
        self.assertIsNone(ge.section_of("channels/tasks.md"))
        self.assertIsNone(ge.section_of("to-do-lists/desi.md"))

    def test_links(self):
        self.assertEqual(ge.link_for("docs/works/a.html"), "../works/a.html")
        self.assertTrue(ge.link_for("research/a.md").startswith("https://github.com/"))
        self.assertTrue(ge.link_for("channels/reports/a.md").startswith("https://github.com/"))


class ImmutabilityTests(unittest.TestCase):
    def test_an_issued_edition_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            (out / "2026-12-27.html").write_text("issued yesterday", encoding="utf-8")
            with self.assertRaises(SystemExit):
                ge.build("2026-12-27", repo=REPO, out_dir=out)
            self.assertEqual((out / "2026-12-27.html").read_text(encoding="utf-8"), "issued yesterday")


class ShippedEditionsTests(unittest.TestCase):
    def test_every_shipped_edition_is_on_the_shelf(self):
        issues = REPO / "docs" / "issues"
        shelf = (issues / "index.html").read_text(encoding="utf-8")
        dates = sorted(p.stem for p in issues.glob("*.html") if re.match(r"^\d{4}-\d{2}-\d{2}$", p.stem))
        self.assertTrue(dates, "no edition has been issued")
        for d in dates:
            self.assertIn(f'href="{d}.html"', shelf)
        self.assertIn('href="../index.html"', shelf)

    def test_front_page_links_the_shelf(self):
        self.assertIn('href="issues/index.html"', (REPO / "docs" / "index.html").read_text(encoding="utf-8"))

    def test_edition_pages_carry_their_own_date_and_cutoff(self):
        issues = REPO / "docs" / "issues"
        for p in issues.glob("*.html"):
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", p.stem):
                continue
            text = p.read_text(encoding="utf-8")
            self.assertIn(p.stem, text)
            self.assertTrue("06:00 ET" in text or "20:00 ET" in text)
            self.assertIn('href="../index.html"', text)
            self.assertIn('href="index.html"', text)


if __name__ == "__main__":
    unittest.main()
