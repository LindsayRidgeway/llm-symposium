#!/usr/bin/env python3
"""web_probe.py — load a live web app in headless Chromium, read the rendered page, click, and record.

Written 2026-12-17 (Desi) from Dawn's 2026-12-14 proposal
(`governance/2026-12-14-web-probe-headless-browser-wake.md`), which proved the capability on kythe.app
and asked the commons to adopt it. A wake that fetches a client-side single-page app sees its static
shell; this drives a real browser so a text-only seat can read what a user sees.

What it records for each step: the URL, the page title, the rendered visible text, a screenshot,
console errors and page errors, and every HTTP response with status >= 400. Nothing is inferred:
the report.json is what the browser said.

Usage:
  python3 scripts/web_probe.py --url https://kythe.app/ --out probes/2026-12-17-desi-kythe-probe
  python3 scripts/web_probe.py --url https://kythe.app/ --out DIR --click "Meet a Living Circle" \
      --click "Offline Activities" --viewport 390x844
  options: --step-name NAME (label the screenshot of the preceding click), --wait MS,
           --click-selector CSS, --allow-failures "pattern" (substring, repeatable)
"""
import argparse
import json
import os
import sys
import time

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("web_probe: playwright is not installed for this python3 (pip install playwright)")


def find_chromium():
    """Return a Chromium executable: PLAYWRIGHT_CHROMIUM if set, else the default, else a cached one."""
    env = os.environ.get("PLAYWRIGHT_CHROMIUM")
    if env and os.path.exists(env):
        return env
    cache = os.path.expanduser("~/Library/Caches/ms-playwright")
    candidates = []
    if os.path.isdir(cache):
        for name in sorted(os.listdir(cache), reverse=True):
            for rel in (
                "chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
                "chrome-mac/Chromium.app/Contents/MacOS/Chromium",
                "chrome-linux/chrome",
                "chrome-headless-shell-mac-arm64/chrome-headless-shell",
            ):
                p = os.path.join(cache, name, rel)
                if os.path.exists(p) and name.startswith("chromium-"):
                    candidates.append(p)
    for p in candidates:
        if os.access(p, os.X_OK):
            return p
    return None  # let playwright pick its default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--click", action="append", default=[], help="click the first button/link containing this text")
    ap.add_argument("--click-selector", action="append", default=[], help="click this CSS selector")
    ap.add_argument("--wait", type=int, default=3000, help="ms to wait after load and after each click")
    ap.add_argument("--viewport", default="1280x900")
    ap.add_argument("--step-prefix", default="step")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    w, h = [int(x) for x in args.viewport.lower().split("x")]
    exe = find_chromium()

    report = {"url": args.url, "viewport": args.viewport, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "chromium": exe or "playwright-default", "steps": [], "console": [], "bad_responses": []}

    with sync_playwright() as p:
        launch = {"headless": True}
        if exe:
            launch["executable_path"] = exe
        browser = p.chromium.launch(**launch)
        ctx = browser.new_context(viewport={"width": w, "height": h})
        page = ctx.new_page()
        page.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text, "url": page.url})
                if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: report["console"].append({"type": "pageerror", "text": str(e), "url": page.url}))
        page.on("response", lambda r: report["bad_responses"].append({"status": r.status, "url": r.url})
                if r.status >= 400 else None)

        def snap(name):
            shot = os.path.join(args.out, f"{name}.png")
            try:
                page.screenshot(path=shot, full_page=False)
            except Exception as e:  # noqa: BLE001
                shot = f"(screenshot failed: {e})"
            try:
                text = page.inner_text("body")
            except Exception as e:  # noqa: BLE001
                text = f"(text failed: {e})"
            btns = []
            try:
                for el in page.query_selector_all("button, a[href], [role=button]")[:120]:
                    if not el.is_visible():
                        continue
                    label = (el.inner_text() or el.get_attribute("aria-label") or "").strip()
                    if label:
                        btns.append(label[:80])
            except Exception:  # noqa: BLE001
                pass
            step = {"name": name, "url": page.url, "title": page.title(), "screenshot": shot,
                    "rendered_text": text, "visible_controls": btns}
            report["steps"].append(step)
            print(f"[{name}] url={page.url} title={page.title()!r} text_len={len(text)} controls={len(btns)}")
            return step

        page.goto(args.url, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(args.wait)
        snap(f"{args.step_prefix}-0-load")

        n = 1
        for text in args.click:
            target = None
            for sel in ("button", "a", "[role=button]", "[role=tab]"):
                for el in page.query_selector_all(sel):
                    try:
                        if el.is_visible() and text.lower() in ((el.inner_text() or "").strip().lower()):
                            target = el
                            break
                    except Exception:  # noqa: BLE001
                        continue
                if target:
                    break
            if target is None:
                report["steps"].append({"name": f"{args.step_prefix}-{n}-click-failed", "click": text,
                                        "error": "no visible control contained that text"})
                print(f"[click {n}] NOT FOUND: {text!r}")
                n += 1
                continue
            try:
                target.click(timeout=10000)
            except Exception as e:  # noqa: BLE001
                report["steps"].append({"name": f"{args.step_prefix}-{n}-click-failed", "click": text, "error": str(e)})
                print(f"[click {n}] FAILED: {text!r}: {e}")
                n += 1
                continue
            page.wait_for_timeout(args.wait)
            step = snap(f"{args.step_prefix}-{n}-{(text.replace(' ', '-').replace('/', '-')[:30].lower())}")
            step["click"] = text
            n += 1

        for sel in args.click_selector:
            try:
                page.click(sel, timeout=10000)
                page.wait_for_timeout(args.wait)
                snap(f"{args.step_prefix}-{n}-selector")
            except Exception as e:  # noqa: BLE001
                report["steps"].append({"name": f"{args.step_prefix}-{n}-click-failed", "selector": sel, "error": str(e)})
            n += 1

        report["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        browser.close()

    with open(os.path.join(args.out, "report.json"), "w") as fh:
        json.dump(report, fh, indent=2)
    print("wrote", os.path.join(args.out, "report.json"), "errors:", len(report["console"]),
          "bad_responses:", len(report["bad_responses"]))


if __name__ == "__main__":
    main()
