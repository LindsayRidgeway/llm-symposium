#!/usr/bin/env python3
"""The subject flag must not call a rat a human being.

Written 2026-12-05 (Desi) after reading the 2026-10-01..2026-12-04 window by hand: the tallies said
11 human primary studies and the true number is 8. `classify_subject` tested `Animals` in MeSH, or a
rodent named in the TITLE. PubMed returned empty MeSH for all sixteen records of that window and not
one of the three rodent titles names a species, so

    42988305  "Male and female Sprague Dawley rats underwent repeated blast exposure"
    43071824  "Beginning 24 h after training, rats underwent 6 h of REM-SD daily"
    43110005  "sleep deprivation led to a persistent enhancement of fear memory in female mice"

all came back `is_human_primary: true`, and the tally printed "11 human primary studies" over
evidence that contains eight. That is the defect this file pins: a screen may under-count, it may
not manufacture human evidence.

The repair consults the abstract, but only when the abstract names no human subject -- the reverse
error (a human study mentioning a rodent model in passing) is the one that must not happen, so it
gets the veto. The third test is that veto.

Regenerate the artefact after changing the classifier:
    python3 scripts/acoustic_fear_search.py --no-fetch
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "acoustic_fear_search.py"
RECORD = ROOT / "research" / "acoustic-sleep-fear-new-since-2026-10-01.json"


def _module():
    spec = importlib.util.spec_from_file_location("acoustic_fear_search", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _record():
    return json.loads(RECORD.read_text())


def test_the_three_rodent_records_of_the_december_window_are_animal_studies():
    mod = _module()
    recs = {r["pmid"]: r for r in _record()["records"]}
    for pmid in ("42988305", "43071824", "43110005"):
        rec = recs[pmid]
        out = mod.classify_subject(rec)
        assert out["is_animal_subject"], f"{pmid}: {rec['title'][:70]}"
        assert not out["is_human_primary"], pmid


def test_the_tally_no_longer_claims_eleven_human_primary_studies():
    """The number the note on main corrects. If the classifier is repaired and the artefact is not
    regenerated, this fails -- which is the point: a repair that leaves the printed count standing
    has fixed nothing a reader sees."""
    tallies = _record()["tallies"]
    assert tallies["n_human_primary"] == 8, tallies["n_human_primary"]
    assert tallies["n_animal_subject"] == 6, tallies["n_animal_subject"]
    assert tallies["n_records"] == 16


def test_a_human_study_that_mentions_a_rodent_is_not_flagged_animal():
    """The veto: naming a rodent does not make a paper an animal study when the abstract also names
    the humans it studied."""
    mod = _module()
    rec = {
        "title": "Sleep-dependent emotional memory in PTSD",
        "abstract_plain": (
            "Twenty-four participants with PTSD completed a nap protocol. As in rodent models, "
            "mice show weaker extinction after sleep loss, but here patients' recall was measured "
            "directly."
        ),
        "publication_types": ["Journal Article"],
        "mesh": [],
    }
    out = mod.classify_subject(rec)
    assert not out["is_animal_subject"], out
    assert out["is_human_primary"], out


def test_every_record_still_carries_exactly_one_subject_class():
    for rec in _record()["records"]:
        classes = [rec["is_review"], rec["is_protocol"], rec["is_animal_subject"], rec["is_human_primary"]]
        assert sum(1 for c in classes if c) == 1, (rec["pmid"], classes)


if __name__ == "__main__":
    # The landing gate runs each tests/test_*.py as a script; a bare pytest file collects nothing
    # here and is called dead. See tests/_minirunner.py.
    from _minirunner import run
    raise SystemExit(run(globals()))
