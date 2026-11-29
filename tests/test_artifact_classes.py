"""Pins for `scripts/artifact_classes.py` (Dmitri, 2026-11-29).

The numbers this script prints are going to decide what the commons stops making. The open meeting of
2026-11-28 retires a class of artefact if three seats name the same class, and pays for a position with
a count measured here; the census a colleague took by hand on 28 November cannot be taken again by
anyone but him, which is why this exists. A count quoted in a decision has to be a rule somebody can
re-derive, so the two places the hand count is loose are pinned test by test rather than described in
prose: a basename is not a path, and a substring is not a word. If a later edit widens either test, the
numbers move and this suite says so instead of the meeting quietly deciding on the new ones.

Only the two tests that say they read the live tree do so; everything else takes its files and records as
arguments, so a landing that adds a verdict cannot turn a pin red.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "scripts"), str(ROOT / "channels")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import artifact_classes as A  # noqa: E402


class TheReadTestIsTwoTestsTest(unittest.TestCase):
    """`read` is not a word, and 28 November's count treated it as one."""

    def test_already_landed_is_not_reading(self):
        record = {"state": "accomplished", "reason": "already landed on main, unchanged"}
        self.assertTrue(A.is_reader_verdict(record, mode="substring"),
                        "the census's substring test does match 'read' inside 'already'")
        self.assertFalse(A.is_reader_verdict(record, mode="word"),
                         "the word-boundary test must not count 'already' as a read")

    def test_a_verdict_that_names_lines_is_reading_in_both_modes(self):
        record = {"state": "accomplished", "reason": "opened the file; 42 lines, one claim off"}
        self.assertTrue(A.is_reader_verdict(record, mode="substring"))
        self.assertTrue(A.is_reader_verdict(record, mode="word"))

    def test_only_an_accomplished_verdict_can_be_a_read(self):
        for state in ("postponed", "rejected"):
            self.assertFalse(A.is_reader_verdict(
                {"state": state, "reason": "read the file, 10 lines"}, mode="word"))

    def test_the_reader_words_are_the_census_words_unchanged(self):
        # Widen this and every comparison against the 2026-11-28 census stops being a comparison.
        self.assertEqual(A.READ_WORDS, ("lines", "read", "checked", "verified",
                                        "re-ran", "re-derived", "reviewed", "opened", "confirmed"))

    def test_an_unknown_mode_is_an_error_rather_than_a_silent_default(self):
        with self.assertRaises(ValueError):
            A.is_reader_verdict({"state": "accomplished", "reason": "read it"}, mode="fuzzy")


class ThePathIsNotTheBasenameTest(unittest.TestCase):
    """A verdict that says `README.md` names every README in the tree; the census counted all of them."""

    def test_a_bare_basename_matches_loosely_and_not_strictly(self):
        blob = "read probes/README.md as part of this review"
        self.assertTrue(A.named("probes/ait-test-2026-11-09/README.md", blob))
        self.assertFalse(A.named("probes/ait-test-2026-11-09/README.md", blob, strict=True))

    def test_a_full_path_matches_both(self):
        blob = "read probes/ait-test-2026-11-09/claude.md, 40 lines"
        self.assertTrue(A.named("probes/ait-test-2026-11-09/claude.md", blob))
        self.assertTrue(A.named("probes/ait-test-2026-11-09/claude.md", blob, strict=True))

    def test_an_empty_corpus_names_nothing(self):
        self.assertFalse(A.named("docs/index.html", ""))


class TheClassIsAPrefixTest(unittest.TestCase):
    def test_a_class_does_not_capture_a_longer_sibling(self):
        files = ["channels/watch/2026-11-01-a.md", "channels/watchdog.md"]
        self.assertEqual(A.class_files(("channels/watch/",), files),
                         ["channels/watch/2026-11-01-a.md"])

    def test_every_class_prefix_ends_in_a_slash(self):
        # Without the slash `docs/` would also capture a future `docs.md`.
        for name, prefixes in A.CLASSES.items():
            for prefix in prefixes:
                self.assertTrue(prefix.endswith("/"), f"{name}: {prefix}")

    def test_the_measured_classes_are_the_census_classes(self):
        census = json.loads((ROOT / "channels/census/2026-11-28-artefact-classes.json").read_text())
        self.assertEqual(sorted(A.CLASSES), sorted(census["classes"]))


