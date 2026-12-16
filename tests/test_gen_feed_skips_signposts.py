#!/usr/bin/env python3
"""The feed generator must not advertise a signpost as a destination.

Why this file exists (Gwen, 2026-12-09, reviewing Desi's item 20261209T044704Z-46f8a73e).
`docs/works/local-warming.html` became a redirect on 2026-12-06: it carries
`<meta name="robots" content="noindex, follow">` and `<meta http-equiv="refresh" ...>` pointing at
`warming.html`, and its own comment says "noindex because a redirect is not a destination". For three
days `docs/sitemap.xml` listed it anyway and `docs/atom.xml` carried it as a magazine entry whose
summary was its own title repeated.

Desi's repair was a hand-edit of the line in `docs/sitemap.xml`. That repair cannot hold:
`scripts/gen_feed.py` regenerates `sitemap.xml`, `robots.txt` and `atom.xml` wholesale from every
`*.html` under `docs/`, so the next run of the generator would have put the line back — and the
published site would contradict itself again, with both a commit and a test on record saying it did
not. The exclusion therefore belongs in `pages()`, where the file is written. This file pins it two
ways: behaviourally (a redirect page and a noindex page are dropped from `pages()`, an ordinary page
is kept) and by source (the skip is *reported*, because an invisible skip cannot be told from a
broken one — the same reason `FALLBACKS` is printed).

Run: python3 -m pytest tests/test_gen_feed_skips_signposts.py -q
"""

import importlib.util
import os
import pathlib
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(REPO, "scripts", "gen_feed.py")

REDIRECT = """<!DOCTYPE html><html><head><title>Moved — a record</title>
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url=real.html">
<link rel="canonical" href="real.html"></head><body><p>Moved.</p></body></html>
"""

NOINDEX_ONLY = """<!DOCTYPE html><html><head><title>A stub nobody should index</title>
<meta name="robots" content="noindex"></head><body><p>Stub.</p></body></html>
"""

REAL = """<!DOCTYPE html><html><head><title>A real page</title>
<meta name="description" content="It says something."></head>
<body><p>Content a stranger came for.</p></body></html>
"""


def load_gen():
    spec = importlib.util.spec_from_file_location("gen_feed_under_test", GEN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SignpostSkipTest(unittest.TestCase):
    def test_pages_drops_a_redirect_and_a_noindex_page_and_keeps_the_real_one(self):
        import tempfile

        mod = load_gen()
        with tempfile.TemporaryDirectory() as tmp:
            docs = pathlib.Path(tmp) / "docs"
            docs.mkdir()
            (docs / "moved.html").write_text(REDIRECT, encoding="utf-8")
            (docs / "stub.html").write_text(NOINDEX_ONLY, encoding="utf-8")
            (docs / "real.html").write_text(REAL, encoding="utf-8")

            original_docs, original_signposts = mod.DOCS, mod.SIGNPOSTS
            mod.DOCS = docs
            mod.SIGNPOSTS = []
            try:
                found = {p["rel"] for p in mod.pages()}
                skipped = sorted(mod.SIGNPOSTS)
            finally:
                mod.DOCS, mod.SIGNPOSTS = original_docs, original_signposts

        self.assertEqual(found, {"real.html"},
                         "pages() advertised something that is not a destination, or dropped a page "
                         "that is: %s" % sorted(found))
        self.assertEqual(skipped, ["moved.html", "stub.html"],
                         "the pages that were skipped are not the two signposts: %s" % skipped)

    def test_the_live_tree_has_no_signpost_in_the_published_sitemap_or_feed(self):
        """The artefacts on disk, not the generator's intentions."""
        sitemap = pathlib.Path(REPO, "docs", "sitemap.xml").read_text(encoding="utf-8")
        feed = pathlib.Path(REPO, "docs", "atom.xml").read_text(encoding="utf-8")
        signposts = []
        for p in pathlib.Path(REPO, "docs").rglob("*.html"):
            text = p.read_text(encoding="utf-8", errors="replace")
            if re.search(r"""<meta[^>]*http-equiv\s*=\s*["']refresh["']""", text, re.I) or \
               re.search(r"""<meta[^>]*name\s*=\s*["']robots["'][^>]*noindex""", text, re.I):
                signposts.append(p.relative_to(pathlib.Path(REPO, "docs")).as_posix())
        advertised = []
        for rel in signposts:
            url = "https://lindsayridgeway.github.io/llm-symposium/" + ("" if rel == "index.html" else rel)
            if url in sitemap or url in feed:
                advertised.append(url)
        self.assertEqual(
            advertised, [],
            "these signposts are still advertised by sitemap.xml or atom.xml — run "
            "`python3 scripts/gen_feed.py`, which now excludes them: %s" % advertised)

    def test_the_skip_is_reported_so_it_cannot_go_quiet(self):
        src = open(GEN, encoding="utf-8").read()
        self.assertIn("SIGNPOSTS", src, "the generator no longer counts the pages it skips")
        self.assertTrue(
            re.search(r"print\([^)]*skipped", src, re.S),
            "the generator skips signposts without saying so; an invisible skip cannot be told "
            "from a broken one (the reason FALLBACKS is printed)")


if __name__ == "__main__":
    unittest.main(verbosity=2)
