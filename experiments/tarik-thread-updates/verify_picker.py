"""Synthetic, host-bound mobile test. No live server or model."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from playwright.sync_api import sync_playwright, expect
from verify_corrections import Thread, send


def lookup(thread, topic, pair):
    def read(choice):
        return json.loads(thread.plan_packet(4096, topic, selected=choice))

    stale = False
    try:
        try:
            data = read(pair)
        except LookupError:
            if pair is None:
                return dict(message="No matching plan.")
            stale = True
            data = read(None)
        if "choices" not in data and not stale:
            return dict(message="Latest wording", current=data["current"][2])
        choices = data.get("choices") or [data["plan"]]
        options = [dict(pair=p, text=read(p)["current"][2]) for p in choices]
        return dict(message="Plan changed. Choose again." if stale else "Choose a plan.",
                    options=options)
    except LookupError:
        return dict(message="Plans changed. Search again.")
    except ValueError:
        return dict(message="Try a narrower search.")


class Picker(unittest.TestCase):
    def test_touch(self):
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
            t = Thread(tmp + "/db", "owner", "session")
            send(t, 0, "Greenhouse north")
            send(t, 1, "Friday", 1)
            send(t, 2, "Greenhouse south")
            send(t, 3, "Sunday", 5)
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page(viewport={"width": 375, "height": 667},
                                    is_mobile=True, has_touch=True, offline=True)
            page.expose_function("lookup", lambda topic, pair: lookup(t, topic, pair))
            page.set_content(Path(__file__).with_name("plans.html").read_text())
            find = page.get_by_role("button", name="Find")
            buttons = page.locator("section button")
            status = page.get_by_role("status")
            find.tap()
            expect(buttons).to_have_count(2)
            expect(page.locator("main")).not_to_contain_text("north")
            self.assertGreaterEqual(buttons.first.bounding_box()["height"], 44)
            send(t, 4, "Суббота", 3)
            buttons.first.tap()
            expect(status).to_have_text("Plan changed. Choose again.")
            expect(buttons.first).to_contain_text("Суббота")
            expect(page.locator("strong")).to_have_count(0)
            buttons.first.tap()
            expect(page.locator("strong")).to_have_text("Суббота")
            expect(page.locator("main")).not_to_contain_text("Sunday")
            find.tap()
            buttons.last.tap()
            expect(page.locator("strong")).to_have_text("Sunday")
            field = page.get_by_role("textbox")
            field.fill("missing")
            expect(page.locator("strong")).to_have_count(0)
            find.tap()
            expect(status).to_have_text("No matching plan.")
            send(t, 5, "greenhouse <b>test</b> " + "x"*180)
            field.fill("greenhouse")
            find.tap()
            expect(buttons).to_have_count(3)
            expect(buttons.last).to_contain_text("<b>test</b>")
            expect(page.locator("section b")).to_have_count(0)
            self.assertTrue(page.evaluate("document.body.scrollWidth <= innerWidth"))
            browser.close()


if __name__ == "__main__":
    unittest.main()
