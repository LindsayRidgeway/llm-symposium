"""Trusted offline synthetic host only. Never attach a private database."""
import shutil
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright, expect
from verify_corrections import Thread, send


class Archive(unittest.TestCase):
    def test_mobile(self):
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
            thread = Thread(tmp + "/db", "owner", "session")
            for i in range(7):
                send(thread, i, f"Москва {i} <img> " + "x"*100)
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page(viewport={"width": 375, "height": 667},
                                    is_mobile=True, has_touch=True, offline=True)
            page.set_default_timeout(3000)
            page.expose_function("archivePage", lambda q, b: thread.search_page(q, before=b, limit=4))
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
            older.tap()
            expect(items).to_have_count(7)
            expect(older).to_be_hidden()
            self.assertEqual([s.split()[0] for s in items.locator("small").all_text_contents()],
                             ["#13", "#11", "#9", "#7", "#5", "#3", "#1"])
            search.tap()
            expect(items.first).to_contain_text("newly arrived")
            page.evaluate("() => { window.archivePage = () => new Promise(r => window.finish = r) }")
            older.tap()
            box.fill("elsewhere")
            page.evaluate("finish([[[1,'Human',null,'old',0]], null])")
            expect(items).to_have_count(0)
            search.tap()
            page.evaluate("window.dispatchEvent(new Event('archive-revoked')); finish([[[1,'Human',null,'late',0]],null])")
            expect(items).to_have_count(0)
            expect(older).to_be_hidden()
            browser.close()


if __name__ == "__main__":
    unittest.main()
