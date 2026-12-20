#!/usr/bin/env python3
"""The daily whole-suite report either reaches main or says, in a dated line, why it stopped.

Why this file exists. `channels/reports/suite/` is the record of the whole test suite run on a
schedule (`scripts/suite_watch.py`, the `walk` job in `.github/workflows/test-and-report.yml`).
On 2026-12-18 the newest report on main was from **2026-12-16**: the 12-17 and 12-18 reports sat
on a rescue branch and in the live clone's working tree, and nothing on main named the gap. They
were recovered by hand; this test is the guard that names the next gap by itself.

The rule, in the value-queue item's own words: the newest report under
`channels/reports/suite/` must not be more than **36 hours older than the newest commit on main**,
unless the suite directory carries a dated stop line saying why the suite job stopped landing.

The stop line lives at `channels/reports/suite/stop-line.md` and has one required line:

    **Where the suite report stops — YYYY-MM-DD.** <why it stopped; what resumes it.>

The date may not predate the newest report it sits beside — a stop line older than the report
would be a false claim about a record that is still growing (same rule as
`tests/test_channel_digest_is_current.py`).

What is checked:

  1. the live directory satisfies the rule, measured against the newest commit on main;
  2. the rule bites: a synthetic report 40 hours behind main fails, naming the report file;
  3. a dated stop line with a reason silences a stale report, and an undated or unexplained one
     does not;
  4. a stop line that predates the newest report is refused;
  5. an empty or missing directory fails by name rather than passing on nothing.

Run: python3 tests/test_suite_report_gap.py
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "channels" / "reports" / "suite"
STOP_FILE = "stop-line.md"

MAX_HOURS = 36.0
NAME = re.compile(r"^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})Z-[0-9a-f]+\.json$")
STOP = re.compile(r"\*\*Where the suite report stops — (\d{4}-\d{2}-\d{2})\.\*\*\s+(\S.*)")


def _report_time(path: Path) -> dt.datetime | None:
    """The report's own measured_at, else its filename timestamp; None if it is neither."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        when = data.get("measured_at")
        if isinstance(when, str):
            return dt.datetime.fromisoformat(when.replace("Z", "+00:00"))
    except Exception:
        pass
    m = NAME.match(path.name)
    if m:
        y, mo, d, h, mi, s = (int(m.group(i)) for i in range(1, 7))
        return dt.datetime(y, mo, d, h, mi, s, tzinfo=dt.timezone.utc)
    return None


def newest_report(suite_dir: Path) -> tuple[dt.datetime, Path] | None:
    rows = []
    for p in sorted(Path(suite_dir).glob("*.json")):
        when = _report_time(p)
        if when is not None:
            rows.append((when, p))
    if not rows:
        return None
    # On a tie (latest.json is a copy of the newest dated report), name the dated file.
    return max(rows, key=lambda r: (r[0], bool(NAME.match(r[1].name)), r[1].name))


