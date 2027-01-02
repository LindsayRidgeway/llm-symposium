"""Trusted offline synthetic host only. Never attach a private database."""
from archive_access import SearchAccess
import shutil
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright, expect
from verify_corrections import Thread, send


class Archive(unittest.TestCase):
    def test_retired_view(self):
        with tempfile.TemporaryDirectory() as tmp:
            thread = Thread(tmp + "/db", "owner", "session")
            send(thread, 0, "first")
            access = SearchAccess(thread)
            old = access.grant()
            for q, b in [("", None), ("  ", None), ("a"*201, None),
                         ([], None), ("first", True), ("first", -1)]:
                self.assertIsNone(old(q, b))
            original = thread.search_page

            def interrupt(*args, **kwargs):
                rows = original(*args, **kwargs)
                access.revoke()
                access.grant()
                return rows

            thread.search_page = interrupt
            self.assertIsNone(old("first", None))
            thread.search_page = original
            fresh = access.grant()
            self.assertIsNone(old("first", None))
            self.assertTrue(fresh("first", None)[0])
            other = Thread(tmp + "/other", "other", "session")
            send(other, 0, "first elsewhere")
            thread.path, thread.owner = other.path, other.owner
            self.assertIsNone(fresh("first", None))

    def test_mobile(self):
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
            thread = Thread(tmp + "/db", "owner", "session")
            for i in range(7):
                send(thread, i, f"Москва {i} <img> " + "x"*100)
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page(viewport={"width": 375, "height": 667},
                                    is_mobile=True, has_touch=True, offline=True)
            page.set_default_timeout(3000)
            access = SearchAccess(thread)
            page.expose_function("archivePage", access.grant())
            page.set_content(Path(__file__).with_name("archive.html").read_text(encoding="utf-8"))
            box = page.get_by_role("searchbox")
            search = page.get_by_text("Search", exact=True)
            older = page.locator("#older")
            items = page.locator("li")
            box.fill("МОСКВА")
            search.tap()
            expect(items).to_have_count(4)
            expect(page.locator("img")).to_have_count(0)
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            send(thread, 7, "Москва newly arrived")
            send(thread, 8, "Changed destination", 1)
            send(thread, 9, "Another destination", 17)
            older.tap()
            expect(items).to_have_count(7)
            expect(items.last).to_contain_text("Superseded by #17", timeout=1200)
            expect(items.first).not_to_contain_text("Superseded")
            expect(page.locator("ol")).not_to_contain_text("destination")
            expect(older).to_be_hidden()
            self.assertEqual([s.split()[0] for s in items.locator("small").all_text_contents()],
                             ["#13", "#11", "#9", "#7", "#5", "#3", "#1"])
            search.tap()
            expect(items.first).to_contain_text("newly arrived")
            page.evaluate("() => { window.savedPage = window.archivePage; window.archivePage = () => new Promise(r => window.finish = r) }")
            older.tap()
            box.fill("elsewhere")
            page.evaluate("finish([[[1,'Human',null,'old',0]], null])")
            expect(items).to_have_count(0)
            search.tap()
            page.evaluate("window.dispatchEvent(new Event('archive-revoked')); finish([[[1,'Human',null,'late',0]],null])")
            expect(items).to_have_count(0)
            expect(older).to_be_hidden()
            expect(box).to_have_value("")
            box.fill("pending")
            search.tap()
            page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide')); finish([[[1,'Human',null,'late',0]],null])")
            expect(box).to_have_value("")
            expect(items).to_have_count(0)
            page.evaluate("() => { window.archivePage = window.savedPage }")
            box.fill("Москва")
            search.tap()
            expect(items).to_have_count(4)
            page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide', {persisted:true}))")
            expect(box).to_have_value("")
            expect(items).to_have_count(0)
            expect(older).to_be_hidden()
            box.fill("Москва")
            access.revoke()
            search.tap()
            expect(page.get_by_role("status")).to_contain_text("Archive unavailable")
            expect(items).to_have_count(0)
            expect(box).to_have_value("")
            browser.close()


if __name__ == "__main__":
    unittest.main()
