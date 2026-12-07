#!/usr/bin/env python3
"""Tests for `scripts/hosts_watch.py`. Offline — canned text, no network.

Why these exist. The script's only value is that a wake can trust its report
without re-reading four web pages by hand. Two things can quietly break that:
the HTML-to-text step (a page that renders as one long line, so `mentions`
finds nothing and "not mentioned" reads as "model is fine"), and the yardstick
itself — `ROUTES` drifting away from what the commons actually runs. Both are
pinned here. The network path is deliberately not tested.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import hosts_watch as hw  # noqa: E402

DOC = ROOT / "research" / "hosts-watch.md"


class RoutesPinnedToTheSettingsTest(unittest.TestCase):
    """`ROUTES` claims its source of truth is `governance/model-settings.md`; nothing checked that.

    On 2026-12-06 both files said Desi ran `deepseek-chat`/`deepseek/deepseek-chat`, ids that had left
    DeepSeek's catalogue in July, while the bot actually ran `deepseek-flash` — so the watch could not
    fire for that seat and the retirement watch read a route nobody took. The docstring's "keep the two
    in step" was a promise with no test behind it; this is the test.

    Named apart from `YardstickTest` below on purpose: a second class of the same name in one module
    replaces the first in the module namespace, so this one did not run at all until 2026-12-07, when
    the reading wake that checked the repair found it shadowed. `pytest --collect-only` is the check:
    every test named here must appear in it.
    """

    def test_every_route_id_is_named_in_the_settings_table(self):
        settings = (ROOT / "governance" / "model-settings.md").read_text()
        missing = [m for _a, _r, m, _k in hw.ROUTES if ("`%s`" % m) not in settings and m not in settings]
        self.assertEqual(missing, [], "ROUTES names ids governance/model-settings.md does not: %s" % missing)

    def test_desi_rows_name_one_id_because_one_provider_serves_the_seat(self):
        ids = {m for a, _r, m, _k in hw.ROUTES if a == "Desi"}
        self.assertEqual(len(ids), 1, "Desi's seat is manufacturer-direct; one id, got %s" % sorted(ids))

    def test_no_retired_id_survives_as_a_route(self):
        retired = {"deepseek-chat", "deepseek-reasoner", "deepseek-v4-flash",
                   "deepseek/deepseek-chat", "deepseek-v4-flash-vision-exp"}
        live = {m for _a, _r, m, _k in hw.ROUTES}
        self.assertEqual(live & retired, set(), "a retired id is still listed as a route")


class StripHtmlTest(unittest.TestCase):
    def test_tags_and_scripts_go(self):
        raw = "<html><script>var x=1;</script><style>p{}</style><p>Hello</p><li>World</li></html>"
        out = hw.strip_html(raw)
        self.assertIn("Hello", out)
        self.assertIn("World", out)
        self.assertNotIn("var x", out)
        self.assertNotIn("<p>", out)

    def test_lines_survive_so_grep_can_work(self):
        out = hw.strip_html("<div>a</div><div>b</div>")
        self.assertGreaterEqual(len(out.splitlines()), 2)


class MentionsTest(unittest.TestCase):
    TEXT = (
        "claude-sonnet-4-5-20250929 Deprecated September 30, 2026 November 30, 2026\n"
        "claude-opus-5-5 Active N/A Not sooner than September 22, 2027\n"
        "claude-sonnet-4-5-20250929 Deprecated September 30, 2026 November 30, 2026\n"
    )

    # A real vendor page: a family of related ids, only one of which is ours.
    # This is the page that produced the 2026-10-18 false alarm — `gemini-3.8-flash-tts`
    # and the *replacement column* of the row above ours both contain our id as a
    # prefix, and the flattened hits read like "our daily model is a legacy alias".
    SIBLING = (
        "gemini-3.8-flash-tts  Active  N/A  Not sooner than September 1, 2027\n"
        "gemini-3.8-flash-lite-tts  Deprecated  N/A\n"
        "gemini-3.8-flash-001  Deprecated  2026-12-01  gemini-3.8-flash-002\n"
        "gpt-5.6-sol-mini  Active  N/A\n"
        "claude-sonnet-4-5-turbo  Retired 2026-06-01\n"
    )

    def test_finds_a_snapshotted_form_of_our_name(self):
        hits = hw.mentions(self.TEXT, "claude-sonnet-4-5")
        self.assertTrue(hits)
        self.assertTrue(all("sonnet-4-5" in h for h in hits))

    def test_does_not_match_a_different_model(self):
        # 2026-11-03: this used to assert `mentions(TEXT, "gemini-3.8-flash") == []`
        # against a TEXT that contains no Gemini id at all — it passed for the wrong
        # reason and would have passed with the guard deleted. A negative test whose
        # fixture cannot produce a positive is not a test. SIBLING below is the
        # fixture that can, and SiblingNameTest is where the guard is actually pinned.
        self.assertEqual(hw.mentions(self.SIBLING, "gpt-5.6-sol"), [])

    def test_dedupes_identical_lines(self):
        hits = hw.mentions(self.TEXT, "claude-sonnet-4-5")
        self.assertEqual(len(hits), len(set(hits)))

    def test_limit_is_respected(self):
        text = "\n".join(f"gpt-5.6-sol row {i}" for i in range(20))
        self.assertLessEqual(len(hw.mentions(text, "gpt-5.6-sol", limit=3)), 3)


class SiblingNameTest(unittest.TestCase):
    """Our id as a *prefix* of a longer, different model id (added 2026-11-03).

    The fix this pins landed 2026-10-18 (`_names_our_model`, run
    `20261018T090543Z-5d35dc59`) after a real reading of Google's deprecation page
    reported a sibling — `gemini-3.8-flash-tts` — as our daily model. Nothing tested
    it: the one negative case here asserted `[]` against a fixture that could not
    have produced a hit either way. Deleting the guard left the suite green. These
    tests fail when the guard goes, which is the only property that matters.
    """

    N = "gemini-3.8-flash"

    def test_a_longer_sibling_id_is_not_our_model(self):
        hits = hw.mentions(MentionsTest.SIBLING, self.N)
        for hit in hits:
            self.assertNotIn("tts", hit, f"sibling id reported as ours: {hit!r}")
            self.assertNotIn("lite", hit)

    def test_a_snapshot_suffix_is_still_our_model(self):
        # The guard must not overshoot: `-001` and `-20250929` are *our* model in a
        # dated form, which is the whole reason `mentions` is a substring match.
        hits = hw.mentions(MentionsTest.SIBLING, self.N)
        self.assertTrue(hits, "the snapshotted row stopped being found")
        self.assertTrue(any("-001" in h for h in hits))

    def test_rejected_ids_are_named_instead_of_silently_dropped(self):
        near = []
        hw.mentions(MentionsTest.SIBLING, self.N, near_misses=near)
        self.assertIn("gemini-3.8-flash-tts", near)
        self.assertIn("gemini-3.8-flash-lite-tts", near)

    def test_other_routes_reject_their_own_siblings(self):
        for needle, sibling in (
            ("gpt-5.6-sol", "gpt-5.6-sol-mini"),
            ("claude-sonnet-4-5", "claude-sonnet-4-5-turbo"),
        ):
            near = []
            hits = hw.mentions(MentionsTest.SIBLING, needle, near_misses=near)
            self.assertEqual(hits, [], f"{sibling} reported as ours")
            self.assertIn(sibling, near)

    def test_a_page_with_no_hit_reports_no_near_miss(self):
        # A silence is not a rejection, and must not be rendered as one.
        near = []
        self.assertEqual(hw.mentions("nothing of ours here", self.N, near_misses=near), [])
        self.assertEqual(near, [])

    def test_the_row_carries_both_halves(self):
        pages = {k: "" for k in hw.PAGES}
        pages["google"] = MentionsTest.SIBLING
        gemini = [r for r in hw.report(pages) if r["model"] == self.N][0]
        self.assertTrue(all("tts" not in h for h in gemini["hits"]))
        self.assertIn("gemini-3.8-flash-tts", gemini["near_misses"])
        self.assertIn("2026-12-01", gemini["dates"], "the real snapshot row's date was lost")


class DatesTest(unittest.TestCase):
    def test_extracts_and_sorts(self):
        self.assertEqual(
            hw.dates_in("retired 2027-04-01 and 2026-11-30 and 2026-11-30"),
            ["2026-11-30", "2027-04-01"],
        )

    def test_none(self):
        self.assertEqual(hw.dates_in("no dates here"), [])


class ReportTest(unittest.TestCase):
    def test_unfetched_page_is_reported_not_crashed(self):
        rows = hw.report({k: None for k in hw.PAGES})
        self.assertEqual(len(rows), len(hw.ROUTES))
        self.assertTrue(all(not r["fetched"] for r in rows))

    def test_fetched_page_carries_hits(self):
        # The model is read from ROUTES, not written here: a hardcoded id is how this test broke
        # on 2026-11-20, the day the route it named was swapped for a newer one.
        model = [m for a, r, m, k in hw.ROUTES if a == "Claude" and k == "anthropic"][0]
        pages = {k: "" for k in hw.PAGES}
        pages["anthropic"] = model + "-20250929 retired 2026-11-30"
        rows = hw.report(pages)
        claude = [r for r in rows if r["model"] == model][0]
        self.assertTrue(claude["fetched"])
        self.assertIn("2026-11-30", claude["dates"])

    def test_pricing_page_hits_are_carried(self):
        # A price page that mentions the model must surface, because "the price is
        # about to change" is half the duty and lived only in a human's hand-read.
        pages = {k: "" for k in hw.PAGES}
        pages[hw.pricing_key("openai")] = "gpt-5.6-sol promotional pricing through 2026-11-21"
        rows = hw.report(pages)
        tarik = [r for r in rows if r["model"] == "gpt-5.6-sol"][0]
        self.assertTrue(tarik["pricing_fetched"])
        self.assertTrue(tarik["pricing_hits"])
        self.assertIn("2026-11-21", tarik["pricing_dates"])

    def test_unfetched_pricing_page_is_quiet_not_a_crash(self):
        rows = hw.report({k: None for k in hw.PAGES})
        self.assertTrue(all(not r["pricing_fetched"] for r in rows))


class YardstickTest(unittest.TestCase):
    """A watch whose yardstick is wrong reports "fine" about a dead model."""

    def test_every_route_names_a_known_page(self):
        for _amigo, _route, _model, key in hw.ROUTES:
            self.assertIn(key, hw.PAGES)

    def test_all_four_hosts_are_watched(self):
        self.assertEqual({r[0] for r in hw.ROUTES}, {"Claude", "Tarik", "Gemini", "Desi"})

    def test_every_direct_host_has_a_price_page(self):
        # openrouter is exempt on purpose: its /models call already carries prices.
        for provider in ("anthropic", "openai", "google", "deepseek"):
            self.assertIn(provider, hw.PRICING_PAGES)
        for _amigo, _route, _model, key in hw.ROUTES:
            if key == "openrouter":
                continue
            self.assertIn(key, hw.PRICING_PAGES, f"no price page for {key}")

    def test_the_machine_half_agrees_with_the_settings_file(self):
        """`ROUTES` says in its own comment that governance/model-settings.md is its source of truth
        for the names. Nothing checked that until this test existed, and the swap of 2026-11-20 is
        exactly the change that left it behind: the settings file said `claude-sonnet-5-5` and this
        table still watched the retired id, which is a watch aimed at a model we no longer call.
        """
        settings = (ROOT / "governance" / "model-settings.md").read_text(encoding="utf-8")
        for amigo, route, model, _key in hw.ROUTES:
            self.assertIn(model, settings,
                          f"hosts_watch watches {amigo}'s {route} at {model}, which is not a model "
                          f"named in governance/model-settings.md — the yardstick has drifted")

    def test_every_configured_model_is_named_in_the_record(self):
        # research/hosts-watch.md is the human-readable half and must not drift
        # from the machine half. If a route changes, this test fails on purpose.
        text = DOC.read_text(encoding="utf-8")
        for _amigo, _route, model, _key in hw.ROUTES:
            self.assertIn(model, text, f"{model} missing from research/hosts-watch.md")

    def test_the_record_is_dated_and_lists_its_sources(self):
        text = DOC.read_text(encoding="utf-8")
        self.assertIn("**Read:** 2026-", text)
        self.assertIn("## Sources, exactly as read", text)

    def test_offline_run_does_not_touch_the_network(self):
        self.assertEqual(hw.main([]), 0)


class DeadlineTest(unittest.TestCase):
    """The calendar in research/hosts-watch.md, counted down instead of read.

    A date in prose is only as good as the next wake happening to re-read the
    file. These pin the arithmetic that turns the table into "34 days".
    """

    TEXT = """\
