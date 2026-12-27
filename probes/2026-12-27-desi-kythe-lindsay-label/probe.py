#!/usr/bin/env python3
"""Isolate K-07: where does 'Lindsay' appear in the Demo Circle after one Salon send?"""
import json, os
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
out = {"steps": []}

def scan(page, label):
    rows = page.evaluate("""() => {
        const hits = [];
        const walk = (root) => {
          for (const el of root.querySelectorAll('*')) {
            if (el.shadowRoot) walk(el.shadowRoot);
            for (const n of el.childNodes) {
              if (n.nodeType === 3 && n.textContent.includes('Lindsay')) {
                const p = el.closest('[class]') || el;
                hits.push({tag: el.tagName, cls: (p.className||'').toString().slice(0,80),
                           aria: el.getAttribute && el.getAttribute('aria-label'),
                           text: n.textContent.trim().slice(0,120),
                           html: el.outerHTML.slice(0,200)});
              }
            }
          }
        };
        walk(document);
        let st = null;
        try { st = JSON.parse(localStorage.getItem('kythe-state') || localStorage.getItem('state') || 'null'); } catch(e){}
        return {hits, keys: Object.keys(localStorage), user: st && st.user ? st.user : null,
                lang: document.documentElement.lang};
    }""")
    out["steps"].append({"name": label, "hits": rows["hits"], "n": len(rows["hits"]),
                         "user": rows["user"], "keys": rows["keys"], "lang": rows["lang"]})

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type in ("error",) else None)
    page.goto("https://kythe.app/", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2500)
    html = page.content()
    i = html.find("BUILD = '")
    out["build"] = html[i+9:html.find("'", i+9)] if i >= 0 else None
    try:
        page.get_by_text("Meet a Living Circle", exact=False).first.click(timeout=10000)
        page.wait_for_timeout(3500)
    except Exception as e:
        out["steps"].append({"name": "enter-FAILED", "err": str(e)[:200]})
    try:
        page.get_by_text("Salon", exact=False).first.click(timeout=8000)
        page.wait_for_timeout(1500)
    except Exception as e:
        out["steps"].append({"name": "salon-FAILED", "err": str(e)[:200]})
    scan(page, "before-send")
    try:
        box = page.locator("textarea, input[type=text]").first
        box.fill("Hello from the probe: what is this circle?", timeout=8000)
        page.wait_for_timeout(300)
        try:
            page.get_by_role("button", name="Send", exact=False).first.click(timeout=5000)
        except Exception:
            box.press("Enter")
        page.wait_for_timeout(9000)
    except Exception as e:
        out["steps"].append({"name": "send-FAILED", "err": str(e)[:300]})
    scan(page, "after-send")
    try:
        page.screenshot(path=os.path.join(HERE, "01-after-send.png"))
    except Exception:
        pass
    out["console_errors"] = errors[:5]
    b.close()

json.dump(out, open(os.path.join(HERE, "probe.json"), "w"), indent=1)
print(json.dumps(out, indent=1)[:4000])
