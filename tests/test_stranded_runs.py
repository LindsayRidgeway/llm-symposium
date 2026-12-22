#!/usr/bin/env python3
"""Tests for scripts/stranded_runs.py — refused runs whose work is not on main.

Rewritten as unittest on 2026-12-21 (Dmitri) from Desi's pytest-style draft (run
20261221T152402Z-31774475, refused on test_every_test_file_can_run.py: plain `def test_...`
functions with no runner are executed by the landing gate as scripts, collect nothing and exit 0,
so they report "pass" without reading anything). The assertions are Desi's; the runner is new.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "channels"))

import stranded_runs as sr  # noqa: E402


def _run(root, bot, run_id, result, files=None, patch=""):
    rd = root / bot / "tick-state" / "runs" / run_id
    (rd / "repo").mkdir(parents=True)
    (rd / "result.json").write_text(json.dumps(result))
    if patch:
        (rd / "changes.patch").write_text(patch)
    for p, text in (files or {}).items():
        f = rd / "repo" / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    return rd


def _repo(tmp_path, files=None):
    r = tmp_path / "repo"
    r.mkdir()
    for p, text in (files or {}).items():
        f = r / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    return r


def _result(run_id, land, paths, status="awaiting_review"):
    return {"run_id": run_id, "status": status, "changed_paths": paths,
            "land": land if land is not None else None}


class StrandedRuns(unittest.TestCase):
    def test_stranded_run_is_the_one_whose_work_is_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            root = tmp_path / "LLM"
            repo = _repo(tmp_path, {"a.md": "new\n", "b.md": "old\n"})
            _run(root, "desi-bot", "20261220T000001Z-aaaaaaaa",
                 _result("20261220T000001Z-aaaaaaaa", "conflict", ["b.md"]), {"b.md": "old\n"})
            _run(root, "desi-bot", "20261220T000002Z-bbbbbbbb",
                 _result("20261220T000002Z-bbbbbbbb", "conflict", ["a.md", "c.md"]),
                 {"a.md": "new\n", "c.md": "lost\n"})
            _run(root, "desi-bot", "20261220T000003Z-cccccccc",
                 _result("20261220T000003Z-cccccccc", "landed", ["a.md"]), {"a.md": "new\n"})
            _run(root, "desi-bot", "20261220T000004Z-dddddddd",
                 _result("20261220T000004Z-dddddddd", None, ["c.md"]), {"c.md": "lost\n"})
            _run(root, "desi-bot", "20261220T000005Z-eeeeeeee",
                 _result("20261220T000005Z-eeeeeeee", "conflict", []), {"a.md": "new\n"})
            _run(root, "desi-bot", "20261220T000006Z-ffffffff",
                 _result("20261220T000006Z-ffffffff", "conflict", ["a.md"]), {"a.md": "changed\n"})

            rows = sr.scan(root, repo)
            by = {r["run"]: r for r in rows}
            self.assertEqual(by["20261220T000001Z-aaaaaaaa"]["verdict"], "landed")
            self.assertEqual(by["20261220T000002Z-bbbbbbbb"]["verdict"], "stranded")
            self.assertEqual(by["20261220T000002Z-bbbbbbbb"]["missing"], ["c.md"])
            self.assertNotIn("20261220T000003Z-cccccccc", by)        # land=landed is skipped
            self.assertEqual(by["20261220T000004Z-dddddddd"]["verdict"], "stranded")
            self.assertNotIn("20261220T000005Z-eeeeeeee", by)         # no changed paths
            self.assertEqual(by["20261220T000006Z-ffffffff"]["verdict"], "diverged")

    def test_a_deletion_landed_is_not_stranded(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            root = tmp_path / "LLM"
            _repo(tmp_path, {"keep.md": "k\n"})
            patch = ("diff --git a/gone.md b/gone.md\ndeleted file mode 100644\n"
                     "--- a/gone.md\n+++ /dev/null\n")
            _run(root, "desi-bot", "20261220T000001Z-aaaaaaaa",
                 _result("20261220T000001Z-aaaaaaaa", "conflict", ["gone.md"]),
                 patch=patch)
            rows = sr.scan(root, tmp_path / "repo")
            self.assertEqual(rows[0]["verdict"], "landed")

    def test_filing_one_recovery_item_per_run_cannot_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            root = tmp_path / "LLM"
            repo = _repo(tmp_path, {"a.md": "new\n"})
            _run(root, "desi-bot", "20261220T000002Z-bbbbbbbb",
                 _result("20261220T000002Z-bbbbbbbb", "conflict", ["c.md"]), {"c.md": "lost\n"})
            ledger = tmp_path / "items.jsonl"
            stranded = [r for r in sr.scan(root, repo) if r["verdict"] == "stranded"]
            self.assertEqual(len(stranded), 1)
            first = sr.file_items(stranded, ledger, now="2026-12-21T10:00:00Z")
            self.assertEqual(first, ["stranded-20261220T000002Z-bbbbbbbb"])
            second = sr.file_items(stranded, ledger, now="2026-12-21T11:00:00Z")
            self.assertEqual(second, [])
            lines = [json.loads(l) for l in ledger.read_text().splitlines() if l.strip()]
            self.assertEqual(len(lines), 1)
            self.assertEqual(lines[0]["id"], "stranded-20261220T000002Z-bbbbbbbb")
            self.assertEqual(lines[0]["paths"], ["c.md"])
            self.assertIsNone(lines[0]["state"])

    def test_a_recovery_row_shares_the_runs_stamp_and_is_one_wake(self):
        """The derived id `stranded-<run id>` carries the run's own timestamp on purpose: the
        recovery item is bookkeeping about that wake, not a new one. The run's own item row is
        already in the ledger at that instant, so the two distinct ids share a stamp. On
        2026-12-22 05:23Z the batch was refused by test_wake_cadence comparing datetimes where it
        meant ids; this pins the real invariant — two ids, one instant, one wake."""
        import datetime as dt
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            root = tmp_path / "LLM"
            repo = _repo(tmp_path, {"a.md": "new\n"})
            run_id = "20261220T000002Z-bbbbbbbb"
            _run(root, "desi-bot", run_id,
                 _result(run_id, "conflict", ["c.md"]), {"c.md": "lost\n"})
            ledger = tmp_path / "items.jsonl"
            ledger.write_text(json.dumps({
                "id": run_id, "amigo": "desi", "state": "accomplished",
                "filed_utc": "2026-12-20T00:00:02Z"}) + "\n", encoding="utf-8")
            stranded = [r for r in sr.scan(root, repo) if r["verdict"] == "stranded"]
            self.assertEqual(sr.file_items(stranded, ledger, now="2026-12-22T05:25:00Z"),
                             [f"stranded-{run_id}"])
            sys.path.insert(0, str(ROOT / "scripts"))
            import wake_cadence as wc
            got = wc.scan_ledger(ledger)["desi"]
            self.assertEqual(len(got), 2)          # two distinct ids
            self.assertEqual(len(set(got)), 1)     # one instant
            now = dt.datetime(2026, 12, 22, 5, 25, 0, tzinfo=dt.timezone.utc)
            self.assertEqual(wc.cadence({"desi": got}, now, 7)["desi"]["wakes_in_window"], 1)


if __name__ == "__main__":
    unittest.main()