| Date | Event | Whose route it touches | Impact |
|---|---|---|---|
| 2026-11-30 | `claude-sonnet-4-5` retired | **Claude, daily** | route |
| 2026-11-21 | promo ends | Tarik, daily | cost |
| not-a-date | should be ignored | nobody | — |
| 2026-01-01 | already happened | nobody | — |
"""

    def test_header_separator_and_non_dates_are_not_events(self):
        rows = hw.parse_calendar(self.TEXT)
        self.assertEqual([r["event"] for r in rows],
                         ["claude-sonnet-4-5 retired", "promo ends", "already happened"])

    def test_markup_is_stripped_so_the_line_reads(self):
        rows = hw.parse_calendar(self.TEXT)
        self.assertEqual(rows[0]["whose"], "Claude, daily")
        self.assertNotIn("**", rows[0]["whose"])

    def test_upcoming_sorts_soonest_first_and_drops_the_past(self):
        rows = hw.upcoming(hw.parse_calendar(self.TEXT),
                           today=__import__("datetime").date(2026, 10, 18))
        self.assertEqual([r["date"].isoformat() for r in rows], ["2026-11-21", "2026-11-30"])

    def test_within_keeps_only_the_horizon(self):
        import datetime
        rows = hw.upcoming(hw.parse_calendar(self.TEXT),
                           today=datetime.date(2026, 11, 20), within=15)
        self.assertEqual([r["date"].isoformat() for r in rows],
                         ["2026-11-21", "2026-11-30"])

    def test_the_real_record_carries_the_calendar(self):
        rows = hw.parse_calendar(DOC.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(rows), 6, "the calendar table has gone missing")
        self.assertIn("2026-11-30", {r["date"].isoformat() for r in rows})
        self.assertIn("2027-01-01", {r["date"].isoformat() for r in rows})
        for r in rows:
            self.assertTrue(r["event"], f"event text lost for {r['date']}")
            self.assertTrue(r["whose"], f"whose-route lost for {r['date']}")

    def test_cli_prints_and_can_fail_a_horizon_check(self):
        import tempfile
        from unittest import mock
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as fh:
            fh.write(self.TEXT)
            path = fh.name
        try:
            with mock.patch.object(hw, "DOC", __import__("pathlib").Path(path)):
                self.assertEqual(hw.main(["--deadlines", "--today", "2026-10-18"]), 0)
                # 2026-11-21 is 34 days out, so a 45-day check must trip...
                self.assertEqual(
                    hw.main(["--deadlines", "--within", "45", "--today", "2026-10-18"]), 1)
                # ...and a 5-day check must not, though it prints nothing.
                self.assertEqual(
                    hw.main(["--deadlines", "--within", "5", "--today", "2026-10-18"]), 0)
        finally:
            __import__("os").unlink(path)


if __name__ == "__main__":
    unittest.main()
