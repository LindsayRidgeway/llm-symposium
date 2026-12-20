"""Tests for scripts/pair_mutation_log.py on a fixture log (value-queue a-shim-line-explains-each-vanish)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import pair_mutation_log as pml  # noqa: E402


FIXTURE_EXPLAINED = """\
2026-12-12T16:59:54Z vanished  modified at 2026-12-12T16:42:04Z, clean at 2026-12-12T16:59:54Z, HEAD unmoved — channels/tasks.md (landing 20261212T165753Z-8f35c9ff) by=land_runs(desi@x) pid=92424
2026-12-12T16:59:55Z shim      verb=read-tree pid=30748 ppid=92424 cwd=/Users/x/desi-bot argv=-C /repo read-tree HEAD
2026-12-12T16:59:56Z rescue    branch=rescue/20261212T165955Z paths=27 by=land_runs(desi@x) pid=92424
2026-12-12T16:59:56Z reset     main -> origin/main; work on branch=rescue/20261212T165955Z paths=27 by=land_runs(desi@x) pid=92424
2026-12-12T16:59:56Z shim      verb=reset pid=31054 ppid=92424 cwd=/Users/x/desi-bot argv=-C /repo reset -q --hard origin/main
2026-12-12T17:00:58Z checkout  aaaa -> bbbb branch=1 pid=1
"""

# Same vanished row, but no shim/lander line carries pid 92424 inside the window.
FIXTURE_UNEXPLAINED = """\
2026-12-12T16:59:54Z vanished  modified at 2026-12-12T16:42:04Z, clean at 2026-12-12T16:59:54Z, HEAD unmoved — channels/tasks.md (landing 20261212T165753Z-8f35c9ff) by=land_runs(desi@x) pid=92424
2026-12-12T17:30:00Z shim      verb=reset pid=31054 ppid=92424 cwd=/Users/x/desi-bot argv=-C /repo reset -q --hard origin/main
"""


def test_fixture_rows_pair_with_their_shim_lines():
    rows = pml.parse_rows(FIXTURE_EXPLAINED)
    pairs, unexplained = pml.pair(rows)
    assert unexplained == []
    # two targets: the vanished row and the reset lander row
    assert len(pairs) == 2
    kinds = {t["kind"] for t, _, _ in pairs}
    assert kinds == {"vanished", "reset"}
    for target, explainer, why in pairs:
        assert explainer["line"] != target["line"]
        assert explainer["kind"] in ("shim", "rescue", "reset")


def test_fixture_without_explainer_is_reported():
    rows = pml.parse_rows(FIXTURE_UNEXPLAINED)
    pairs, unexplained = pml.pair(rows)
    assert pairs == []
    assert len(unexplained) == 1
    target, why = unexplained[0]
    assert target["kind"] == "vanished"
    assert "92424" in why


def test_vanished_paths_are_parsed_and_explainers_name_none():
    rows = pml.parse_rows(FIXTURE_EXPLAINED + "2026-12-12T16:59:57Z vanished  modified at 2026-12-12T16:42:04Z, clean at 2026-12-12T16:59:57Z, HEAD unmoved \u2014 a.md; b.md (landing 20261212T165753Z-8f35c9ff) by=land_runs(desi@x) pid=92424\n")
    van = [r for r in rows if r["kind"] == "vanished"]
    assert van[0]["paths"] == ["channels/tasks.md"]
    assert van[1]["paths"] == ["a.md", "b.md"]
    target_paths, named_explainers = pml.path_match_basis(rows)
    assert target_paths == 3
    assert named_explainers == 0  # shim is argv only; rescue/reset carry paths=<count>


def test_cli_exit_status_and_read_only(tmp_path):
    good = tmp_path / "good.log"
    good.write_text(FIXTURE_EXPLAINED)
    before = good.read_text()
    assert pml.main(["--log", str(good)]) == 0
    assert good.read_text() == before  # read-only: the log is untouched

    bad = tmp_path / "bad.log"
    bad.write_text(FIXTURE_UNEXPLAINED)
    assert pml.main(["--log", str(bad)]) == 1


if __name__ == "__main__":
    import tempfile, pathlib
    d = pathlib.Path(tempfile.mkdtemp())
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn(d)
                print("ok", name)
            except TypeError:
                fn()
                print("ok", name)
