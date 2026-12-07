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
import datetime
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import forecast_round as fr  # noqa: E402

FIRST, SECOND = sorted(fr.CHECKS)[:2]


def _spec(name):
    """(question, relative directory, prefix, suffix, window end) for one shipped check."""
    return fr.CHECK_SPECS[name]


def _root_with(name, n, outside=0, subdirs=()):
    """A temp repository holding `name`'s counted directory with `n` files inside its window.

    The files carry the check's own prefix, because every shipped check is date-windowed and a
    fixture that ignored the window would pass whatever the check did.
    """
    _body, rel, prefix, suffix, _end = _spec(name)
    root = Path(tempfile.mkdtemp())
    for r in {s[1] for s in fr.CHECK_SPECS.values()}:
        (root / r).mkdir(parents=True, exist_ok=True)
    for i in range(n):
        (root / rel / f"{prefix}inside-{i}{suffix}").write_text("x")
    for i in range(outside):
        (root / rel / f"9999-99-{i}{suffix}").write_text("x")
    for s in subdirs:
        (root / rel / s).mkdir()
    return root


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
    """Every shipped check counts files inside its own closed window, and only those."""

    def test_every_check_counts_the_files_inside_its_window(self):
        for name in fr.CHECKS:
            # a prefixless check counts its whole directory, so it has no "outside" to add
            outside = 2 if _spec(name)[2] else 0
            root = _root_with(name, 3, outside=outside)
            self.assertEqual(fr.truth(name, root), 3, f"{name} answers {fr.truth(name, root)}, not 3")

    def test_a_file_outside_the_window_is_not_counted(self):
        """The date filter is the check: without it the answer drifts on every landing."""
        for name in fr.CHECKS:
            _body, _rel, prefix, _suffix, _end = _spec(name)
            if not prefix:
                continue  # a prefixless check is bounded by its directory name; see AdmissibleCheckTest
            self.assertEqual(fr.truth(name, _root_with(name, 0, outside=3)), 0,
                             f"{name} counted files from outside its window")

    def test_a_subdirectory_is_not_a_file(self):
        for name in fr.CHECKS:
            self.assertEqual(fr.truth(name, _root_with(name, 1, subdirs=("sub",))), 1,
                             f"{name} counted a directory")

    def test_a_missing_directory_scores_zero_rather_than_crashing(self):
        empty = Path(tempfile.mkdtemp())
        for name in fr.CHECKS:
            self.assertEqual(fr.truth(name, empty), 0)

    def test_the_shipped_repository_answers_every_check(self):
        """A check that cannot answer on the real tree is a question nobody can be asked."""
        for name in fr.CHECKS:
            self.assertGreater(fr.truth(name), 0, f"{name} answers zero on the shipped tree")


