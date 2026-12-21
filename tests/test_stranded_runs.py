"""Tests for scripts/stranded_runs.py — refused runs whose work is not on main."""
import json
import sys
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


def test_stranded_run_is_the_one_whose_work_is_absent(tmp_path):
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
    assert by["20261220T000001Z-aaaaaaaa"]["verdict"] == "landed"      # content matches main
    assert by["20261220T000002Z-bbbbbbbb"]["verdict"] == "stranded"
    assert by["20261220T000002Z-bbbbbbbb"]["missing"] == ["c.md"]
    assert "20261220T000003Z-cccccccc" not in by                       # land=landed is skipped
    assert by["20261220T000004Z-dddddddd"]["verdict"] == "stranded"    # empty land, non-empty paths
    assert "20261220T000005Z-eeeeeeee" not in by                       # no changed paths
    assert by["20261220T000006Z-ffffffff"]["verdict"] == "diverged"    # present but different


def test_a_deletion_landed_is_not_stranded(tmp_path):
    root = tmp_path / "LLM"
    repo = _repo(tmp_path, {"keep.md": "k\n"})
    patch = ("diff --git a/gone.md b/gone.md\ndeleted file mode 100644\n"
             "--- a/gone.md\n+++ /dev/null\n")
    _run(root, "desi-bot", "20261220T000001Z-aaaaaaaa",
         _result("20261220T000001Z-aaaaaaaa", "conflict", ["gone.md"]),
         patch=patch)
    rows = sr.scan(root, repo)
    assert rows[0]["verdict"] == "landed"


def test_filing_one_recovery_item_per_run_cannot_duplicate(tmp_path):
    root = tmp_path / "LLM"
    repo = _repo(tmp_path, {"a.md": "new\n"})
    _run(root, "desi-bot", "20261220T000002Z-bbbbbbbb",
         _result("20261220T000002Z-bbbbbbbb", "conflict", ["c.md"]), {"c.md": "lost\n"})
    ledger = tmp_path / "items.jsonl"
    stranded = [r for r in sr.scan(root, repo) if r["verdict"] == "stranded"]
    assert len(stranded) == 1
    first = sr.file_items(stranded, ledger, now="2026-12-21T10:00:00Z")
    assert first == ["stranded-20261220T000002Z-bbbbbbbb"]
    second = sr.file_items(stranded, ledger, now="2026-12-21T11:00:00Z")
    assert second == []
    lines = [json.loads(l) for l in ledger.read_text().splitlines() if l.strip()]
    assert len(lines) == 1
    assert lines[0]["id"] == "stranded-20261220T000002Z-bbbbbbbb"
    assert lines[0]["paths"] == ["c.md"]
    assert lines[0]["state"] is None
