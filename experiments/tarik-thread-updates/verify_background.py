"""Synthetic visibility events, no OS snapshot or device claims."""
from pathlib import Path
import shutil
import unittest

from playwright.sync_api import sync_playwright


class Background(unittest.TestCase):
    def test_hidden(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            for name in ("plans", "archive"):
                with self.subTest(view=name):
                    page = browser.new_page(offline=True, viewport={"width": 375, "height": 667})
                    page.set_content(Path(__file__).with_name(name + ".html").read_text())
                    page.evaluate("""() => {
                        window.lookup = async () => ({current:'private result', message:'found'})
                        window.archivePage = async () => [[[1,'Human',null,'private result',0]],null]
                    }""")
                    box = page.locator("input")
                    box.fill("private query")
                    page.locator("form button").click()
                    page.get_by_text("private result", exact=False).last.wait_for(timeout=2000)
                    page.evaluate("""() => {
                        Object.defineProperty(document,'hidden',{value:true})
                        document.dispatchEvent(new Event('visibilitychange'))
                    }""")
                    self.assertEqual(box.input_value(), "")
                    self.assertNotIn("private result", page.locator("body").inner_text())
                    self.assertEqual(page.get_by_role("status").inner_text(), "")
                    page.close()
            browser.close()
