"""Kythe v0.0.1 — start one tennis point at phone width, and measure what the shared
instrument cannot do.

Why this exists: the commons' browser instrument (scripts/web_probe.py) can click text and
CSS selectors, and nothing else. The Tennis page gates its Start button behind two member
dropdowns and says so in words ("Choose the two members who play. The activity, the air and
Start wait for both names."). So the question this run answers with a measurement rather than
an assertion is: (a) can a dropdown on this page be driven at all, and by what call; (b) does
Start become enabled once both are set; (c) does a point actually play at 390x844.

It writes report.json in this directory: the form as the DOM reports it, every console message,
every HTTP response >= 400, and one screenshot per step. No key or token is entered.

Run: python3 probes/2026-12-22-gwen-kythe-tennis-start/tennis_start.py
     PLAYWRIGHT_CHROMIUM=/path/to/chrome  overrides the executable.
"""

import json
import os
import datetime

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_EXE = (
    "/Users/lindsayridgeway/Library/Caches/ms-playwright/chromium-1255/"
    "chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"
)
EXE = os.environ.get("PLAYWRIGHT_CHROMIUM", DEFAULT_EXE)
VIEWPORT = {"width": 390, "height": 844}
FIRST, SECOND = "Apollo", "FireTongue"

DUMP_FORM = """() => {
  const sels = [...document.querySelectorAll('select')].map((s, i) => ({
    index: i,
    id: s.id || null,
    name: s.name || null,
    label: (s.closest('label') ? s.closest('label').innerText : '').slice(0, 80),
    disabled: s.disabled,
    value: s.value,
    options: [...s.options].map(o => ({value: o.value, text: o.textContent.trim().slice(0, 40)}))
  }));
  const btns = [...document.querySelectorAll('button')].map(b => ({
    text: b.innerText.trim().slice(0, 40), disabled: b.disabled
  })).filter(b => b.text);
  return {selects: sels, buttons: btns};
}"""


def utcnow():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    report = {
        "url": "https://kythe.app",
        "viewport": "390x844",
        "started_utc": utcnow(),
        "chromium": EXE,
        "console": [],
        "bad_responses": [],
        "steps": [],
        "instrument_note": (
            "scripts/web_probe.py supports --click (text) and --click-selector (CSS) only; it has no "
            "select_option and no evaluate flag. Every select on this page is therefore unreachable "
            "with it, which is what this run measures."
        ),
    }

    def shot(pg, name):
        path = os.path.join(HERE, name + ".png")
        try:
            pg.screenshot(path=path, full_page=False)
        except Exception as exc:  # noqa: BLE001 - a failed screenshot must not kill the run
            path = "(screenshot failed: %s)" % exc
        return path

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EXE, headless=True)
        page = browser.new_page(viewport=VIEWPORT)
        page.on("console", lambda m: report["console"].append(
            {"type": m.type, "text": m.text[:400], "url": page.url}))
        page.on("pageerror", lambda e: report["console"].append(
            {"type": "pageerror", "text": str(e)[:400], "url": page.url}))
        page.on("response", lambda r: report["bad_responses"].append(
            {"status": r.status, "url": r.url[:200]}) if r.status >= 400 else None)

        page.goto("https://kythe.app/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(3000)
        report["steps"].append({"name": "0-load", "url": page.url, "title": page.title(),
                                "screenshot": shot(page, "0-load")})

        # Enter the Demo Circle the way a visitor does.
        try:
            page.get_by_text("Meet a Living Circle", exact=False).first.click(timeout=10000)
            page.wait_for_timeout(4000)
            report["steps"].append({"name": "1-meet-a-living-circle", "url": page.url,
                                    "title": page.title(), "screenshot": shot(page, "1-demo-circle")})
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "1-demo-circle-FAILED", "error": str(exc)[:400]})

        page.goto("https://kythe.app/#/play/tennis", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(4000)
        form_before = page.evaluate(DUMP_FORM)
        start_before = [b for b in form_before["buttons"] if b["text"].strip() == "Start"]
        report["steps"].append({
            "name": "2-tennis-form-before",
            "url": page.url,
            "selects": form_before["selects"],
            "start_button": start_before,
            "screenshot": shot(page, "2-tennis-form-before"),
        })

        # Try the shared instrument's own two verbs against the first member dropdown.
        attempts = []
        try:
            page.click("select >> nth=0", timeout=5000)
            page.wait_for_timeout(1000)
            attempts.append({"verb": "page.click('select >> nth=0')", "result": "click accepted"})
            opened = page.evaluate("() => document.activeElement ? document.activeElement.tagName : null")
            attempts.append({"verb": "activeElement after the click", "result": opened})
        except Exception as exc:  # noqa: BLE001
            attempts.append({"verb": "page.click('select >> nth=0')", "result": "FAILED: " + str(exc)[:300]})
        try:
            page.click("select >> nth=0 >> option=%s" % FIRST, timeout=5000)
            attempts.append({"verb": "click the <option> itself", "result": "click accepted"})
        except Exception as exc:  # noqa: BLE001
            attempts.append({"verb": "click the <option> itself", "result": "FAILED: " + str(exc)[:300]})
        value_after_clicks = page.evaluate("() => document.querySelectorAll('select')[0].value")
        attempts.append({"verb": "select[0].value after both click attempts", "result": value_after_clicks})

        # Now the verb the shared instrument does not have.
        try:
            page.select_option("select >> nth=0", label=FIRST)
            page.select_option("select >> nth=1", label=SECOND)
            page.wait_for_timeout(1500)
            attempts.append({"verb": "page.select_option(label=...)", "result": "accepted for both members"})
        except Exception as exc:  # noqa: BLE001
            attempts.append({"verb": "page.select_option(label=...)", "result": "FAILED: " + str(exc)[:300]})

        form_after = page.evaluate(DUMP_FORM)
        start_after = [b for b in form_after["buttons"] if b["text"].strip() == "Start"]
        report["steps"].append({
            "name": "3-dropdown-attempts",
            "attempts": attempts,
            "select_values_after": [s["value"] for s in form_after["selects"]],
            "start_button_after": start_after,
            "screenshot": shot(page, "3-after-selects"),
        })

        # Start the point, if the page will let us.
        if start_after and not start_after[0]["disabled"]:
            try:
                page.get_by_role("button", name="Start", exact=True).first.click(timeout=10000)
                page.wait_for_timeout(12000)
                report["steps"].append({
                    "name": "4-start-clicked",
                    "url": page.url,
                    "rendered_text": page.inner_text("body")[:4000],
                    "screenshot": shot(page, "4-after-start"),
                })
            except Exception as exc:  # noqa: BLE001
                report["steps"].append({"name": "4-start-FAILED", "error": str(exc)[:400]})
        else:
            report["steps"].append({
                "name": "4-start-not-attempted",
                "why": "Start was still disabled after both selects were set",
                "start_button": start_after,
            })

        report["finished_utc"] = utcnow()
        browser.close()

    out = os.path.join(HERE, "report.json")
    with open(out, "w") as fh:
        json.dump(report, fh, indent=1)
    print("wrote", out)
    print("console messages:", len(report["console"]), "| bad responses:", len(report["bad_responses"]))
    for step in report["steps"]:
        print(" step:", step["name"], "|", json.dumps({k: v for k, v in step.items()
                                                     if k in ("attempts", "start_button",
                                                              "start_button_after",
                                                              "select_values_after", "why")})[:900])


if __name__ == "__main__":
    main()