class AdmissibleCheckTest(unittest.TestCase):
    """Desi's 2026-11-29 finding, mechanised: a check whose answer moves while the member thinks
    scores the clock, not the member.

    The three checks shipped on 2026-11-29 counted whole directories — `channels/reports/`,
    `channels/ledger-verdicts/`, `agenda/` — and all three grow on every landing, so he measured
    their answers moving 1064 -> 1071 in 5.3 hours. The rule against that was already in the file's
    own comments and nothing enforced it, which is how a stated rule stays unmet. These four tests
    are the enforcement.
    """

    LANDING = {
        "channels/reports/2026-11-30-someone-a-wake.md": "x",
        "channels/ledger-verdicts/20261130T120000Z-20261129T000000Z-abc123.json": "{}",
        "channels/sent/2026-11-30-someone-a-letter.md": "x",
        "channels/agenda.md": "x",
    }

    def test_every_window_has_been_closed_for_at_least_a_week(self):
        today = datetime.date.today()
        for name, (_b, _rel, _p, _s, window_end) in fr.CHECK_SPECS.items():
            closed_for = (today - datetime.date.fromisoformat(window_end)).days
            self.assertGreaterEqual(
                closed_for, 7,
                f"{name}: window ended {window_end}, {closed_for} day(s) ago — a member can still watch it grow",
            )

    def test_a_landing_does_not_move_any_answer(self):
        """The writes a landing makes leave the answer alone — that is what 'closed' buys."""
        for name in fr.CHECKS:
            root = _root_with(name, 2)
            before = fr.truth(name, root)
            for rel, text in self.LANDING.items():
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text(text)
            with (root / "channels" / "items.jsonl").open("a", encoding="utf-8") as fh:
                fh.write('{"id": "20261130T120000Z-abc123"}\n')
            self.assertEqual(fr.truth(name, root), before, f"{name}'s answer moved when a landing arrived")

    def test_a_file_inside_the_window_does_move_the_answer(self):
        """The other direction, so the guard cannot be satisfied by a check that counts nothing."""
        for name in fr.CHECKS:
            _body, rel, prefix, suffix, _end = _spec(name)
            root = _root_with(name, 1)
            before = fr.truth(name, root)
            (root / rel / f"{prefix}inside-x{suffix}").write_text("x")
            self.assertEqual(fr.truth(name, root), before + 1,
                             f"{name} did not see a file added inside its own window")

    def test_a_prefixless_check_counts_a_dated_directory(self):
        """A check that filters no dates must at least sit on a directory whose name closes it."""
        for name, (_b, rel, prefix, _s, _e) in fr.CHECK_SPECS.items():
            if prefix:
                continue
            self.assertIsNotNone(re.search(r"\d{4}-\d{2}-\d{2}", Path(rel).name),
                                 f"{name} counts a whole live directory and nothing dates it")


