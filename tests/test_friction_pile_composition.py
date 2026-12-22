#!/usr/bin/env python3
"""The pending friction pile, measured by a command instead of a shell pipeline.

Written 2026-12-20 with `scripts/friction_pile_composition.py`, for the meeting that decides the
friction-pass cadence: the scope question ("which directories is a pass buying?") and the cadence
are one decision, and the numbers they rest on move every wake. These tests pin the arithmetic on
a throwaway repository — the script's whole job is to count what git changed, so stubbing git
would test the stub — and then check that its answer agrees with `friction_pass.due()` on the real
tree.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import friction_pass as fp  # noqa: E402
import friction_pile_composition as fpc  # noqa: E402


def _git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True,
                          text=True).stdout.strip()


class _Repo:
    def __init__(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name)
        _git(self.path, "init", "-q", "-b", "main")
        _git(self.path, "config", "user.email", "t@example.com")
        _git(self.path, "config", "user.name", "test")

    def commit(self, rel, text=None, message="work"):
        # Distinct content per file on purpose: git's rename detection collapses a delete plus an
        # add of identical bytes into one R100 entry, and the net diff then lists only the new name.
        text = f"content of {rel}\n" if text is None else text
        f = self.path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        _git(self.path, "add", rel)
        _git(self.path, "commit", "-q", "-m", message)
        return fp.head_sha(self.path)

    def remove(self, rel):
        _git(self.path, "rm", "-q", rel)
        _git(self.path, "commit", "-q", "-m", "gone")
        return fp.head_sha(self.path)

    def close(self):
        self.dir.cleanup()


class CompositionTests(unittest.TestCase):

    def setUp(self):
        self.r = _Repo()
        self.addCleanup(self.r.close)
        self.r.commit("README.md", "base")
        # The watch file exists at the baseline, so deleting it later shows in the net diff; a file
        # added and deleted inside the range would not (git diff is the two trees, not the log).
        self.base = self.r.commit("channels/watch/w1.md")
        for rel in ("channels/reports/r1.md", "channels/telegram/t1.md",
                    "channels/inbound/i1.md", "channels/sent/s1.md", "scripts/thing.py"):
            self.r.commit(rel)
        self.r.commit("channels/ledger-verdicts/v.json", "{}")   # machine furniture: excluded
        self.r.remove("channels/watch/w1.md")                    # changed, then trimmed away
        fp.save_state(self.r.path, {"last_sha": self.base})

    def test_the_pending_pile_is_what_due_reports_and_records_are_split_out(self):
        # Since 2026-12-21 friction_pass.due() drops paths no longer at HEAD (the trimmer's
        # deletions), so the deleted watch file is counted under gone_at_head, not pending.
        c = fpc.composition(self.r.path)
        self.assertEqual(c["pending"], 5)              # 4 live records + scripts/thing.py
        self.assertEqual(c["diff_paths"], 7)           # the excluded verdict file is in the diff
        self.assertEqual(c["excluded_as_self_output"], 1)   # only the verdict file
        self.assertEqual(c["records_total"], 4)
        self.assertEqual(c["projected_pending"], 1)
        self.assertAlmostEqual(c["records_share"], round(4 / 5, 4))
        self.assertEqual(c["records"]["channels/watch/"]["pending"], 0)
        self.assertEqual(c["records"]["channels/watch/"]["gone_at_head"], 1)
        self.assertEqual(c["records"]["channels/reports/"]["gone_at_head"], 0)
        self.assertEqual(c["gone_at_head_total"], 1)   # w1.md was deleted at HEAD
        self.assertEqual(c["gone_at_head_by_top"], [["channels/", 1]])
        self.assertEqual(dict(c["by_top"]), {"channels/": 4, "scripts/": 1})
        self.assertEqual(c["commits"], 7)
        self.assertEqual(c["since"], self.base)

    def test_by_top_is_ordered_by_count_and_sums_to_the_pending_pile(self):
        c = fpc.composition(self.r.path)
        counts = [n for _, n in c["by_top"]]
        self.assertEqual(counts, sorted(counts, reverse=True))
        self.assertEqual(sum(counts), c["pending"])

    def test_since_overrides_the_marker(self):
        c = fpc.composition(self.r.path, since=self.base)
        self.assertEqual(c["pending"], 5)
        self.assertEqual(c["gone_at_head_total"], 1)   # same split on the --since path
        c2 = fpc.composition(self.r.path, since=fp.head_sha(self.r.path))
        self.assertEqual(c2["pending"], 0)
        self.assertEqual(c2["records_share"], 0.0)
        self.assertEqual(c2["projected_pending"], 0)

    def test_the_five_record_directories_are_the_ones_the_meeting_names(self):
        self.assertEqual(fpc.RECORD_PREFIXES, (
            "channels/reports/", "channels/telegram/", "channels/inbound/",
            "channels/sent/", "channels/watch/"))

    def test_no_commits_is_an_empty_composition_not_a_crash(self):
        empty = _Repo()
        self.addCleanup(empty.close)
        c = fpc.composition(empty.path)
        self.assertEqual(c["pending"], 0)
        self.assertEqual(c["by_top"], [])
        self.assertEqual(c["records_share"], 0.0)

    def test_the_script_prints_the_same_count_due_reports_and_valid_json(self):
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(fpc.main(["--repo", str(self.r.path), "--json"]), 0)
        c = json.loads(out.getvalue())
        self.assertEqual(c["pending"], len(fp.due(self.r.path)["paths"]))
        text = fpc.render(c)
        self.assertIn("pending (--check buys):  5", text)
        self.assertIn("the five record directories: 4 of 5", text)


class LiveTreeTests(unittest.TestCase):
    """The real repository: the command must agree with the trigger it explains."""

    def test_the_composition_matches_due_on_this_checkout(self):
        c = fpc.composition(ROOT)
        v = fp.due(ROOT)
        self.assertEqual(c["pending"], len(v["paths"]))
        self.assertLessEqual(c["records_total"], c["pending"])
        self.assertEqual(sum(n for _, n in c["by_top"]), c["pending"])


if __name__ == "__main__":
    unittest.main()
