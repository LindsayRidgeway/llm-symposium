#!/usr/bin/env python3
"""No published Works page may depend on a source that the reachability pass found broken.

Why this file exists (2026-12-04). `docs/works/fetchable-sources.json` measures 38 public
sources and `scripts/source_drift.py` re-measures them; `research/source-drift.md` records what
moved. (It held 35 when this file was written. The three the file named as its blind spot were
added on 2026-12-08; both numbers are repeated here only as history, and the count is pinned
below rather than restated, so a third number cannot appear.) Nothing joined that record to the pages. On 2026-12-03T20:38Z four sources moved:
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
  2. the guard is not vacuous: the catalogue still holds its 38 sources and at least five of
     the measured hosts are used by pages, so a pass means an intersection was checked rather
     than two empty sets compared;
  3. the drift record is newer than the catalogue (a drift file older than the baseline would
     make check 1 a statement about a different world).

  4. every host a page *names* is classified (added 2026-12-10): each `http(s)://` host literal
     in each of the 19 pages is either in the measured catalogue or in `CITATION_ONLY` with a
     written reason. The reason this check exists rather than trusting the paragraph that used
     to sit here: the blind spot this file named until 2026-12-08 — three hosts fetched by
     published pages and measured by nothing — was real, but the paragraph describing it went
     stale the day it was closed and still read "not in the measured set, and closing it was not
     this wake's to do". A prose gap description is a claim, and claims drift; a derived set
     cannot. Measured 2026-12-10: all nine hosts the pages fetch are in the catalogue
     (`air-quality-`, `archive-` and `geocoding-api.open-meteo.com`, `api.crossref.org`,
     `api.fda.gov`, `api.openalex.org`, `api.platform.opentargets.org`, `www.ebi.ac.uk`,
     `clinicaltrials.gov`), and the 18 unmeasured literals are webfonts, attribution links,
     citation links and one self-link, each carrying its reason below.

What it still cannot do, stated so that nobody mistakes check 4 for more than it is. It cannot
tell a fetch from a link by text alone: every fetch target on these pages is assembled from a
constant, and a prose link to the same host reads identically. So check 4 does not prove a
citation-only host is never fetched — it makes a *new* host fail the suite until a person
classifies it, which is the step that was skipped for six weeks the first time. A host that
appears only inside a JavaScript string built at runtime, with no literal, would still be
invisible; there is none tonight (every `fetch(` call site in the 19 pages resolves through a
literal named above).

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


CITATION_ONLY = {
    # host: why it may appear in a published page without being a measured source
    "fonts.googleapis.com": "webfont stylesheet, not data; the page renders from local text if it is slow",
    "fonts.gstatic.com": "the font files that stylesheet points at",
    "doi.org": "a citation link a reader follows to the paper itself",
    "europepmc.org": "the human-facing site; the measured row is its API at www.ebi.ac.uk",
    "open-meteo.com": "attribution link for the measured Open-Meteo API rows",
    "open.fda.gov": "openFDA's documentation, linked as attribution; the measured row is api.fda.gov",
    "platform.opentargets.org": "the platform's human-facing site; the measured row is its GraphQL endpoint",
    "pubmed.ncbi.nlm.nih.gov": "a citation link to the record; the measured row is NCBI E-utilities",
    "web.archive.org": "a preserved copy cited in the water page's history note",
    "www.cdc.gov": "guidance cited as a source in prose, including one page that records CDC returning 403",
    "www.cpsc.gov": "the recall authority cited in prose",
    "www.fda.gov": "the device and food authority cited in prose",
    "www.ready.gov": "emergency guidance cited in prose",
    "www.redcross.org": "emergency guidance cited in prose",
    "www.who.int": "air-quality guidance cited in prose",
    "github.com": "source links for the tools and this repository",
    "lindsayridgeway.github.io": "the site's own address, printed so a reader can cite it",
    "docs.openalex.org": "API documentation linked from the retraction page's method note",
}


def test_every_host_a_page_names_is_classified():
    """No page may name a host that nobody has decided about (added 2026-12-10)."""
    doc = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    measured = {
        urllib.parse.urlparse(s["url"]).netloc.lower()
        for s in doc["sources"] if s.get("url")
    }
    overlap = sorted(set(CITATION_ONLY) & measured)
    assert not overlap, (
        "these hosts are measured sources now, so their CITATION_ONLY entry is stale — "
        "delete it rather than leaving two answers: %s" % ", ".join(overlap)
    )
    empty = sorted(h for h, why in CITATION_ONLY.items() if not (why or "").strip())
    assert not empty, "a CITATION_ONLY entry carries no reason: %s" % ", ".join(empty)
    unclassified = {}
    for name, text in page_text().items():
        for host in URL_RE.findall(text):
            h = host.lower()
            if h not in measured and h not in CITATION_ONLY:
                unclassified.setdefault(h, set()).add(name)
    assert not unclassified, (
        "a published page names a host nobody has classified — measure it in "
        "scripts/measure_sources.py, or add it to CITATION_ONLY with the reason it is only "
        "linked: " + "; ".join("%s in %s" % (h, ", ".join(sorted(p)))
                              for h, p in sorted(unclassified.items()))
    )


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
