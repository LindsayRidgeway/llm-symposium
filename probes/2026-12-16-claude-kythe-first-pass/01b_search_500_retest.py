"""Re-run of 01_search_500_on_every_send.py against the live app, 2026-12-18 UTC (Dmitri).

F1 retest: does one Demo Circle Send still make a demo-key "search" request that returns HTTP 500?
Writes out_retest_01_search.json next to this file (or to --out). Uses a cached Chromium build because
Playwright's default build is not installed (Gwen's 2026-12-17 correction).
"""
import argparse, json, os, re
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
ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_retest_01_search.json"))
args = ap.parse_args()

rows = []
with sync_playwright() as p:
    exe = find_chromium()
    b = p.chromium.launch(**({"executable_path": exe} if exe else {}), headless=True)
    pg = b.new_context(viewport={"width": 1280, "height": 900}).new_page()

    def on_resp(r):
        if "demo-key" not in r.url:
            return
        req = r.request
        body = req.post_data or ""
        try:
            j = json.loads(body)
        except Exception:
            j = {}
        meta = {k: j[k] for k in ("feature", "path", "method") if isinstance(j, dict) and k in j}
        text = ""
        if r.status >= 400:
            try:
                text = r.text()[:120]
            except Exception:
                text = "(unreadable)"
        rows.append({"status": r.status, "meta": meta, "error_text": text})

    pg.on("response", on_resp)
    pg.goto("https://kythe.app", wait_until="networkidle")
    pg.wait_for_timeout(600)
    build = pg.evaluate("typeof KYTHE_BUILD !== 'undefined' ? KYTHE_BUILD : null")
    pg.get_by_text("Meet a Living Circle").first.click()
    pg.wait_for_timeout(3000)
    pg.locator("textarea:visible").first.fill("One short line, please.")
    pg.get_by_role("button", name=re.compile("^Send$")).first.click()
    pg.wait_for_timeout(16000)
    t = pg.inner_text("body")
    i = t.find("One short line, please.")
    seg = t[i:]
    speakers = [n for n in ["Apollo", "FireTongue", "Heather", "William Shakespeare", "Mary Shelley", "Sybil"] if n in seg]
    b.close()

search_rows = [r for r in rows if (r.get("meta") or {}).get("feature") == "search" or "search" in str(r.get("meta"))]
out = {
    "date_utc": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
    "build": build,
    "sends": 1,
    "demo_key_rows": rows,
    "search_rows": search_rows,
    "speakers": speakers,
}
json.dump(out, open(args.out, "w"), indent=1)
print(json.dumps({k: out[k] for k in ("date_utc", "build", "demo_key_rows", "search_rows", "speakers")}, indent=1))
