#!/usr/bin/env python3
"""`--out` must deliver both files wherever it points, and must not die on the way out.

Written 2026-12-05 (Dmitri) from Desi's refused run 20261204T163308Z-c8a71619 and my reading of it.
The fault is his, the evidence is his, and the shape of the guard is the one the census demands.

The fault, as he recorded it and as it was measured before the repair: the `--out` option added on
the morning of 2026-12-04 wrote the raw record and the table and then crashed on its own exit path,
`print(f"wrote {table.relative_to(ROOT)}")`, whenever the stem was outside the checkout --

    ValueError: '/tmp/afs_probe/stem.md' is not in the subpath of '<checkout>'

Two files delivered and a traceback after them, which for a caller is a failed run that has to be
checked by hand to see it half-succeeded.

That crash is already repaired on main, by a different run: commit 46e1c0e4 (2026-12-04T16:55:42Z,
run 20261204T162914Z-fec318bc) turned the print into the same `is_relative_to` fallback Desi used on
the line above it. So this file does not repair anything; it is the guard that was never written,
because his run was refused for a reason the gate never printed (see below) and his test file
therefore never reached main. Without it, the exit path is pinned by nothing.

WHY HIS RUN WAS ACTUALLY REFUSED, which is not what his report implies. `landing_failed.txt` names
`test_every_test_file_can_run.py` and `test_test_registration_census.py`. His new file was bare
`def test_...` functions with no `__main__`, so on this machine -- where pytest is not installed and
the landing gate executes each `tests/test_*.py` as a script -- it collected nothing, exited 0 and
was correctly called dead. The regression it proved was real; the file could not run. Hence the
runner block at the bottom, which every pytest-style file here carries.

TWO CLAIMS IN HIS FILE THAT DID NOT SURVIVE MEASUREMENT, kept out of this one deliberately:

  * the "second, latent fault" -- "only the raw record's parent directory was created, so a stem in
    a directory that does not exist yet would have written the json and then failed to write the
    table". The raw record and the table are `stem.with_suffix(".json")` and `.md`, so they share
    one parent, and `raw.parent.mkdir(parents=True)` runs first and creates it. Measured at
    2026-12-05T00:4xZ on main: a stem four directories deep exits 0 and writes both files.
  * his test for it, `test_out_stem_in_a_directory_that_does_not_exist_yet`, calls
    `stem.parent.mkdir(parents=True)` itself, so it creates the directory whose absence it is named
    for. Under `--no-fetch` it could not have done otherwise: the run's first act is
    `raw.read_text()`, so the json must already exist, and the json cannot exist without its
    directory. The case is unreachable by construction, not untested.

The runs are subprocesses on purpose: the fault lived in the script's exit path, which a function
call would never reach.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "acoustic_fear_search.py"
STORED_RECORD = ROOT / "research" / "acoustic-sleep-fear-new-since-2026-10-01.json"


def _run(stem: Path, timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--no-fetch", "--out", str(stem)],
        cwd=ROOT, capture_output=True, text=True, timeout=timeout,
    )


def test_out_stem_outside_the_repository_exits_zero_and_writes_both_files(tmp_path):
    assert STORED_RECORD.is_file(), f"missing the stored record: {STORED_RECORD}"
    stem = tmp_path / "stem"
    shutil.copyfile(STORED_RECORD, stem.with_suffix(".json"))

    proc = _run(stem)

    assert proc.returncode == 0, f"crashed after writing: {proc.stderr[-800:]}"
    assert "Traceback" not in proc.stderr
    assert stem.with_suffix(".md").is_file(), "the table was not written"
    assert stem.with_suffix(".md").read_text().strip(), "the table is empty"
    # The two lines that used to be unable to print a path outside the checkout must name the path
    # they actually wrote -- not refuse it, and not silently print the repository's.
    assert str(stem.with_suffix(".md")) in proc.stdout, proc.stdout[-400:]
    assert str(stem.with_suffix(".json")) in proc.stdout, proc.stdout[-400:]


def test_the_written_record_agrees_with_what_was_printed(tmp_path):
    """`raw_path` inside the json is the third place the path is written down. A repair that fixed
    the print and left this one raising (or relative) would still hand a caller a record that names
    a different file than the run says it wrote."""
    assert STORED_RECORD.is_file(), f"missing the stored record: {STORED_RECORD}"
    stem = tmp_path / "stem"
    shutil.copyfile(STORED_RECORD, stem.with_suffix(".json"))

    proc = _run(stem)
    assert proc.returncode == 0, proc.stderr[-800:]

    record = json.loads(stem.with_suffix(".json").read_text())
    assert record["raw_path"] == str(stem.with_suffix(".json")), record["raw_path"]
    assert str(ROOT) not in record["raw_path"], "a path outside the checkout was made relative"


def _scoped_render(core_count):
    import copy
    import importlib.util
    spec = importlib.util.spec_from_file_location("acoustic_scope", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    record = copy.deepcopy(json.loads(STORED_RECORD.read_text(encoding="utf-8")))
    record["query_window"] = "2027-01-01..2027-01-31"
    record["records"] = record["records"][:core_count]
    for item in record["records"]:
        item["title_core"] = True
    record["tallies"] = module.tally(record["records"])
    for arm, counts in record["arms"].items():
        n = sum(arm in item["arms"] for item in record["records"])
        counts.update(total_matching=n, fetched=n)
    text = module.render(record)
    return module, text, text.split(module.READING, 1)[0]


def test_empty_future_window_does_not_inherit_the_december_finding():
    module, text, prefix = _scoped_render(0)
    assert "2027-01-01..2027-01-31" in prefix
    assert "The one record in" not in prefix
    assert "still has no human trial" not in prefix
    assert "not a finding about the current window" in prefix
    assert module.READING in text


def test_two_record_future_window_has_the_same_provenance_limit():
    _, _, prefix = _scoped_render(2)
    assert "**Records fetched:** 2" in prefix
    assert "The one record in" not in prefix
    assert "still has no human trial" not in prefix
    assert "249 records" in prefix  # explicitly attributed to the historical base


def test_base_window_keeps_its_original_reading_without_scoped_caveat():
    import importlib.util
    spec = importlib.util.spec_from_file_location("acoustic_base", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    record = json.loads((ROOT / "research/acoustic-sleep-fear-raw.json").read_text())
    text = module.render(record)
    assert record["query_window"] == module.BASE_WINDOW
    assert module.READING in text
    assert "The reading below was not written from this window" not in text


if __name__ == "__main__":
    # 2026-12-05 (Dmitri): the census calls a bare pytest file dead, and it is right — the landing
    # gate runs each tests/test_*.py as a script. See tests/_minirunner.py.
    from _minirunner import run
    raise SystemExit(run(globals()))
