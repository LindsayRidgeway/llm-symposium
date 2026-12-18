"""Tests for scripts/rescue_section_audit.py — section-level strand detection."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import rescue_section_audit as rsa  # noqa: E402


def _git(repo, *a):
    subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)


def _repo(tmp_path):
    r = tmp_path / "r"
    r.mkdir()
    _git(r, "init", "-q", "-b", "main")
    _git(r, "config", "user.email", "t@t")
    _git(r, "config", "user.name", "t")
    (r / "shared.md").write_text("line one\n")
    (r / "old.md").write_text("old\n")
    _git(r, "add", "-A")
    _git(r, "commit", "-q", "-m", "base")
    _git(r, "checkout", "-q", "-b", "rescue/1")
    (r / "shared.md").write_text("line one\nnew section\n")  # section-level strand
    (r / "old.md").write_text("old\nlanded line\n")
    (r / "fresh.md").write_text("new file\n")
    _git(r, "add", "-A")
    _git(r, "commit", "-q", "-m", "rescue: snapshot")
    _git(r, "checkout", "-q", "main")
    (r / "old.md").write_text("old\nlanded line\n")
    _git(r, "add", "-A")
    _git(r, "commit", "-q", "-m", "landed the old.md line")
    return r


def test_section_and_file_strands_are_named(tmp_path):
    r = _repo(tmp_path)
    rows = rsa.audit_branch(str(r), "rescue/1", "main")
    by_path = {x["path"]: x for x in rows}
    assert by_path["shared.md"]["kind"] == "absent_lines"
    assert by_path["shared.md"]["missing_lines"] == 1
    assert by_path["fresh.md"]["kind"] == "absent_file"
    assert by_path["old.md"]["kind"] == "on_base"  # the added line is on main


def test_refs_matching_finds_rescue_branch(tmp_path):
    r = _repo(tmp_path)
    assert rsa.refs_matching(str(r), "rescue/*") == ["rescue/1"]