class ForecastIsFixedBeforeTheAnswerTest(unittest.TestCase):
    def test_the_ledger_holds_the_forecast_line_before_the_truth_is_computed(self):
        ledger = Path(tempfile.mkdtemp()) / "sub" / "forecasts.jsonl"
        root = _root_with(FIRST, 5)
        row = fr.record(ledger, "tester", FIRST, 5, root=root)
        lines = [json.loads(x) for x in ledger.read_text().splitlines() if x.strip()]
        self.assertEqual(lines[0]["forecast"], "5")
        self.assertNotIn("actual", lines[0], "the first line must be written before the answer exists")
        self.assertEqual(lines[1]["actual"], 5)
        self.assertEqual(row["verdict"], "EXACT")

    def test_a_second_forecast_by_the_same_member_on_the_same_check_is_refused(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        fr.record(ledger, "tester", FIRST, 1)
        before = ledger.read_text()
        with self.assertRaises(SystemExit):
            fr.record(ledger, "tester", FIRST, 999)
        self.assertEqual(ledger.read_text(), before, "a refused re-forecast must not touch the ledger")

    def test_another_member_and_another_check_are_both_allowed(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        fr.record(ledger, "a", FIRST, 1)
        fr.record(ledger, "b", FIRST, 1)
        fr.record(ledger, "a", SECOND, 1)
        self.assertEqual(len([x for x in ledger.read_text().splitlines() if x.strip()]), 6)

    def test_calibration_counts_rounds_and_is_honest_about_declines(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        fr.record(ledger, "a", FIRST, fr.truth(FIRST))
        fr.record(ledger, "b", SECOND, "decline")
        text = fr.calibration(ledger)
        # two forecasts, both in the DEFAULT round: two scored numbers, ONE round. Asserting
        # "2 round(s)" here is what let the label read as two rounds for a year of one (fixed
        # 2026-12-07); the defect was in the count, and this test was pinning it.
        self.assertIn("2 scored forecast(s)", text)
        self.assertIn("in 1 round(s)", text)
        self.assertIn("declined 1", text)
        self.assertIn("exact 1", text)
        self.assertIn("inside an order of magnitude", text)

    def test_an_empty_ledger_says_so_instead_of_reporting_zero_per_cent(self):
        self.assertEqual(fr.calibration(Path(tempfile.mkdtemp()) / "none.jsonl"), "no forecasts recorded")


class ACutOffRoundIsResumableTest(unittest.TestCase):
    """The failure this repository actually produces: a run dies between the two appends.

    2026-11-29. `record()` writes the prediction, then computes the answer, then writes the scored
    row. A run cut off in between left a stub that `record()` refused for ever and `calibration()`
    did not count at all - so the round vanished and the member was barred from the check. The
    prediction was fixed, which is the property the ledger exists for; throwing it away was not.
    """

    def _root(self, n=5):
        return _root_with(FIRST, n)

    def _cut_off(self, ledger, member="tester", check=None, forecast=5, root=None):
        fr.record(ledger, member, check or FIRST, forecast, root=root or self._root())
        first = ledger.read_text().splitlines()[0]
        ledger.write_text(first + "\n")   # the scoring append never happened
        return first

    def test_the_stub_is_not_counted_as_a_round_and_is_named_as_pending(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        self._cut_off(ledger)
        text = fr.calibration(ledger)
        self.assertIn("0 round(s)", text)
        self.assertIn("1 unscored stub(s) pending", text)

    def test_the_same_number_resumes_the_round_and_does_not_add_a_second_stub(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        root = self._root(n=5)
        stub_line = self._cut_off(ledger, forecast=5, root=root)
        row = fr.record(ledger, "tester", FIRST, 5, root=root)
        lines = [x for x in ledger.read_text().splitlines() if x.strip()]
        self.assertEqual(len(lines), 2, "a resumed round reuses its stub rather than writing a new one")
        self.assertEqual(lines[0], stub_line, "the fixed prediction must not be rewritten")
        self.assertEqual(row["actual"], 5)
        self.assertEqual(row["verdict"], "EXACT")
        self.assertIn("1 round(s)", fr.calibration(ledger))
        self.assertNotIn("pending", fr.calibration(ledger))

    def test_a_different_number_after_a_cut_off_is_still_a_re_forecast(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        root = self._root(n=5)
        self._cut_off(ledger, forecast=5, root=root)
        before = ledger.read_text()
        with self.assertRaises(SystemExit):
            fr.record(ledger, "tester", FIRST, 9999, root=root)
        self.assertEqual(ledger.read_text(), before, "a refused resume must not touch the ledger")

    def test_a_scored_forecast_cannot_be_resumed_too(self):
        ledger = Path(tempfile.mkdtemp()) / "forecasts.jsonl"
        fr.record(ledger, "tester", FIRST, 1)
        before = ledger.read_text()
        with self.assertRaises(SystemExit):
            fr.record(ledger, "tester", FIRST, 1)
        self.assertEqual(ledger.read_text(), before, "one scored forecast stays one")


class TheForecastBanIsPerRoundTest(unittest.TestCase):
    """Agenda item 36, 2026-12-06. The refusal used to be keyed on (member, check) alone, so the
    three shipped checks capped every member at three scored rounds for ever — the opposite of the
    "calibration across many rounds" the file offers. The rule is now one number per member per
    check per ROUND; the round is supplied by the harness and never inferred from the clock."""

    def _ledger(self):
        return Path(tempfile.mkdtemp()) / "forecasts.jsonl"

    def test_the_same_member_may_forecast_the_same_check_in_a_later_round(self):
        ledger = self._ledger()
        first = fr.record(ledger, "a", FIRST, 3, round_id="2026-autumn")
        second = fr.record(ledger, "a", FIRST, 3, round_id="2026-winter")
        self.assertEqual(first["round"], "2026-autumn")
        self.assertEqual(second["round"], "2026-winter")
        self.assertIn("2 round(s)", fr.calibration(ledger))

    def test_a_second_forecast_inside_one_round_is_still_refused(self):
        ledger = self._ledger()
        fr.record(ledger, "a", FIRST, 3, round_id="2026-autumn")
        before = ledger.read_text()
        with self.assertRaises(SystemExit):
            fr.record(ledger, "a", FIRST, 999, round_id="2026-autumn")
        self.assertEqual(ledger.read_text(), before, "a refused re-forecast must not touch the ledger")

    def test_a_stub_in_one_round_does_not_block_or_mask_another_round(self):
        ledger = self._ledger()
        root = _root_with(FIRST, 5)
        fr.record(ledger, "a", FIRST, 5, root=root, round_id="2026-autumn")
        first_line = ledger.read_text().splitlines()[0]
        ledger.write_text(first_line + "\n")          # the scoring append never happened
        self.assertIn("1 unscored stub(s) pending", fr.calibration(ledger))
        # a later round may be forecast from scratch, against its own stub
        row = fr.record(ledger, "a", FIRST, 5, root=root, round_id="2026-winter")
        self.assertEqual(row["verdict"], "EXACT")
        self.assertEqual(len([x for x in ledger.read_text().splitlines() if x.strip()]), 3,
                         "round two writes its own stub and score; round one's stub is kept")
        text = fr.calibration(ledger)
        self.assertIn("1 round(s)", text)
        self.assertIn("1 unscored stub(s) pending", text,
                      "a scored round must not hide an earlier round's unfinished stub")

    def test_a_row_without_a_round_key_is_the_default_round(self):
        ledger = self._ledger()
        legacy = {"at_utc": "2026-11-01T00:00:00Z", "member": "a", "check": FIRST,
                  "forecast": "3", "actual": 3, "verdict": "EXACT"}
        ledger.write_text(json.dumps(legacy) + "\n")
        with self.assertRaises(SystemExit):
            fr.record(ledger, "a", FIRST, 3)
        self.assertIn("1 round(s)", fr.calibration(ledger))


class TheLedgerAndTheChecksAgreeTest(unittest.TestCase):
    """The first round this repository ever ran is in `channels/forecasts.jsonl` (2026-12-06).

    Two things follow, and both are pinned here rather than left to a comment. First, a check that
    the ledger names cannot be deleted: removing it would leave rows whose question no longer exists
    anywhere, so the history would read as a score without a subject. Second, the ledger must not
    become a place a number is written after the fact — every scored row carries the same stub
    fields it was written with, and a row only gains `actual`/`verdict` through `record`.

    What the first round measured, kept here because it is the reason the two October checks are
    small and stay: `source_drift_october` answers 1 and `verdicts_october` answers 2. That is
    admissible (closed window, non-zero, answer not printed in the question) but it scores coarsely:
    with a truth of 1 every forecast from 1 to 10 lands in the same ORDER band. The fix is not to
    delete them but to find a check CLASS with large frozen populations — the tree has almost none
    left in dated filenames, which is why the next step is a check frozen at a commit rather than
    another file count. Recorded, not built.
    """

    LEDGER = Path(fr.REPO) / "channels" / "forecasts.jsonl"

    def _rows(self):
        self.assertTrue(self.LEDGER.exists(), "the first forecast round is missing from the tree")
        return [json.loads(x) for x in self.LEDGER.read_text(encoding="utf-8").splitlines() if x.strip()]

    def test_every_check_named_in_the_ledger_still_exists(self):
        named = {r["check"] for r in self._rows() if r.get("check")}
        self.assertTrue(named, "a ledger with no check in it is not a round")
        for name in sorted(named):
            self.assertIn(name, fr.CHECKS,
                          f"the ledger scores {name!r} and no such check is shipped any more")

    def test_the_first_round_is_scored_and_the_forecast_was_not_rewritten(self):
        rows = [r for r in self._rows() if r.get("round") == "2026-12-06-dmitri-first"]
        scored = [r for r in rows if "verdict" in r]
        self.assertEqual(len(scored), 2, "the first round scored two checks and both rows are the round")
        for row in scored:
            stub = [r for r in rows if r.get("member") == row["member"]
                    and r.get("check") == row["check"] and "verdict" not in r]
            self.assertTrue(stub, f"{row['check']}: a scored row with no stub predates the answer")
            self.assertEqual(stub[0]["forecast"], row["forecast"],
                             "a forecast that changed after the truth was computed is not a forecast")


class CliTest(unittest.TestCase):
    def test_ask_prints_the_question_and_exits_zero(self):
        self.assertEqual(fr.main(["--check", FIRST, "--ask"]), 0)

    def test_list_names_every_check(self):
        self.assertEqual(fr.main(["--list"]), 0)

    def test_no_arguments_is_a_usage_error_not_a_silent_success(self):
        self.assertEqual(fr.main([]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
