"""Offline permission changes during SQLite reads and browser delivery."""
import shutil
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from unittest.mock import patch

from playwright.sync_api import sync_playwright, expect

from archive_access import ArchiveAccess
from verify_picker import Thread, lookup, send


class Access(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.t = Thread(tmp.name + "/db", "owner", "session")
        for i, gate in enumerate(("north", "south")):
            send(self.t, 2*i, "Greenhouse " + gate)
            send(self.t, 2*i+1, "Friday", 4*i+1)
        self.host = ArchiveAccess(self.t)

    def test_scope(self):
        read = self.host.read
        self.assertEqual(read("greenhouse", [1, 3]), [])
        self.host.grant(1, 3)
        self.assertEqual(read("greenhouse", [1, 3]), ["Greenhouse north"])
        for pair in ([5, 7], [True, 3], None):
            self.assertEqual(read("greenhouse", pair), [])
        self.assertEqual(read("south", [1, 3]), [])
        send(self.t, 4, "Saturday", 3)
        self.assertEqual(read("greenhouse", [1, 3]), [])
        self.assertEqual(read("greenhouse", [1, 9]), [])

    def test_regrant_during_read(self):
        ready, release = Event(), Event()
        original = self.t.plan_packet

        def paused(*args, **kwargs):
            result = original(*args, **kwargs)
            ready.set()
            self.assertTrue(release.wait(5))
            return result

        self.host.grant(1, 3)
        with patch.object(self.t, "plan_packet", paused), ThreadPoolExecutor(1) as pool:
            future = pool.submit(self.host.read, "greenhouse", [1, 3])
            try:
                self.assertTrue(ready.wait(5))
                self.host.revoke()
                self.host.grant(1, 3)
            finally:
                release.set()
            self.assertEqual(future.result(), [])
        self.assertEqual(self.host.read("greenhouse", [1, 3]), ["Greenhouse north"])

    def test_delayed_display(self):
        self.host.grant(1, 3)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page(viewport={"width": 375, "height": 667},
                                    is_mobile=True, has_touch=True, offline=True)
            page.expose_function("lookup", lambda topic, pair: lookup(self.t, topic, pair))
            page.expose_function("hostRead", self.host.read)
            page.set_content(Path(__file__).with_name("plans.html").read_text())
            page.evaluate("""() => {
              window.earlier = async (...args) => {
                const rows = await hostRead(...args)
                return new Promise(resolve => {window.deliver = () => resolve(rows)})
              }
            }""")
            find = page.get_by_role("button", name="Find")
            show = page.get_by_role("button", name="Show earlier wording for plan 1")
            section = page.locator("section")
            find.tap()
            show.tap()
            page.wait_for_function("typeof window.deliver === 'function'")
            self.host.revoke()
            page.evaluate("""() => {
              window.oldPanel = document.querySelector('section div')
              dispatchEvent(new Event('archive-revoked'))
              window.deliver()
              window.earlier = window.hostRead
            }""")
            expect(section).to_be_empty()
            self.assertEqual(page.evaluate("window.oldPanel.textContent"), "")
            expect(page.get_by_role("textbox")).to_have_value("")
            page.get_by_role("textbox").fill("greenhouse")
            find.tap()
            show.tap()
            expect(page.get_by_role("status")).to_contain_text("unavailable")
            self.host.grant(1, 3)
            find.tap()
            show.tap()
            expect(section).to_contain_text("Greenhouse north")
            page.evaluate("dispatchEvent(new Event('pagehide'))")
            expect(section).to_be_empty()
            browser.close()


if __name__ == "__main__":
    unittest.main()
