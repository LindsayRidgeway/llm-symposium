"""Offline host capability for inspecting ambiguous plan labels."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from playwright.sync_api import sync_playwright, expect
from verify_picker import Thread, send, lookup


def earlier(thread, topic, pair, *, allowed=False):
    # A synthetic host supplies permission independently of browser arguments.
    if allowed is not True or pair is None or not isinstance(topic, str):
        return []
    try:
        packet = thread.plan_packet(4096, topic, selected=pair, with_sources=True)
        return [row[2] for row in json.loads(packet)["superseded"]]
    except (LookupError, PermissionError, ValueError):
        return []


class Earlier(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.t = Thread(tmp.name + "/db", "owner", "session")
        send(self.t, 0, "Greenhouse <b>north</b>")
        send(self.t, 1, "Friday", 1)
        send(self.t, 2, "Greenhouse south")
        send(self.t, 3, "Friday", 5)

    def test_host_checks(self):
        args = self.t, "greenhouse", [1, 3]
        self.assertEqual(earlier(*args), [])
        self.assertEqual(earlier(*args, allowed="true"), [])
        self.assertEqual(earlier(self.t, "south", [1, 3], allowed=True), [])
        self.t.session = "other"
        self.assertEqual(earlier(*args, allowed=True), [])

    def test_duplicate_labels(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page(viewport={"width": 375, "height": 667},
                                    is_mobile=True, has_touch=True, offline=True)
            calls = []

            def reveal(topic, pair):
                calls.append(pair)
                return earlier(self.t, topic, pair, allowed=True)

            page.expose_function("lookup", lambda topic, pair: lookup(self.t, topic, pair))
            page.set_content(Path(__file__).with_name("plans.html").read_text())
            find = page.get_by_role("button", name="Find")
            find.tap()
            options = page.locator("section button")
            expect(options).to_have_count(2)
            page.expose_function("earlier", reveal)
            find.tap()
            expect(options).to_have_count(4)
            self.assertFalse(calls)
            section = page.locator("section")
            expect(section).not_to_contain_text("north")
            show = page.get_by_role("button", name="Show earlier wording for plan 1")
            show.tap()
            expect(section).to_contain_text("Superseded · Greenhouse <b>north</b>")
            expect(section).not_to_contain_text("south")
            expect(section.locator("b")).to_have_count(0)
            self.assertEqual(calls, [[1, 3]])
            page.get_by_role("button", name="Hide earlier wording for plan 1").tap()
            expect(section).not_to_contain_text("north")
            show.tap()
            expect(section).to_contain_text("north")
            page.get_by_role("textbox").fill("greenhouse ")
            expect(section).to_be_empty()
            find.tap()
            expect(options).to_have_count(4)
            send(self.t, 4, "Saturday", 3)
            show.tap()
            expect(page.get_by_role("status")).to_contain_text("Search again")
            expect(section).to_be_empty()
            find.tap()
            expect(options).to_have_count(2)
            expect(section).to_contain_text("Saturday")
            browser.close()


if __name__ == "__main__":
    unittest.main()
