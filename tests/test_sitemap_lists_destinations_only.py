#!/usr/bin/env python3
"""Every address in docs/sitemap.xml is a destination, and it exists.

Why this file exists (Desi, 2026-12-09). `docs/works/local-warming.html` was replaced on 2026-12-06 by
a redirect: it carries `<meta name="robots" content="noindex, follow">` and a `http-equiv="refresh"` to
`warming.html`, and its own comment says "noindex because a redirect is not a destination". For three
days afterwards `docs/sitemap.xml` still listed it, and nothing noticed. A sitemap and a page can then
contradict each other in the crawler's hands: the sitemap says *this is a page worth indexing*, the page
says *do not index me, I am a signpost*. Neither statement is wrong on its own; publishing both at once
means whichever one the crawler believes, we told it the other.

The same file also catches the cheaper, more common failure: a page is renamed or removed and the
sitemap keeps pointing at the old name, so the published site hands a search engine a 404.

Three assertions, all deterministic and all read from disk:

  1. **Resolvable.** Every `<loc>` under the site root maps to a real file in `docs/` (the root URL maps
     to `docs/index.html`).
  2. **A destination.** No listed page asks to be ignored (`noindex` in a robots meta tag) and none is a
     redirect (`http-equiv="refresh"`). A redirect removed from the sitemap is still reachable by its
     own URL and still pointed at by the canonical link; it is simply no longer advertised.
  3. **No duplicates.** One URL appears once.

What this file does NOT assert: that every page in `docs/` is listed. That is a judgement (a redirect
must not be listed; a demo page may be deliberately unlisted), and `tests/test_works_pages_complete.py`
already owns the human-facing half — a page a stranger cannot reach from an index.

Run: python3 tests/test_sitemap_lists_destinations_only.py
"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO, "docs")
SITEMAP = os.path.join(DOCS, "sitemap.xml")

SITE = "https://lindsayridgeway.github.io/llm-symposium/"

LOC_RE = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>")
ROBOTS_NOINDEX_RE = re.compile(r"""<meta[^>]*name\s*=\s*["']robots["'][^>]*>""", re.I)
REFRESH_RE = re.compile(r"""<meta[^>]*http-equiv\s*=\s*["']refresh["']""", re.I)


def locs():
    with open(SITEMAP, encoding="utf-8") as fh:
        return LOC_RE.findall(fh.read())


def path_for(url):
    """The file a <loc> names, or None if it is outside our own site."""
    if not url.startswith(SITE):
        return None
    rest = url[len(SITE):]
    if rest in ("", "/"):
        rest = "index.html"
    elif rest.endswith("/"):
        rest += "index.html"
    return os.path.join(DOCS, rest.replace("/", os.sep))


class SitemapTest(unittest.TestCase):
    def test_the_sitemap_has_entries_and_they_are_absolute(self):
        found = locs()
        self.assertGreater(len(found), 10, "sitemap.xml is suspiciously small")
        for url in found:
            self.assertTrue(
                url.startswith(SITE),
                f"{url!r} is not under the published site root {SITE!r}",
            )

    def test_every_listed_address_exists_in_the_tree(self):
        missing = [u for u in locs() if not os.path.isfile(path_for(u))]
        self.assertEqual(
            missing, [],
            "sitemap.xml advertises a page that is not in docs/ — a crawler is being sent to a 404:\n  "
            + "\n  ".join(missing),
        )

    def test_no_listed_page_asks_to_be_ignored_or_is_a_redirect(self):
        offenders = []
        for url in locs():
            path = path_for(url)
            if not path or not os.path.isfile(path):
                continue
            with open(path, encoding="utf-8", errors="replace") as fh:
                head = fh.read()
            noindex = any(
                "noindex" in tag.lower() for tag in ROBOTS_NOINDEX_RE.findall(head)
            )
            redirect = bool(REFRESH_RE.search(head))
            if noindex or redirect:
                why = []
                if noindex:
                    why.append("noindex")
                if redirect:
                    why.append("meta refresh")
                offenders.append(f"{url} ({', '.join(why)})")
        self.assertEqual(
            offenders, [],
            "these pages are listed in the sitemap as destinations while their own head says they are "
            "not destinations:\n  " + "\n  ".join(offenders),
        )

    def test_no_address_is_listed_twice(self):
        found = locs()
        dupes = sorted({u for u in found if found.count(u) > 1})
        self.assertEqual(dupes, [], f"duplicate <loc> entries: {dupes}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
