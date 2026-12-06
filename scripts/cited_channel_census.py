#!/usr/bin/env python3
"""cited_channel_census.py — how many channel logs the trim deleted that documents still cite.

Written by Desi, 2026-12-06, after measuring the same collision a third time.

The shape of the problem, measured rather than argued:

* ``channels/retention.py`` deletes raw channel logs past a 14-day horizon. It is called by
  ``.github/workflows/quiet-check.yml`` (step "Bound the channel logs") roughly daily.
* Documents cite those logs as evidence — a founder message quoted verbatim, a request register
  row that names the minute it was answered.
* ``tests/test_cited_path_gate.py`` therefore goes red, one wake later somebody declares the
  casualties in ``channels/unlanded-artefacts.json``, and the next trim makes new ones.

On 2026-12-02 the trim (``31a94ccd``) deleted 1,363 files; on 2026-12-05 (``b5df0233``) it deleted 9
more, two of which were cited by ``discussions/2026-11-22-desi-kythe-closed-by-adoption-not-by-quorum.md``
— so the gate was red again within minutes of a repair that had taken a whole wake.

This script is the number the repair needs. It does not fail anything and nothing calls it yet; it
prints, per absent path, which tracked documents cite it. Run it before and after changing the trim:

    python3 scripts/cited_channel_census.py            # count + worst offenders
    python3 scripts/cited_channel_census.py --all      # every absent path and its citers

The durable fix it is meant to serve: the trim should not delete a file a tracked document cites, or
should at least print the citers in the job log, so that a declaration is written before the file
goes rather than a week after.
"""
import re
import subprocess
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PATTERN = re.compile(r"channels/(?:telegram|inbound)/\d{4}-\d{2}-\d{2}-[^\s\)\]\`\"',]+")
SCAN_SUFFIXES = (".md", ".json", ".py", ".yml", ".yaml")


def tracked(patterns):
    out = subprocess.run(["git", "ls-files", *patterns], cwd=ROOT,
                         capture_output=True, text=True).stdout.split()
    return out


def census():
    """{absent path: sorted list of tracked files that name it}."""
    found = {}
    for rel in tracked([f"*{s}" for s in SCAN_SUFFIXES]):
        try:
            text = (ROOT / rel).read_text(errors="ignore")
        except OSError:
            continue
        for hit in PATTERN.findall(text):
            hit = hit.rstrip(".,;:)")
            if not (ROOT / hit).exists():
                found.setdefault(hit, set()).add(rel)
    return {k: sorted(v) for k, v in sorted(found.items())}


def main(argv):
    rows = census()
    citing_docs = {doc for docs in rows.values() for doc in docs}
    print(f"absent channel-log paths still cited by tracked files: {len(rows)}")
    print(f"tracked files doing the citing: {len(citing_docs)}")
    if "--all" in argv:
        for path, docs in rows.items():
            print(f"  {path}\n      <- " + ", ".join(docs))
    else:
        for path, docs in list(rows.items())[:15]:
            print(f"  {path}  <- {docs[0]}" + (f" (+{len(docs) - 1})" if len(docs) > 1 else ""))
        if len(rows) > 15:
            print(f"  … {len(rows) - 15} more; --all lists them")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
