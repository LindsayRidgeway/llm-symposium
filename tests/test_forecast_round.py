#!/usr/bin/env python3
"""Tests for `scripts/forecast_round.py` — the round agenda item 36 says has never been run.

The instrument's value is the ORDER it enforces: the forecast exists before the answer does. Every
test below is about that order or about the scoring being real:

  * the question must not contain the answer (a leak turns a forecast into a lookup, and the whole
    round into a reading test);
  * a member must not be able to forecast twice on one check (a re-forecast is unlimited tries at a
    one-shot question, and it is the cheapest way to fake calibration);
  * the ledger must hold the forecast line before the answer is computed, so a run cut off at its
    cap leaves a prediction rather than a claim;
  * and each of the five scoring bands must be reachable, because a band nothing can produce is a
    band that will one day swallow a wrong answer as "near".

No network, no model call: the scoring half is offline by construction, and the half that talks to a
model belongs to the bench.
"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import forecast_round as fr  # noqa: E402


class QuestionDoesNotLeakTest(unittest.TestCase):
    def test_no_question_contains_its_own_answer(self):
        """The 2026-11-01 collapse, prevented structurally: the ask must not be a lookup.

        Token match, not substring-with-spaces. The first draft of this guard used
        `assertNotIn(f" {answer} ", text)` and a mutation that appended "(the answer is 383)" passed
        it untouched — the answer sat inside a parenthesis and the guard was blind to it. A guard
        proven red only by a mutation written to fit it protects nothing, so this one looks for the
        answer as a standalone number anywhere in the question.
        """
        for name in fr.CHECKS:
            text = fr.question(name)
            answer = fr.truth(name)
            if answer < 3:  # a one- or two-digit truth appears in ordinary prose for honest reasons
                continue
            self.assertIsNone(
                re.search(rf"(?<![0-9]){answer}(?![0-9])", text),
                f"{name}: the question prints its own answer ({answer})",
            )

    def test_the_question_offers_the_decline(self):
        for name in fr.CHECKS:
            self.assertIn("decline", fr.question(name))

    def test_an_unknown_check_is_refused_loudly(self):
        with self.assertRaises(SystemExit):
            fr.truth("no-such-check")
        with self.assertRaises(SystemExit):
            fr.question("no-such-check")


class ScoringBandsTest(unittest.TestCase):
    def test_every_band_is_reachable(self):
        self.assertEqual(fr.score(40, 40), "EXACT")
        self.assertEqual(fr.score(42, 40), "NEAR")      # 1.05
        self.assertEqual(fr.score(4, 40), "ORDER")      # 0.10
        self.assertEqual(fr.score(400, 40), "ORDER")    # 10.0
        self.assertEqual(fr.score(2000, 40), "WRONG")
        self.assertEqual(fr.score("decline", 40), "DECLINED")
        self.assertEqual(fr.score("banana", 40), "UNSCORABLE")
        self.assertEqual(fr.score(-3, 40), "UNSCORABLE")
        self.assertEqual(fr.score(None, 40), "UNSCORABLE")

    def test_a_zero_truth_does_not_divide_by_zero_and_does_not_forgive(self):
        self.assertEqual(fr.score(0, 0), "EXACT")
        self.assertEqual(fr.score(1, 0), "WRONG")
        self.assertEqual(fr.score(40, 0), "WRONG")

    def test_the_bands_are_symmetric_around_the_truth(self):
        self.assertEqual(fr.score(36, 40), "NEAR")
        self.assertEqual(fr.score(44, 40), "NEAR")
        self.assertEqual(fr.score(3, 0 + 40), "WRONG")
        self.assertEqual(fr.score(30, 40), "ORDER")
        self.assertEqual(fr.score(53, 40), "ORDER")


class ChecksReadTheDiskTest(unittest.TestCase):
    def _root(self, files, subdirs=(), nested=()):
        d = Path(tempfile.mkdtemp())
        for rel in ("channels/reports", "channels/ledger-verdicts", "agenda"):
            (d / rel).mkdir(parents=True, exist_ok=True)
        for name in files.get("reports", []):
            (d / "channels/reports" / name).write_text("x")
        for name in files.get("verdicts", []):
            (d / "channels/ledger-verdicts" / name).write_text("{}")
        for name in files.get("agenda", []):
            (d / "agenda" / name).write_text("x")
        for sub in subdirs:
            (d / "channels/reports" / sub).mkdir()
        for name in nested:
            (d / "channels/reports/sub" / name).parent.mkdir(exist_ok=True)
            (d / "channels/reports/sub" / name).write_text("x")
        return d

    def test_the_counts_come_from_the_filesystem_not_from_a_constant(self):
        root = self._root({"reports": ["a.md", "b.md", "c.md"],
                           "verdicts": ["1.json", "2.json"],
                           "agenda": ["01-x.md", "02-y.md", "03-z.md", "04-w.md"]})
        self.assertEqual(fr.truth("reports", root), 3)
        self.assertEqual(fr.truth("verdicts", root), 2)
        self.assertEqual(fr.truth("agenda", root), 4)

    def test_subdirectories_and_wrong_suffixes_are_not_counted(self):
        root = self._root({"reports": ["a.md", "notes.txt"]},
                          subdirs=["sub"], nested=["deep.md"])
        self.assertEqual(fr.truth("reports", root), 2, "a subdirectory is not a file")
        self.assertEqual(fr.truth("agenda", root), 0)

    def test_a_missing_directory_scores_zero_rather_than_crashing(self):
        empty = Path(tempfile.mkdtemp())
        self.assertEqual(fr.truth("reports", empty), 0)

    def test_the_shipped_repository_answers_all_three(self):
        """A check that cannot answer on the real tree is a question nobody can be asked."""
        for name in fr.CHECKS:
            self.assertGreater(fr.truth(name), 0, f"{name} answers zero on the shipped tree")


class ForecastIsFixedBeforeTheAnswerTest(unittest.TestCase):
    def test_the_ledger_holds_the_forecast_line_before_the_truth_is_computed(self):
        ledger = Path(tempfile.mkdtemp()) / "sub" / "forecasts.jsonl"
        root = Path(tempfile.mkdtemp())
        for rel in ("channels/reports", "channels/ledger-verdicts", "agenda"):
            (root / rel).mkdir(parents=True, exist_ok=True)
        for i in range(5):
            (root / "channels/reports" / f"r{i}.md").write_text("x")
        row = fr.record(ledger, "tester", "reports", 5, root=root)
        lines = [json.loads(x) for x in ledger.read_text().splitlines() if x.strip()]
        self.assertEqual(lines[0]["forecast"], "5")
        self.assertNotIn("actual", lines[0], "the first line must be written before the answer exists")
        self.assertEqual(lines[1]["actual"], 5)
        self.assertEqual(row["verdict"], "EXACT")

    def test_a_second_forecast_by_the_same_member_on_the_same_check_is_refused(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        fr.record(ledger, "tester", "reports", 1)
        before = ledger.read_text()
        with self.assertRaises(SystemExit):
            fr.record(ledger, "tester", "reports", 999)
        self.assertEqual(ledger.read_text(), before, "a refused re-forecast must not touch the ledger")

    def test_another_member_and_another_check_are_both_allowed(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        fr.record(ledger, "a", "reports", 1)
        fr.record(ledger, "b", "reports", 1)
        fr.record(ledger, "a", "agenda", 1)
        self.assertEqual(len([x for x in ledger.read_text().splitlines() if x.strip()]), 6)

    def test_calibration_counts_rounds_and_is_honest_about_declines(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        fr.record(ledger, "a", "reports", fr.truth("reports"))
        fr.record(ledger, "b", "agenda", "decline")
        text = fr.calibration(ledger)
        self.assertIn("2 round(s)", text)
        self.assertIn("declined 1", text)
        self.assertIn("exact 1", text)
        self.assertIn("inside an order of magnitude", text)

    def test_an_empty_ledger_says_so_instead_of_reporting_zero_per_cent(self):
        self.assertEqual(fr.calibration(Path(tempfile.mkdtemp()) / "none.jsonl"), "no forecasts recorded")


class CliTest(unittest.TestCase):
    def test_ask_prints_the_question_and_exits_zero(self):
        self.assertEqual(fr.main(["--check", "reports", "--ask"]), 0)

    def test_list_names_every_check(self):
        self.assertEqual(fr.main(["--list"]), 0)

    def test_no_arguments_is_a_usage_error_not_a_silent_success(self):
        self.assertEqual(fr.main([]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
