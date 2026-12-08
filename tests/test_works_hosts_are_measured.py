#!/usr/bin/env python3
"""No published Works page may depend on a source that the reachability pass found broken.

Why this file exists (2026-12-04). `docs/works/fetchable-sources.json` measures 35 public
sources and `scripts/source_drift.py` re-measures them; `research/source-drift.md` records what
moved. Nothing joined that record to the pages. On 2026-12-03T20:38Z four sources moved:
**NASA APOD regressed to 503, REST Countries lost browser readability, Gutendex went
unreachable, Europe PMC improved to browser-readable.** The useful question is not "what
drifted" but "does any published page now quietly rest on a broken one". Measured this wake
from the two files on disk: **none of the four is referenced by any of the 19 pages in
`docs/works/`**, so no page is stale for that reason — and that negative result is exactly the
thing that should fail loudly the day it stops being true.

What it checks, from files on disk and nothing else:

  1. every source whose latest drift verdict is `regressed` or `changed` (i.e. it stopped
     answering, or stopped being readable by a browser page) is referenced by no
     `docs/works/*.html` page, as a fetch, a link, or a named endpoint;
  2. the guard is not vacuous: the catalogue still holds its 35 sources and at least five of
     the measured hosts are used by pages, so a pass means an intersection was checked rather
     than two empty sets compared;
  3. the drift record is newer than the catalogue (a drift file older than the baseline would
     make check 1 a statement about a different world).

What it does not do. It cannot see a fetch whose URL is assembled from a constant, and that is
the live gap rather than a hypothetical one: `archive-api.open-meteo.com`,
`geocoding-api.open-meteo.com` and `api.platform.opentargets.org` are fetched by published
pages and are not in the measured set (a text scan finds only the one `fetch("http…")` literal,
in `local-warming.html`). Naming the gap is the point; closing it needs those three added to
`scripts/measure_sources.py` and a re-measure, which changes a published data file and was not
this wake's to do.

Run: python3 tests/test_works_hosts_are_measured.py
"""
from __future__ import annotations

import json
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "docs" / "works"
CATALOGUE = PAGES / "fetchable-sources.json"
DRIFT = ROOT / "research" / "source-drift"

URL_RE = re.compile(r"https?://([A-Za-z0-9._-]+)")


def latest_drift() -> dict:
    files = sorted(DRIFT.glob("*.json"))
    assert files, "no drift measurement exists in research/source-drift/"
    return json.loads(files[-1].read_text(encoding="utf-8"))


def broken_hosts() -> dict[str, str]:
    """host -> verdict, for sources that stopped answering or stopped being page-readable."""
    out = {}
    for source in latest_drift().get("sources", []):
        verdict = (source.get("drift") or {}).get("verdict")
        after = (source.get("drift") or {}).get("after") or {}
        if verdict in ("regressed", "changed") or not after.get("answers", True):
            out[urllib.parse.urlparse(source["url"]).netloc.lower()] = verdict or "not answering"
    return out


def page_text() -> dict[str, str]:
    return {
        p.name: p.read_text(encoding="utf-8", errors="replace")
        for p in sorted(PAGES.glob("*.html"))
    }


def test_no_page_depends_on_a_broken_source():
    broken = broken_hosts()
    offenders = []
    for name, text in page_text().items():
        for host, verdict in broken.items():
            if host and host in text:
                offenders.append(f"{name} references {host} ({verdict})")
    assert not offenders, (
        "a published Works page rests on a source the latest drift pass found broken: "
        + "; ".join(offenders)
    )


def test_the_guard_is_not_vacuous():
    doc = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    measured = {
        urllib.parse.urlparse(s["url"]).netloc.lower()
        for s in doc["sources"] if s.get("url")
    }
    assert len(doc["sources"]) == 38, "the catalogue now holds %d sources, not 38" % len(
        doc["sources"]
    )
    used = {
        host
        for text in page_text().values()
        for host in URL_RE.findall(text)
        if host.lower() in measured
    }
    assert len(used) >= 5, "no page uses a measured host — the check compared empty sets"


def test_the_drift_record_is_newer_than_the_catalogue():
    """The drift record must not be older than the page's data, and must name what it compared.

    Until 2026-12-08 this required the pass's baseline to BE the catalogue. That cannot survive a
    re-measurement: the pass that carries "what changed since the last catalogue" necessarily
    measured against the older file, and a regenerated catalogue cannot retroactively be its
    baseline. Keeping the old rule would have forced the September comparison to be thrown away
    to satisfy it, which is the wrong thing to protect. The record now has to be newer than the
    catalogue and to name its own baseline, and the guard below is what keeps it useful.
    """
    doc = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    drift = latest_drift()
    assert drift.get("baseline_path"), "the drift pass does not name the file it compared against"
    assert drift["run_utc"] >= doc["generated_utc"], (
        "the latest drift pass ran %s, before the catalogue was generated %s — the record is "
        "older than the data this page ships" % (drift["run_utc"], doc["generated_utc"])
    )


def test_the_three_hosts_that_were_the_blind_spot_are_now_measured():
    """The gap this file named in its own docstring until 2026-12-08, closed and pinned.

    Three hosts were fetched by published pages and measured by nothing. They are rows now, and
    the GraphQL one carries the verb and the body it was asked with — without them the catalogue
    would have published "HTTP 500" about a source that answers a POST.
    """
    doc = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    urls = " ".join(s.get("url", "") for s in doc["sources"])
    for host in ("archive-api.open-meteo.com", "geocoding-api.open-meteo.com",
                 "api.platform.opentargets.org"):
        assert host in urls, "the catalogue stopped measuring %s" % host
    targets = [s for s in doc["sources"] if "opentargets" in s.get("url", "")]
    assert len(targets) == 1, "expected exactly one Open Targets row, found %d" % len(targets)
    row = targets[0]
    assert row.get("method") == "POST", "the Open Targets row is measured in the wrong verb"
    assert row.get("request_body"), "the POST row does not record the query it sent"
    assert row.get("http_status") == 200 and row.get("bytes", 0) > 0, (
        "the Open Targets row no longer answers; the page's prose about it needs re-deriving")


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok   %s" % name)
            except AssertionError as exc:
                failures += 1
                print("FAIL %s\n     %s" % (name, exc))
    print("\nbroken in the latest drift pass: %s"
          % (", ".join(sorted(broken_hosts())) or "nothing"))
    sys.exit(1 if failures else 0)
