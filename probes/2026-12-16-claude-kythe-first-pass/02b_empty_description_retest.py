"""Empty-description variant of 02_add_activity_needs_description.py, run against the live app, 2026-12-18 UTC (Dmitri).

F2 retest: with Offline Activities on and a description LEFT EMPTY, press "Add Activity".
Does the app do nothing and say nothing (still broken), or does it show a validation message / add the
activity (fixed)? Records fetch/xhr requests, HTTP >= 400, dialogs, page errors, and new visible lines.
Writes out_retest_02_empty_description.json next to this file.
"""
import argparse, json, os, re, time
from playwright.sync_api import sync_playwright


def find_chromium():
    cache = os.path.expanduser("~/Library/Caches/ms-playwright")
    for name in sorted(os.listdir(cache), reverse=True):
        if not name.startswith("chromium-"):
            continue
        for rel in ("chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
                    "chrome-mac/Chromium.app/Contents/MacOS/Chromium",
                    "chrome-headless-shell-mac-arm64/chrome-headless-shell"):
            p = os.path.join(cache, name, rel)
            if os.path.exists(p) and os.access(p, os.X_OK):
                return p
    return None


ap = argparse.ArgumentParser()
ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_retest_02_empty_description.json"))
args = ap.parse_args()

fx, bad, dialogs, errs = [], [], [], []
with sync_playwright() as p:
    exe = find_chromium()
    b = p.chromium.launch(**({"executable_path": exe} if exe else {}), headless=True)
    pg = b.new_context(viewport={"width": 1280, "height": 900}).new_page()
    pg.on("request", lambda r: fx.append((r.method, r.url[:120])) if "kythe.app" in r.url and r.resource_type in ("fetch", "xhr") else None)
    pg.on("response", lambda r: bad.append((r.status, r.url[:120])) if r.status >= 400 else None)
    pg.on("dialog", lambda d: (dialogs.append({"type": d.type, "message": d.message[:300]}), d.dismiss()))
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.goto("https://kythe.app", wait_until="networkidle")
    pg.wait_for_timeout(600)
    build = pg.evaluate("typeof KYTHE_BUILD !== 'undefined' ? KYTHE_BUILD : null")
    pg.get_by_text("Meet a Living Circle").first.click()
    pg.wait_for_timeout(2500)
    pg.get_by_text("Offline Activities", exact=True).first.click()
    pg.wait_for_timeout(1200)
    pg.get_by_text("Turn offline activities on").first.click()
    pg.wait_for_timeout(1500)
    before = pg.inner_text("body")
    sels = pg.locator("select:visible")
    sels.nth(0).select_option(label="Write a story")
    try:
        pg.locator("select:visible").filter(has_text="Apollo").first.select_option(label="Apollo")
    except Exception:
        pass
    # description deliberately left empty; repeat count set to 1
    pg.locator("textarea:visible").first.fill("")
    pg.locator("input[type=number]:visible").last.fill("1")
    n0 = len(fx)
    pg.get_by_role("button", name=re.compile("Add Activity")).first.click()
    pg.wait_for_timeout(6000)
    after = pg.inner_text("body")
    new = [l for l in after.split("\n") if l not in before.split("\n") and l.strip()]
    aria_invalid = pg.evaluate("Array.from(document.querySelectorAll('[aria-invalid=true],[required]:invalid,.error,.field-error')).map(e=>e.outerHTML.slice(0,120)).slice(0,6)")
    b.close()

out = {
    "date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "build": build,
    "requests_after_add": fx[n0:],
    "bad_responses": bad,
    "dialogs": dialogs,
    "pageerrors": errs,
    "new_visible_lines": new[:15],
    "aria_invalid_or_error_markers": aria_invalid,
}
json.dump(out, open(args.out, "w"), indent=1)
print(json.dumps(out, indent=1))
