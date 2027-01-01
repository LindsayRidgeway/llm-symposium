"""Offline regression checks. The optional --browser check uses Playwright."""
import sys
import tempfile
from pathlib import Path

from demo import STEPS, Store


def check(path):
    db = Store(path)
    assert not db.command("A", "read", 0)
    db.command("A", "start", 0)
    db.tick(3)
    assert db.command("A", "read", 3) == [("active", 1, STEPS[0])]
    db = Store(path)
    db.command("A", "start", 6)
    db.tick(9)
    db.tick(9)
    assert db.command("A", "read", 9) == [
        ("active", n, step) for n, step in enumerate(STEPS[:3], 1)]
    assert not db.command("B", "read", 9)
    db.command("B", "start", 9)
    db.command("B", "cancel", 10)
    db.command("A", "revoke", 10)
    db = Store(path)
    for room, status, count in [("A", "revoke", 3), ("B", "cancel", 0)]:
        db.command(room, "start", 12)
        db.tick(99)
        rows = db.command(room, "read", 99)
        assert rows[0][0] == status and sum(bool(r[1]) for r in rows) == count
    # No browser at all during catch-up, including a retry after completion.
    late = Store(path.with_name("late.db"))
    late.command("A", "start", 0)
    for clock in (300, 301):
        late.tick(clock)
        assert late.command("A", "read", clock) == [
            ("done", n, step) for n, step in enumerate(STEPS, 1)]
    print("PASS restart, replay, routing, revoke, cancel")


def browser_check(path):
    import shutil
    import socket
    import subprocess
    import time
    from playwright.sync_api import sync_playwright, expect

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    def launch():
        proc = subprocess.Popen([sys.executable, str(Path(__file__).with_name("demo.py")),
                                 str(path), "--port", str(port)])
        for _ in range(100):
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=.1):
                    return proc
            except OSError:
                time.sleep(.05)
        proc.terminate()
        proc.wait()
        raise RuntimeError("demo did not start")

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        ctx = browser.new_context(viewport={"width": 375, "height": 740})
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(
            f"http://127.0.0.1:{port}/") else r.abort())
        proc = launch()
        try:
            a, b = ctx.new_page(), ctx.new_page()
            for page, room in [(a, "A"), (b, "B")]:
                page.goto(f"http://127.0.0.1:{port}/#{room}")
                expect(page.get_by_role("status")).to_have_text("idle")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            a.get_by_text("Allow", exact=True).click()
            expect(a.locator("li")).to_have_text(list(STEPS[:1]), timeout=7000)
            proc.terminate()
            proc.wait()
            expect(a.get_by_role("status")).to_contain_text("Offline")
            ctx.set_offline(True)
            proc = launch()
            # The second event must commit while neither tab can fetch it.
            deadline = time.monotonic() + 7
            store = Store(path)
            while len(store.command("A", "read", 0)) < 2:
                if time.monotonic() > deadline:
                    raise AssertionError("no independent offline progress")
                time.sleep(.1)
            assert a.locator("li").count() == 1
            query = a.get_by_role("searchbox")
            query.fill("  DRAFT ")
            expect(a.locator("#matches")).to_have_text("0 of 1 updates match")
            expect(a.locator("li:visible")).to_have_count(0)
            expect(b.get_by_role("searchbox")).to_have_value("")
            ctx.set_offline(False)
            expect(a.locator("li")).to_have_text(list(STEPS[:2]))
            expect(a.locator("li")).to_have_text(list(STEPS[:3]), timeout=12000)
            expect(a.locator("li:visible")).to_have_text(["Draft ready"])
            expect(a.locator("li:visible")).to_have_attribute("value", "2")
            expect(a.locator("#matches")).to_have_text("1 of 3 updates match")
            query.fill("[.*")
            expect(a.locator("li:visible")).to_have_count(0)
            query.fill("")
            expect(a.locator("li:visible")).to_have_text(list(STEPS[:3]))
            a.get_by_text("Revoke").click()
            expect(a.get_by_role("status")).to_have_text("revoke")
            b.get_by_text("Allow", exact=True).click()
            b.get_by_text("Cancel").click()
            expect(b.get_by_role("status")).to_have_text("cancel")
            time.sleep(3.6)
            a.reload()
            b.reload()
            expect(a.get_by_role("status")).to_have_text("revoke")
            expect(a.locator("li")).to_have_text(list(STEPS[:3]))
            expect(b.get_by_role("status")).to_have_text("cancel")
            expect(b.locator("li")).to_have_count(0)
            print("PASS 375px tabs: first update, server restart, two more, no fourth or cross-post")
        finally:
            proc.terminate()
            proc.wait()
            browser.close()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without -O")
    with tempfile.TemporaryDirectory() as d:
        check(Path(d) / "store.db")
        if "--browser" in sys.argv:
            browser_check(Path(d) / "browser.db")
