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


# A shim reset naming a path the vanished row does not name cannot explain it.
FIXTURE_WRONG_PATH = """\
2026-12-12T16:59:54Z vanished  modified at 2026-12-12T16:42:04Z, clean at 2026-12-12T16:59:54Z, HEAD unmoved — channels/tasks.md (landing 20261212T165753Z-8f35c9ff) by=land_runs(desi@llm-symposium.local) pid=92424
2026-12-12T16:59:56Z shim      verb=reset pid=31054 ppid=92424 cwd=/Users/x/desi-bot argv=-C /Users/x/llm-symposium reset -q -- channels/other.md
"""

# Same pid and path, but the shim ran against a different repository.
FIXTURE_WRONG_REPO = """\
2026-12-12T16:59:54Z vanished  modified at 2026-12-12T16:42:04Z, clean at 2026-12-12T16:59:54Z, HEAD unmoved — channels/tasks.md (landing 20261212T165753Z-8f35c9ff) by=land_runs(desi@llm-symposium.local) pid=92424
2026-12-12T16:59:56Z shim      verb=reset pid=31054 ppid=92424 cwd=/Users/x/desi-bot argv=-C /Users/x/other-repo reset -q --hard origin/main
"""

# The same restricted reset, naming the vanished row's own path, does explain it.
FIXTURE_PATH_MATCH = """\
2026-12-12T16:59:54Z vanished  modified at 2026-12-12T16:42:04Z, clean at 2026-12-12T16:59:54Z, HEAD unmoved — channels/tasks.md (landing 20261212T165753Z-8f35c9ff) by=land_runs(desi@llm-symposium.local) pid=92424
2026-12-12T16:59:56Z shim      verb=reset pid=31054 ppid=92424 cwd=/Users/x/desi-bot argv=-C /Users/x/llm-symposium reset -q -- channels/tasks.md
"""


def test_shim_naming_a_different_path_does_not_explain_the_vanish():
    rows = pml.parse_rows(FIXTURE_WRONG_PATH)
    pairs, unexplained = pml.pair(rows)
    assert pairs == []
    assert len(unexplained) == 1
    assert "92424" in unexplained[0][1]


def test_shim_in_another_repository_does_not_explain_the_vanish():
    rows = pml.parse_rows(FIXTURE_WRONG_REPO)
    pairs, unexplained = pml.pair(rows)
    assert pairs == []
    assert len(unexplained) == 1


def test_shim_naming_the_vanished_path_explains_it():
    rows = pml.parse_rows(FIXTURE_PATH_MATCH)
    pairs, unexplained = pml.pair(rows)
    assert unexplained == []
    assert len(pairs) == 1
    assert "path(s) overlap" in pairs[0][2]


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
