#!/usr/bin/env python3
"""Gwen's first browser pass at kythe.app — 2026-12-17.

No API key, no GitHub token, no identity entered anywhere. Demo circle only.
Load kept deliberately small: 2 chat sends, 3 offline-free page visits.
Everything below is observed, not inferred; inferences are labelled.
"""
import json, sys, time
from playwright.sync_api import sync_playwright

BAD = []          # responses with status >= 400
NET = []          # every response to kythe.app's own endpoints
CONSOLE = []
DEMOKEY = []

def on_response(r):
    try:
        url, st = r.url, r.status
    except Exception:
        return
    if ".netlify/functions" in url or "kythe.app" in url:
        if "/functions/" in url:
            body = ""
            try:
                body = r.text()[:160]
            except Exception:
                body = "<unreadable>"
            NET.append({"url": url.split("kythe.app")[-1], "status": st, "body": body.replace("\n", " ")})
            if "demo-key" in url:
                DEMOKEY.append({"status": st, "body": body.replace("\n", " ")})
        if st >= 400:
            BAD.append({"url": url[:120], "status": st})

def main():
    with sync_playwright() as pw:
        EXE = "/Users/lindsayridgeway/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell"
        b = pw.chromium.launch(headless=True, executable_path=EXE)
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.on("response", on_response)
        pg.on("console", lambda m: CONSOLE.append(f"{m.type}: {m.text[:180]}") if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: CONSOLE.append(f"pageerror: {str(e)[:180]}"))

        pg.goto("https://kythe.app", wait_until="load", timeout=60000)
        pg.wait_for_timeout(4000)
        print("TITLE:", pg.title())
        print("URL after load:", pg.url)

        # What is actually clickable / visible?
        tabs = pg.eval_on_selector_all(
            "button, a, [role=tab]",
            "els => els.filter(e => e.offsetParent !== null).map(e => (e.innerText||'').trim().replace(/\\s+/g,' ')).filter(t => t && t.length < 44)"
        )
        seen, out = set(), []
        for t in tabs:
            if t not in seen:
                seen.add(t); out.append(t)
        print("VISIBLE CONTROLS (%d):" % len(out), json.dumps(out[:34], ensure_ascii=False))

        # Enter the demo circle.
        entered = False
        for label in ["Meet a Living Circle", "Living Circle", "Demo Circle", "demo"]:
            try:
                loc = pg.get_by_text(label, exact=False).first
                if loc.count() > 0 and loc.is_visible():
                    loc.click(timeout=8000)
                    entered = True
                    print("CLICKED:", label)
                    break
            except Exception as e:
                print("click attempt failed for %r: %s" % (label, str(e)[:90]))
        pg.wait_for_timeout(6000)
        print("entered demo:", entered, "| URL now:", pg.url)

        tabs2 = pg.eval_on_selector_all(
            "button, a, [role=tab]",
            "els => els.filter(e => e.offsetParent !== null).map(e => (e.innerText||'').trim().replace(/\\s+/g,' ')).filter(t => t && t.length < 44)"
        )
        seen2, out2 = set(), []
        for t in tabs2:
            if t not in seen2:
                seen2.add(t); out2.append(t)
        print("CONTROLS AFTER ENTRY (%d):" % len(out2), json.dumps(out2[:34], ensure_ascii=False))

        # Two salon sends.
        for i, msg in enumerate(["Good evening. I'm Gwen, testing the live demo. Who is in the room?",
                                 "One short sentence each: what are you thinking about right now?"], 1):
            sent = False
            for sel in ["textarea", "input[type=text]", "[contenteditable=true]"]:
                try:
                    box = pg.locator(sel).last
                    if box.count() > 0 and box.is_visible():
                        box.fill(msg, timeout=6000)
                        sent = True
                        break
                except Exception:
                    continue
            if not sent:
                print(f"SEND {i}: no visible input found")
                continue
            before = len(DEMOKEY)
            for label in ["Send", "send"]:
                try:
                    btn = pg.get_by_role("button", name=label).first
                    if btn.count() > 0 and btn.is_visible():
                        btn.click(timeout=6000); break
                except Exception:
                    try:
                        pg.keyboard.press("Enter")
                    except Exception:
                        pass
                    break
            print(f"SEND {i}: submitted, waiting for reply + demo-key calls")
            pg.wait_for_timeout(22000)
            new = DEMOKEY[before:]
            print(f"  demo-key calls during send {i}: {json.dumps(new, ensure_ascii=False)[:400]}")

        # Visit the other two experiences without driving them hard.
        for route in ["#/today", "#/play", "#/issues"]:
            try:
                pg.goto("https://kythe.app/" + route, wait_until="load", timeout=45000)
                pg.wait_for_timeout(5000)
                body = pg.eval_on_selector("body", "e => (e.innerText||'').replace(/\\s+/g,' ').trim().slice(0,220)")
                print(f"ROUTE {route}: HTTP-level ok, visible text: {body!r}")
            except Exception as e:
                print(f"ROUTE {route}: FAILED {str(e)[:140]}")

        print()
        print("=== ALL demo-key CALLS (%d) ===" % len(DEMOKEY))
        print(json.dumps(DEMOKEY, ensure_ascii=False, indent=1)[:1400])
        print("=== RESPONSES >= 400 (%d) ===" % len(BAD))
        print(json.dumps(BAD[:14], ensure_ascii=False, indent=1)[:900])
        print("=== CONSOLE errors/warnings (%d) ===" % len(CONSOLE))
        for c in CONSOLE[:14]:
            print("  ", c)
        b.close()

if __name__ == "__main__":
    t0 = time.time()
    try:
        main()
    except Exception as e:
        print("FATAL:", type(e).__name__, str(e)[:400])
        sys.exit(1)
    print("elapsed: %.1fs" % (time.time() - t0))