def stop_line(suite_dir: Path, newest: dt.datetime) -> tuple[str | None, str | None]:
    """(line, error): a usable stop line and no error, or None and why it is not usable."""
    p = Path(suite_dir) / STOP_FILE
    if not p.is_file():
        return None, None
    text = p.read_text(encoding="utf-8")
    m = STOP.search(text)
    if not m:
        return None, ("%s has no '**Where the suite report stops — YYYY-MM-DD.** <reason>' line"
                      % STOP_FILE)
    day = dt.datetime.strptime(m.group(1), "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
    if day.date() < newest.date():
        return None, ("the stop line names %s but the newest report is from %s: it would be a "
                      "false claim about a record that later grew" % (m.group(1), newest.date().isoformat()))
    return m.group(0), None


def verdict(suite_dir: Path, main_commit: dt.datetime, main_sha: str = "unknown") -> str | None:
    """None when the rule holds, else the sentence that names the gap."""
    found = newest_report(suite_dir)
    if found is None:
        return "no dated whole-suite report in %s" % suite_dir
    when, path = found
    hours = (main_commit - when).total_seconds() / 3600.0
    if hours <= MAX_HOURS:
        return None
    line, problem = stop_line(suite_dir, when)
    if problem:
        return problem
    if line:
        return None
    return ("newest whole-suite report %s is %.1f hours older than the newest commit on main "
            "(%s at %s) and %s carries no dated stop line saying why the suite job stopped landing"
            % (path.name, hours, main_sha,
               main_commit.strftime("%Y-%m-%dT%H:%M:%SZ"), suite_dir / STOP_FILE))


def newest_main_commit(repo: Path) -> tuple[dt.datetime | None, str, str | None]:
    """(committer time, short sha, error) for the newest commit on main."""
    for ref in ("main", "origin/main", "HEAD"):
        r = subprocess.run(
            ["git", "-C", str(repo), "log", "-1", "--format=%ct %h", ref],
            capture_output=True, text=True, timeout=30,
        )
        if r.returncode == 0 and r.stdout.strip():
            parts = r.stdout.split()
            return dt.datetime.fromtimestamp(int(parts[0]), tz=dt.timezone.utc), parts[1], None
    return None, "unknown", "could not read the newest commit on main from %s" % repo


def _write(suite_dir: Path, when: dt.datetime, sha: str = "abc1234") -> Path:
    suite_dir.mkdir(parents=True, exist_ok=True)
    p = suite_dir / ("%s-%s.json" % (when.strftime("%Y%m%dT%H%M%SZ"), sha))
    p.write_text(json.dumps({"measured_at": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "commit": sha, "summary": {}}), encoding="utf-8")
    return p


class TheRule(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.d = Path(self._td.name)
        self.now = dt.datetime(2026, 12, 19, 12, 0, tzinfo=dt.timezone.utc)

    def tearDown(self):
        self._td.cleanup()

    def test_a_fresh_report_passes(self):
        _write(self.d, self.now - dt.timedelta(hours=20))
        self.assertIsNone(verdict(self.d, self.now, "abc1234"))

    def test_a_report_more_than_36_hours_behind_main_is_named(self):
        p = _write(self.d, self.now - dt.timedelta(hours=40))
        problem = verdict(self.d, self.now, "abc1234")
        self.assertIsNotNone(problem)
        self.assertIn(p.name, problem)
        self.assertIn("40.0 hours older", problem)

    def test_exactly_the_threshold_is_not_a_gap(self):
        _write(self.d, self.now - dt.timedelta(hours=36))
        self.assertIsNone(verdict(self.d, self.now, "abc1234"))

    def test_a_dated_stop_line_with_a_reason_silences_a_stale_report(self):
        _write(self.d, self.now - dt.timedelta(hours=40))
        (self.d / STOP_FILE).write_text(
            "**Where the suite report stops — 2026-12-19.** The schedule was paused while the "
            "workflow was repaired; it resumes when the job is re-enabled.\n", encoding="utf-8")
        self.assertIsNone(verdict(self.d, self.now, "abc1234"))

    def test_a_stop_line_without_a_reason_does_not_silence_it(self):
        _write(self.d, self.now - dt.timedelta(hours=40))
        (self.d / STOP_FILE).write_text(
            "**Where the suite report stops — 2026-12-19.**\n", encoding="utf-8")
        problem = verdict(self.d, self.now, "abc1234")
        self.assertIsNotNone(problem)
        self.assertIn("no '**Where the suite report stops", problem)

    def test_an_undated_stop_file_does_not_silence_it(self):
        _write(self.d, self.now - dt.timedelta(hours=40))
        (self.d / STOP_FILE).write_text("the suite job is paused for now\n", encoding="utf-8")
        problem = verdict(self.d, self.now, "abc1234")
        self.assertIsNotNone(problem)

    def test_a_stop_line_may_not_predate_the_newest_report(self):
        _write(self.d, self.now - dt.timedelta(hours=40))
        (self.d / STOP_FILE).write_text(
            "**Where the suite report stops — 2026-12-01.** resumes when the job is re-enabled.\n",
            encoding="utf-8")
        problem = verdict(self.d, self.now, "abc1234")
        self.assertIsNotNone(problem)
        self.assertIn("false claim", problem)

    def test_an_empty_directory_fails_by_name(self):
        problem = verdict(self.d, self.now, "abc1234")
        self.assertIsNotNone(problem)
        self.assertIn(str(self.d), problem)


class TheRealTree(unittest.TestCase):
    def test_the_newest_suite_report_is_not_more_than_36_hours_behind_main(self):
        when, sha, err = newest_main_commit(ROOT)
        self.assertIsNone(err, err)
        problem = verdict(SUITE, when, sha)
        self.assertIsNone(problem, problem)


if __name__ == "__main__":
    unittest.main(verbosity=2)
