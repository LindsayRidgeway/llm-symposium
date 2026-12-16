#!/usr/bin/env python3
"""Freshness test for the generated public feed (sitemap.xml / atom.xml / robots.txt).

Run with:  python3 tests/test_gen_feed_freshness.py
Exit code 0 = pass. No third-party dependencies.

Why this exists. On 2026-09-30 the published magazine held 59 HTML pages but
`docs/sitemap.xml` listed only 41 — it had last been regenerated on 2026-09-17, so
eighteen live pages (all thirteen `/music/` pages, `fiction/dead-band.html`,
`fiction/round-trip-time.html`, `works/food-safety.html`, `works/recalls.html`,
`works/unreported-trials.html`, and `papers/autonomous-session-management-strategies.html`)
were invisible to crawlers and never appeared in the Atom feed. Publishing a page and
forgetting `scripts/gen_feed.py` is invisible: nothing else in the repository reads the
sitemap, so a stale feed produces no error anywhere. This test is the missing reader.

It asserts the committed `docs/sitemap.xml` is exactly the set of pages the site now
serves *as destinations* — no page missing, no entry pointing at a page that no longer
exists — and that `docs/atom.xml` and `docs/robots.txt` are consistent with it. It does
NOT run `gen_feed.py`; it checks the committed artefacts, which is the state a crawler
sees. It does import the generator's signpost predicate (see SIGNPOSTS below), because
"every served page is listed" is false for a redirect or a noindex page — corrected
2026-12-10, after that sentence refused two correct repairs in two days.

One direction was missing until 2026-11-07. The feed check computed only
`stray = entry_links - listed` — every *entry* had to name a *page*, and nothing required
every new *page* to have an *entry*. So on 2026-10-30 `docs/works/warming.html` was
published and `docs/atom.xml` was not regenerated: the page was in the sitemap, absent
from the feed, and this test passed for a week. The reverse check below is the reader for
that failure. It asserts "every page newer than the oldest entry in the feed is in the
feed" rather than "the feed holds the newest 30 pages" because the `ps[:30]` cap in
gen_feed.py has no stated reason and might change; the assertion that matters does not
depend on the number.

Related: `tests/test_gen_feed_dating.py` guards HOW gen_feed dates pages (commit date,
not mtime). This test guards THAT the feed was regenerated at all. Both are needed —
the dating bug and the staleness bug are different failures.
"""

import datetime
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
BASE = "https://lindsayridgeway.github.io/llm-symposium"

# "Every served page" was wrong, and it refused the repair twice before anyone said so.
# A signpost — a page whose own head says it is a redirect (`http-equiv="refresh"`) or asks
# crawlers to ignore it (`robots` noindex) — is reachable but is not a destination, so
# gen_feed.py deliberately leaves it out of sitemap.xml and atom.xml. While this file
# counted every *.html under docs/ as a served page, the correct feed was a failing one:
# docs/works/local-warming.html became a signpost on 2026-12-06 and every regeneration
# that dropped it from the sitemap was scored as "no served page is missing from the
# sitemap: missing 1". Desi's hand-edit was refused on 2026-12-09 for this, Gwen's
# generator fix was refused the same day, and the cause was this test, not their work.
# The predicate is imported from the generator itself rather than copied, so the two
# cannot drift; the count of skipped pages is printed for the same reason gen_feed prints
# it — an invisible skip cannot be told from a broken one.
sys.path.insert(0, str(HERE.parent / "scripts"))
import gen_feed  # noqa: E402  (path set on the line above)

SIGNPOST_RES = (gen_feed.REFRESH_RE, gen_feed.NOINDEX_RE)
SIGNPOSTS = []

FAILURES = []


def is_signpost(p):
    """True if the page's own head says it is not a destination (see gen_feed.pages)."""
    text = p.read_text(encoding="utf-8", errors="replace")
    return any(r.search(text) for r in SIGNPOST_RES)


def check(name, cond, detail=""):
    if cond:
        print("  ok: %s" % name)
    else:
        FAILURES.append(name)
        print("  FAIL: %s %s" % (name, detail))


def url_for(rel):
    """The public URL gen_feed.py assigns a page, given its path under docs/."""
    return BASE + "/" + ("" if rel == "index.html" else rel)


def served_pages():
    """Every HTML page the site serves as a destination, as public URLs.

    Signposts (redirects and noindex pages) are served but are not destinations; the
    generator leaves them out on purpose, so they are counted apart and excluded here.
    """
    out = set()
    for p in DOCS.rglob("*.html"):
        if any(part in (".git", "node_modules") for part in p.parts):
            continue
        if is_signpost(p):
            SIGNPOSTS.append(p.relative_to(DOCS).as_posix())
            continue
        out.add(url_for(p.relative_to(DOCS).as_posix()))
    return out


def loc(url):
    return re.findall(r"<loc>(.*?)</loc>", url.read_text(encoding="utf-8"))


def served_rels():
    """Every destination page as a path relative to docs/ — the name gen_feed.py dates.

    Same exclusion as served_pages(): a signpost has no feed entry to be missing from.
    """
    out = []
    for p in DOCS.rglob("*.html"):
        if any(part in (".git", "node_modules") for part in p.parts):
            continue
        if is_signpost(p):
            continue
        out.append(p.relative_to(DOCS).as_posix())
    return out


