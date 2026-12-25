#!/usr/bin/env python3
"""Kythe v0.0.1 — second half of the 2026-12-25 re-measure: K-11 (repeat end) and K-09/K-10 (tennis).

Run after run.py. Two corrections from that run: the schedule card selector matched nothing, so the
activity records are read out of `kythe_demo` in localStorage instead; and on /#/play/tennis the
first <select> is `#sp-activity` (the activity picker), not a member, so the member selects are
addressed by id (#sp-a, #sp-b).

B: create TWO activities — (1) repeat week with the Repeat-ends Count left at its default 0;
   (2) repeat week with Count 2 — and print each one's schedule record and the card text.
C: /#/play/tennis, members Apollo + FireTongue, Start, wait 15 s: console and >= 400 responses.
"""
import json
import os
import sys
from datetime import datetime, timezone

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "scripts")))
try:
    from web_probe import find_chromium
except Exception:  # noqa: BLE001
    def find_chromium():
        return None

EXE = find_chromium()


def utcnow():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def demo_activities(page):
    return page.evaluate("""() => {
        try {
            const d = JSON.parse(localStorage.getItem('kythe_demo') || 'null') || {};
            const out = [];
            for (const k of Object.keys(d)) {
                const v = d[k];
                if (Array.isArray(v) && v.length && typeof v[0] === 'object' && v[0] &&
                    ('schedule' in v[0] || 'kind' in v[0] || 'task' in v[0])) {
                    out.push({key: k, items: v.map(x => ({kind: x.kind, who: x.who, style: x.style,
                        schedule: x.schedule || null, status: x.status || null}))});
                }
            }
            return {keys: Object.keys(d), activity_lists: out};
        } catch (e) { return {error: String(e)}; }
    }""")


def main():
    report = {"started_utc": utcnow(), "console": [], "bad_responses": [], "steps": []}
    with sync_playwright() as p:
        launch = {"headless": True}
        if EXE:
            launch["executable_path"] = EXE
        browser = p.chromium.launch(**launch)
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        page.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text[:400], "url": page.url})
                if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: report["console"].append({"type": "pageerror", "text": str(e)[:400], "url": page.url}))
        page.on("response", lambda r: report["bad_responses"].append({"status": r.status, "url": r.url[:300]})
                if r.status >= 400 else None)

        def click_text(text, wait=2000):
            page.get_by_text(text, exact=False).first.click(timeout=10000)
            page.wait_for_timeout(wait)

        page.goto("https://kythe.app/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2500)
        try:
            click_text("Meet a Living Circle", 3500)
            click_text("Offline Activities", 1500)
            click_text("Turn offline activities on", 1500)
            # activity 1: week, Count left at 0
            click_text("Select an activity", 1200)
            click_text("Write a poem", 1200)
            page.select_option("#wake-who", label="Apollo", timeout=8000)
            page.select_option("#wake-every", value="week", timeout=8000)
            page.fill("textarea", "A short poem about a river at dawn.", timeout=8000)
            page.wait_for_timeout(400)
            click_text("Add activity", 2000)
            first = {"body": page.inner_text("body"), "activities": demo_activities(page)}
            # activity 2: week, Count 2
            click_text("Select an activity", 1200)
            click_text("Write a poem", 1200)
            page.select_option("#wake-who", label="FireTongue", timeout=8000)
            page.select_option("#wake-every", value="week", timeout=8000)
            page.fill("#wake-count", "2", timeout=8000)
            page.fill("textarea", "A second poem about a stone wall.", timeout=8000)
            page.wait_for_timeout(400)
            click_text("Add activity", 2000)
            second = {"body": page.inner_text("body"), "activities": demo_activities(page)}
            page.screenshot(path=os.path.join(HERE, "b-two-activities.png"))
            report["steps"].append({"name": "B-two-activities", "after_first": first, "after_second": second,
                                    "screenshot": os.path.join(HERE, "b-two-activities.png")})
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "B-FAILED", "error": str(exc)[:600]})

        try:
            page.goto("https://kythe.app/#/play/tennis", wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(3500)
            selects = page.evaluate("""() => Array.from(document.querySelectorAll('select')).map(s => ({
                id: s.id, value: s.value, n: s.options.length}))""")
            page.select_option("#sp-a", label="Apollo", timeout=8000)
            page.wait_for_timeout(500)
            page.select_option("#sp-b", label="FireTongue", timeout=8000)
            page.wait_for_timeout(1000)
            start = page.evaluate("""() => {
                const b = Array.from(document.querySelectorAll('button')).find(x => (x.innerText||'').trim() === 'Start');
                return b ? {disabled: b.disabled} : null; }""")
            page.get_by_role("button", name="Start", exact=True).first.click(timeout=8000)
            page.wait_for_timeout(15000)
            page.screenshot(path=os.path.join(HERE, "c-tennis.png"))
            report["steps"].append({"name": "C-tennis", "selects": selects, "start_button": start,
                                    "body": page.inner_text("body")[:2000],
                                    "console": list(report["console"]),
                                    "bad_responses": list(report["bad_responses"]),
                                    "screenshot": os.path.join(HERE, "c-tennis.png")})
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "C-FAILED", "error": str(exc)[:600]})

        report["finished_utc"] = utcnow()
        browser.close()

    with open(os.path.join(HERE, "report2.json"), "w") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    print("wrote report2.json")
    for s in report["steps"]:
        if s["name"] == "B-two-activities":
            for k in ("after_first", "after_second"):
                for lst in s[k]["activities"].get("activity_lists", []):
                    print(k, lst["key"], json.dumps(lst["items"], ensure_ascii=False)[:800])
        elif s["name"] == "C-tennis":
            print("C selects:", s["selects"], "start:", s["start_button"])
            print("C bad:", s["bad_responses"])
            print("C console:", json.dumps(s["console"], ensure_ascii=False)[:800])
            print("C body head:", s["body"][:500].replace("\n", " | "))
        else:
            print(s)


if __name__ == "__main__":
    main()
