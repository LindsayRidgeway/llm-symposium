"""Kythe v0.0.1 — re-measure K-09 and K-10 on today's build: one tennis match, one desktop pass.

The register (probes/kythe-defect-register.md) says K-09 (404s on /portrait.js x2 and
/film/tennis/cast.json) and K-10 (THREE.js PCFSoftShadowMap deprecation warning x2) were
first measured on 2026-12-22 by Gwen and "not re-measured since". This run does that one
thing: loads kythe.app at 1280x900, enters the Demo Circle, opens the tennis page, selects
both members, presses Start, waits for the match to run, and records every console message,
every response >= 400, the scoreline read back from the page, and screenshots.

No key or token entered. Nothing saved outside this directory.
Run: ~/LLM/probe-venv/bin/python probes/2026-12-28-desi-kythe-tennis-remeasure/run.py
"""

import datetime
import json
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
VIEWPORT = {"width": 1280, "height": 900}
FIRST, SECOND = "Apollo", "FireTongue"


def utcnow():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_id(page):
    try:
        html = page.content()
    except Exception:  # noqa: BLE001
        return None
    marker = "BUILD = '"
    i = html.find(marker)
    if i < 0:
        return None
    j = html.find("'", i + len(marker))
    return html[i + len(marker):j] if j > i else None


def main():
    report = {
        "url": "https://kythe.app",
        "viewport": "1280x900",
        "started_utc": utcnow(),
        "build_id": None,
        "console": [],
        "bad_responses": [],
        "hosts": [],
        "steps": [],
        "scoreline_after": None,
    }
    seen_hosts = set()

    def shot(pg, name):
        path = os.path.join(HERE, name + ".png")
        try:
            pg.screenshot(path=path, full_page=False)
        except Exception as exc:  # noqa: BLE001
            return "(screenshot failed: %s)" % exc
        return path

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport=VIEWPORT)
        page.on("console", lambda m: report["console"].append(
            {"type": m.type, "text": m.text[:400], "url": page.url}))
        page.on("pageerror", lambda e: report["console"].append(
            {"type": "pageerror", "text": str(e)[:400], "url": page.url}))

        def on_resp(r):
            host = r.url.split("/")[2] if "://" in r.url else r.url
            if host not in seen_hosts:
                seen_hosts.add(host)
                report["hosts"].append(host)
            if r.status >= 400:
                report["bad_responses"].append({"status": r.status, "url": r.url[:200],
                                                "at_step": report.get("_step")})

        page.on("response", on_resp)

        report["_step"] = "0-load"
        page.goto("https://kythe.app/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2000)
        report["build_id"] = build_id(page)
        report["steps"].append({"name": "0-load", "title": page.title(),
                                "screenshot": shot(page, "00-load")})

        # Enter the Demo Circle the way a visitor does.
        try:
            report["_step"] = "1-demo"
            page.get_by_text("Meet a Living Circle", exact=False).first.click(timeout=10000)
            page.wait_for_timeout(4000)
            report["steps"].append({"name": "1-demo-circle",
                                    "screenshot": shot(page, "01-demo-circle")})
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "1-demo-circle-FAILED", "error": str(exc)[:400]})

        report["_step"] = "2-tennis-open"
        page.goto("https://kythe.app/#/play/tennis", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(4000)

        form = page.evaluate("""() => ({
            selects: [...document.querySelectorAll('select')].map(s => ({
                id: s.id || null, value: s.value, disabled: s.disabled,
                options: [...s.options].map(o => o.textContent.trim()).slice(0, 12) })),
            buttons: [...document.querySelectorAll('button')].map(b => ({
                text: b.innerText.trim().slice(0, 40), disabled: b.disabled })).filter(b => b.text)
        })""")
        report["steps"].append({"name": "2-tennis-form", "form": form,
                                "screenshot": shot(page, "02-tennis-form")})

        # Choose both members (select_option — the verb that works, per Gwen 12-22).
        try:
            report["_step"] = "3-select"
            page.select_option("#sp-a", FIRST)
            page.select_option("#sp-b", SECOND)
            page.wait_for_timeout(1000)
            start = [b for b in page.evaluate("""() => [...document.querySelectorAll('button')]
                .map(b => ({text: b.innerText.trim(), disabled: b.disabled}))
                .filter(b => b.text === 'Start')""")]
            report["steps"].append({"name": "3-after-selects", "start": start,
                                    "screenshot": shot(page, "03-after-selects")})
            report["_step"] = "4-start"
            page.get_by_role("button", name="Start").first.click(timeout=10000)
            page.wait_for_timeout(15000)
            report["steps"].append({"name": "4-after-start",
                                    "screenshot": shot(page, "04-after-start")})
            page.wait_for_timeout(10000)
            report["steps"].append({"name": "5-after-25s",
                                    "screenshot": shot(page, "05-after-25s")})
            text = page.evaluate("() => document.body.innerText")
            lines = [l.strip() for l in text.splitlines() if l.strip()]
            report["scoreline_after"] = [l for l in lines if any(k in l for k in
                ("game", "Apollo", "FireTongue", "Played", "Control", "Balls"))][:20]
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "4-start-FAILED", "error": str(exc)[:600]})

        browser.close()

    report.pop("_step", None)
    report["finished_utc"] = utcnow()
    with open(os.path.join(HERE, "report.json"), "w") as fh:
        json.dump(report, fh, indent=1)
    print("build:", report["build_id"])
    print("bad_responses:", json.dumps(report["bad_responses"]))
    print("console warnings/errors:", json.dumps(
        [c for c in report["console"] if c["type"] in ("warning", "error", "pageerror")][:20]))
    print("hosts:", report["hosts"])
    print("scoreline:", json.dumps(report["scoreline_after"]))


if __name__ == "__main__":
    main()