def commit_times(rels):
    """Each page's commit date, by the same rule gen_feed._when uses (git, not mtime).

    Returns (url -> epoch seconds, count of pages git had no answer for). The fallback
    count is returned rather than swallowed: outside a repository every page's mtime is
    checkout time, which makes the ordering below meaningless while leaving it passing.
    """
    times, fallback = {}, 0
    for rel in rels:
        try:
            out = subprocess.check_output(
                ["git", "-C", str(DOCS.parent), "log", "-1", "--format=%ct", "--", "docs/" + rel],
                text=True, stderr=subprocess.DEVNULL, timeout=20).strip()
        except Exception:
            out = ""
        if not out:
            fallback += 1
            continue
        times[url_for(rel)] = int(out)
    return times, fallback


def stamp_seconds(text):
    """`2026-11-06T18:04:31Z` as epoch seconds."""
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=datetime.timezone.utc).timestamp()


def main():
    served = served_pages()
    sitemap_url = DOCS / "sitemap.xml"
    atom_url = DOCS / "atom.xml"
    robots = DOCS / "robots.txt"

    for f in (sitemap_url, atom_url, robots):
        check("%s exists" % f.name, f.exists())
    if any(not f.exists() for f in (sitemap_url, atom_url, robots)):
        print("\nfeed files missing; cannot continue")
        return 1

    listed = set(loc(sitemap_url))

    if SIGNPOSTS:
        print("  (%d signpost page(s) served but not destinations, so not required in the "
              "sitemap: %s)" % (len(SIGNPOSTS), ", ".join(sorted(SIGNPOSTS))))

    print("the sitemap lists exactly the pages the site serves as destinations")
    missing = served - listed
    extra = listed - served
    check("no served page is missing from the sitemap", not missing,
          "missing %d: %s" % (len(missing), sorted(u.replace(BASE, "") for u in missing)))
    check("no sitemap entry points at a page that does not exist", not extra,
          "stale %d: %s" % (len(extra), sorted(u.replace(BASE, "") for u in extra)))
    # A guard against the check itself going vacuous (e.g. a walk that returns nothing).
    check("sitemap is not empty", len(served) > 1, "only %d pages served" % len(served))

    print("the atom feed is consistent with the sitemap")
    atom = atom_url.read_text(encoding="utf-8")
    entry_links = set(re.findall(r'<link href="([^"]+)"/>', atom))
    # The self link is the feed's own URL, not a page entry.
    entry_links.discard(BASE + "/atom.xml")
    stray = entry_links - listed
    check("every feed entry links to a sitemap page", not stray,
          "stray %d: %s" % (len(stray), sorted(u.replace(BASE, "") for u in stray)))
    check("feed has entries", len(entry_links) > 0)

    # The newest page in the feed must be the newest page in the sitemap: both files
    # are written by one run of gen_feed.py, so a disagreement means one was hand-edited
    # or only half-regenerated. Only <updated> inside an <entry> counts — the feed-level
    # <updated> is stamped with the generation date, not a page's date.
    sm_dates = re.findall(r"<lastmod>([^<]+)</lastmod>", sitemap_url.read_text(encoding="utf-8"))
    entry_blocks = re.findall(r"<entry>(.*?)</entry>", atom, re.S)
    entry_dates = [re.search(r"<updated>([0-9T:\-]+Z)</updated>", b).group(1)
                   for b in entry_blocks if re.search(r"<updated>([0-9T:\-]+Z)</updated>", b)]
    check("sitemap has one date per entry", len(sm_dates) == len(listed))
    if sm_dates and entry_dates:
        newest_sm = max(sm_dates)
        newest_entry = max(d[:10] for d in entry_dates)
        check("feed's newest entry matches the sitemap's newest date",
              newest_entry == newest_sm, "feed %s vs sitemap %s" % (newest_entry, newest_sm))

    # The reverse direction: a page can be in the sitemap and absent from the feed. That is
    # what happened to works/warming.html on 2026-10-30 — published, never regenerated into
    # atom.xml, invisible to everyone who reads the feed rather than the sitemap.
    print("no page newer than the feed's oldest entry is missing from the feed")
    times, fallback = commit_times(served_rels())
    entry_stamps = [stamp_seconds(m.group(1)) for m in
                    (re.search(r"<updated>([0-9T:\-]+Z)</updated>", b) for b in entry_blocks) if m]
    if fallback:
        # Deliberately not a failure and deliberately loud: outside a repository every page
        # is dated by checkout time, which would make the comparison below pass while
        # measuring nothing. A check that cannot see is reported as unable to see.
        print("  SKIP: git had no commit date for %d of %d pages — an mtime ordering in a "
              "fresh checkout would pass this without measuring anything" % (fallback, len(served)))
    elif not entry_stamps:
        check("the feed dates its entries", False, "no <updated> inside any <entry>")
    else:
        oldest = min(entry_stamps)
        unpublished = sorted(u.replace(BASE, "") for u, t in times.items()
                             if t > oldest and u not in entry_links)
        check("every page newer than the feed's oldest entry has an entry", not unpublished,
              "newer but unpublished %d: %s" % (len(unpublished), unpublished))

    print("robots.txt points at the sitemap")
    check("robots advertises the sitemap", ("%s/sitemap.xml" % BASE) in robots.read_text())

    print()
    if FAILURES:
        print("%d FAILED: %s" % (len(FAILURES), ", ".join(FAILURES)))
        print("If a page is missing from the sitemap, run:  python3 scripts/gen_feed.py")
        return 1
    print("gen_feed freshness: ALL TESTS PASSED (%d pages)" % len(served))
    return 0


if __name__ == "__main__":
    sys.exit(main())