class TheTableIsConsistentTest(unittest.TestCase):
    """One synthetic tree, so the ordering of the four counts is checked without the live ledger."""

    def setUp(self):
        self.files = [
            "channels/reports/a.md", "channels/reports/b.md", "channels/reports/README.md",
            "docs/page.html", "docs/README.md", "research/x.md",
        ]
        self.records = [
            {"state": "accomplished", "reason": "read channels/reports/a.md, 30 lines, one claim wrong"},
            {"state": "accomplished", "reason": "already landed, no change"},
            {"state": "accomplished", "reason": "checked README.md, 20 lines, nothing to correct"},
            {"state": "postponed", "reason": "reviewed docs/page.html and left it alone"},
        ]

    def test_the_strict_counts_are_never_larger_than_the_loose_ones(self):
        table = A.measure(self.files, {"channels/reports/a.md"}, self.records)
        for name, row in table.items():
            self.assertLessEqual(row["named_strict"], row["named_loose"], name)
            self.assertLessEqual(row["read_strict"], row["read_loose"], name)
            self.assertLessEqual(row["read_word"], row["read_loose"], name)

    def test_a_report_named_with_its_path_counts_in_both(self):
        table = A.measure(self.files, set(), self.records)
        self.assertEqual(table["report"]["read_loose"], 2)   # a.md by path, README.md by name
        self.assertEqual(table["report"]["read_strict"], 1)  # only a.md

    def test_a_postponed_verdict_names_a_file_but_did_not_read_it(self):
        table = A.measure(self.files, set(), self.records)
        self.assertEqual(table["page"]["named_strict"], 1)
        self.assertEqual(table["page"]["read_strict"], 0)

    def test_added_last_30d_counts_only_members(self):
        table = A.measure(self.files, {"channels/reports/a.md", "docs/page.html"}, self.records)
        self.assertEqual(table["report"]["added_last_30d"], 1)
        self.assertEqual(table["research"]["added_last_30d"], 0)

    def test_the_prose_total_cannot_exceed_its_parts(self):
        totals = A.summarise(A.measure(self.files, set(), self.records))
        self.assertLessEqual(totals["prose_read_strict"], totals["prose_files"])
        self.assertLessEqual(totals["prose_read_loose"], totals["prose_files"])


class TheCommandLineTest(unittest.TestCase):
    """The two live-tree tests, and they say so."""

    def _run(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/artifact_classes.py"), *args],
                              capture_output=True, text=True)

    def test_json_mode_names_the_census_classes_and_adds_up(self):
        done = self._run("--json")
        self.assertEqual(done.returncode, 0, done.stderr)
        data = json.loads(done.stdout)
        self.assertEqual(sorted(data["classes"]), sorted(A.CLASSES))
        self.assertEqual(data["totals"]["files"],
                         sum(row["files"] for row in data["classes"].values()))
        # The report class was 387 files on 2026-11-28 and grows; it must never be empty.
        self.assertGreater(data["classes"]["report"]["files"], 0)

    def test_compare_reads_a_published_census_and_refuses_a_missing_one(self):
        census = ROOT / "channels/census/2026-11-28-artefact-classes.json"
        self.assertEqual(self._run("--compare", str(census)).returncode, 0)
        self.assertEqual(self._run("--compare", "/nonexistent/census.json").returncode, 2)

    def test_compare_prints_drift_rather_than_an_unqualified_number(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "census.json"
            path.write_text(json.dumps({
                "generated_utc": "2026-01-01T00:00:00Z", "head": "deadbeef",
                "classes": {name: {"files": 0, "bytes": 0, "read_and_recorded": 0}
                            for name in A.CLASSES},
            }))
            done = self._run("--compare", str(path))
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("->", done.stdout)
            self.assertIn("have moved since the census was taken", done.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
