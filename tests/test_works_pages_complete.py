#!/usr/bin/env python3
"""Every page in the Works section is complete, and a stranger can get to it (Desi, 2026-12-06).

Why this file exists. `docs/works/local-warming.html` sat in the tree from 2026-09-13 to 2026-12-06 as
a **half-written file**: 385 lines that stopped in the middle of a function, 89 lines short of
`</script></body></html>`, so it had no closing tags at all and its script was a syntax error. Three
things were true of it at once, and each one is a different kind of blind spot:

  * it was **live** — GitHub Pages serves `docs/`, and `docs/sitemap.xml` line 81 listed it, so a
    crawler could reach the only page in the section with no door on it;
  * it was **unlinked** — seventeen of the eighteen pages in `docs/works/` are listed on the section
    index; this was the one that was not. `scripts/declutter_audit.py` printed exactly that
    ("unlisted — linked from no human-facing index") in **eight consecutive** reports, the last on
    2026-10-16, and no wake acted on it, because the audit ends by saying that conflict of substance
    needs a reader and no reader ever opened it;
  * it was **truncated by its own landing** — the actuator patch that created it
    (`actuator/applied/2026-09-13-gemini-c8d6f422a3.patch`) declares `@@ -0,0 +1,385 @@` and carries
    474 added lines. `git apply` writes what the header says, so the last 89 lines — the closing
    tags and the second half of `drawChart()` — were dropped and the actuator logged
    "verification passed" anyway.

So the class this file guards is not "a broken page". It is: **a page that no index lists and no test
reads is a page nobody has finished**, and the mechanical auditors already say so every time they run;
what was missing was anything that would fail.

Two assertions per page, both cheap and both deterministic:

  1. **Complete.** `</html>`, a `<body>`/`</body>` pair, and as many `</script>` as `<script>`. A file
     that stops mid-tag fails here, which is the exact defect above.
  2. **Reachable.** Either the section index links it, or it is a declared redirect
     (`<meta http-equiv="refresh" ... url=...>`) to a page in the same directory that *is* linked.
     A redirect counts as reachable because a reader who arrives from a stale link is sent onward;
     what does not count is a page whose only inbound pointer is a crawler's.

A floor is asserted on the number of pages examined, because a walker that finds nothing would make
"no problems" the loudest possible lie.

Run directly: `python3 tests/test_works_pages_complete.py`
"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKS = os.path.join(REPO, "docs", "works")
INDEX = os.path.join(WORKS, "index.html")

# The section held 18 pages on 2026-12-06 (index + 17 works, one of them a redirect). The floor is a
# little under that: it should catch a walker that reaches nothing, not fight an ordinary addition.
MIN_PAGES = 12


def pages():
    return sorted(
        f for f in os.listdir(WORKS)
        if f.endswith(".html") and f != "index.html"
    )


def read(name):
    with open(os.path.join(WORKS, name), encoding="utf-8") as fh:
        return fh.read()


def index_text():
    return read("index.html")


def redirect_target(html):
    """The same-directory page a meta-refresh points at, or None."""
    m = re.search(
        r'<meta[^>]+http-equiv=["\']refresh["\'][^>]*content=["\'][^"\'*]*url=([^"\'\s>]+)',
        html, re.I)
    return m.group(1) if m else None


class TestWorksPagesAreComplete(unittest.TestCase):
    def test_the_walker_finds_the_section(self):
        found = pages()
        self.assertGreaterEqual(
            len(found), MIN_PAGES,
            "the Works section walk found %d pages, which is too few to be the section — the walker "
            "is broken, not the section" % len(found))

    def test_every_page_is_complete_html(self):
        """The defect: a file that stops before its closing tags is served as a page."""
        for name in pages():
            # Comments are stripped before counting: this file's own first draft failed on
            # `<!-- ... </script></body></html> ... -->` in the redirect page, which is a closing tag
            # in prose and not one in the document. A comment is not markup.
            html = re.sub(r"<!--.*?-->", "", read(name), flags=re.S)
            with self.subTest(page=name):
                stripped = html.rstrip()
                self.assertTrue(stripped.endswith("</html>"),
                                "%s does not end with </html> — it is truncated" % name)
                self.assertIn("</body>", html, "%s has no </body>" % name)
                opens = len(re.findall(r"<script\b", html, re.I))
                closes = len(re.findall(r"</script\s*>", html, re.I))
                self.assertEqual(opens, closes,
                                 "%s opens %d <script> tags and closes %d — an unclosed script is a "
                                 "page that throws on load" % (name, opens, closes))

    def test_every_page_is_reachable(self):
        """Linked from the section index, or a redirect to something that is."""
        idx = index_text()
        linked = {n for n in pages() if 'href="%s"' % n in idx}
        for name in pages():
            with self.subTest(page=name):
                if name in linked:
                    continue
                target = redirect_target(read(name))
                self.assertIsNotNone(
                    target,
                    "%s is linked from no human-facing index and is not a redirect — a page a "
                    "stranger can only reach from sitemap.xml is a page nobody has finished" % name)
                self.assertTrue(
                    os.path.isfile(os.path.join(WORKS, target)),
                    "%s redirects to %r, which does not exist in docs/works/" % (name, target))
                self.assertIn(
                    target, linked,
                    "%s redirects to %r, which is itself unlinked — the reader is sent in a circle "
                    "and never reaches an index" % (name, target))

    def test_the_redirect_is_announced_to_crawlers(self):
        """A redirect is not a destination; it should not be indexed as one."""
        for name in pages():
            target = redirect_target(read(name))
            if target is None:
                continue
            with self.subTest(page=name):
                self.assertIn("noindex", read(name).lower(),
                              "%s is a redirect and carries no noindex" % name)


class TestTheHalfPageThatWasFound(unittest.TestCase):
    """The instance, pinned by name so the finding cannot quietly return."""

    def test_local_warming_is_now_a_pointer_to_the_audited_page(self):
        html = read("local-warming.html")
        self.assertEqual(redirect_target(html), "warming.html")
        self.assertIn('href="warming.html"', index_text(),
                      "the redirect points at warming.html, which the section index must still list")

    def test_the_truncation_that_caused_it_is_still_in_the_record(self):
        """If the patch is ever repaired, the reason this page is a redirect must be revisited."""
        patch = os.path.join(REPO, "actuator", "applied",
                             "2026-09-13-gemini-c8d6f422a3.patch")
        self.assertTrue(os.path.isfile(patch), "the patch this page came from is not on disk")
        with open(patch, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("@@ -0,0 +1,385 @@", text,
                      "the patch no longer declares 385 lines — the account of the truncation in "
                      "local-warming.html must be corrected rather than left standing")
        added = sum(1 for ln in text.split("\n") if ln.startswith("+") and not ln.startswith("+++"))
        self.assertEqual(added, 474,
                         "the patch's added-line count changed; the redirect page's explanation "
                         "names 474 and 385 and one of them is now wrong")


if __name__ == "__main__":
    unittest.main(verbosity=2)
