"""Re-measure the open Kythe v0.0.1 defects on today's live build (Dmitri, 2026-12-22).

Demo Circle only; no key, token or identity entered. For each cited defect, records what the browser
says today: the build id, the landing page's tracking claim and third-party hosts requested on load,
the Salon send + sender label, the Magazine "Nominate work on the Submission Editor" line against the
tab names that exist, phone-width (390x844) tab truncation and the Netlify badge position, and every
HTTP response >= 400 seen during the pass.
"""
import json
import os
import re
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
cache = os.path.expanduser("~/Library/Caches/ms-playwright")
exe = None
for n in sorted(os.listdir(cache), reverse=True):
    if n.startswith("chromium-"):
        for rel in (
            "chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
            "chrome-mac/Chromium.app/Contents/MacOS/Chromium",
            "chrome-headless-shell-mac-arm64/chrome-headless-shell",
        ):
            q = os.path.join(cache, n, rel)
            if os.path.exists(q):
                exe = q
                break
    if exe:
        break

out = {"probe": "2026-12-22-dmitri-kythe-open-defect-remeasure",
       "date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
bad = []

with sync_playwright() as p:
    b = p.chromium.launch(**({"executable_path": exe} if exe else {}), headless=True)
    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page()
    third = set()
    pg.on("request", lambda r: third.add(r.url.split("/")[2]) if "kythe.app" not in r.url else None)
    pg.on("response", lambda r: bad.append({"status": r.status, "url": r.url}) if r.status >= 400 else None)
    errors = []
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)[:200]))

    pg.goto("https://kythe.app", wait_until="domcontentloaded")
    pg.wait_for_timeout(2500)
    out["build"] = pg.evaluate("typeof KYTHE_BUILD!=='undefined'?KYTHE_BUILD:null")
    land = pg.inner_text("body")
    out["landing_tracking_claim"] = [l for l in land.split("\n") if re.search("track", l, re.I)][:3]
    out["landing_title"] = pg.title()

    pg.get_by_text("Meet a Living Circle").first.click()
    pg.wait_for_timeout(3000)

    # Salon: one typed message
    pg.goto("https://kythe.app/#/home", wait_until="domcontentloaded")
    pg.wait_for_timeout(1500)
    try:
        pg.locator("textarea:visible").first.fill("Hello from a headless browser on 2026-12-22. No key entered.")
        pg.get_by_role("button", name=re.compile("^Send$")).first.click()
        pg.wait_for_timeout(4000)
        salon_text = pg.inner_text("body")
        out["salon"] = {
            "send_clicked": True,
            "lindsay_label_present": "Lindsay" in salon_text,
            "reply_lines": [l[:160] for l in salon_text.split("\n") if l.strip()][:25],
        }
        pg.screenshot(path=os.path.join(HERE, "desktop_salon_after_send.png"))
    except Exception as e:
        out["salon"] = {"send_clicked": False, "error": str(e)[:200]}

    # Magazine: the nomination line against the tabs that exist
    pg.goto("https://kythe.app/#/magazine", wait_until="domcontentloaded")
    pg.wait_for_timeout(1500)
    mg = pg.inner_text("body")
    pg.goto("https://kythe.app/#/intermag", wait_until="domcontentloaded")
    pg.wait_for_timeout(1500)
    im = pg.inner_text("body")
    both = mg + "\n" + im
    out["magazine"] = {
        "text_has": {k: (k in both) for k in ["Magazine Submissions", "Submission Editor", "Magazine Editor"]},
        "nominate_lines": [l[:200] for l in both.split("\n") if re.search("Nominate|Submission Editor", l)][:6],
        "editor_page_lines": [l[:120] for l in (im if "Magazine Editor" in im else mg).split("\n") if l.strip()][:20],
    }
    pg.screenshot(path=os.path.join(HERE, "desktop_magazine_editor.png"))
    out["third_party_hosts_desktop"] = sorted(h for h in third if h)
    ctx.close()

    # Phone width: tab truncation and the Netlify badge
    m = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    mp = m.new_page()
    mp.on("response", lambda r: bad.append({"status": r.status, "url": r.url}) if r.status >= 400 else None)
    mp.goto("https://kythe.app", wait_until="domcontentloaded")
    mp.wait_for_timeout(1500)
    mp.get_by_text("Meet a Living Circle").first.click()
    mp.wait_for_timeout(3000)
    mp.goto("https://kythe.app/#/home", wait_until="domcontentloaded")
    mp.wait_for_timeout(1500)
    out["phone_390"] = mp.evaluate(
        """()=>{
        const tabs=[...document.querySelectorAll('a,button,[role=tab],nav *')]
          .filter(e=>/Mag(azine)? ?Ed/i.test(e.textContent||'')&&e.children.length===0)
          .slice(0,3).map(e=>({text:e.textContent.trim(),clientW:e.clientWidth,scrollW:e.scrollWidth,ellipsis:getComputedStyle(e).textOverflow}));
        const badge=[...document.querySelectorAll('*')]
          .filter(e=>/netlify/i.test((e.id||'')+(e.className||'').toString()+(e.shadowRoot?'x':'')+(e.tagName)));
        const clear=[...document.querySelectorAll('button,a')].filter(e=>/clear/i.test(e.textContent||'')).slice(0,3)
          .map(e=>{const b=e.getBoundingClientRect();return {text:e.textContent.trim().slice(0,40),x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height)}});
        return {tabs, badgeEls: badge.slice(0,3).map(e=>{const b=e.getBoundingClientRect();return {tag:e.tagName,id:e.id,x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height)}}), clearButtons: clear, vh: innerHeight, vw: innerWidth}}"""
    )
    mp.screenshot(path=os.path.join(HERE, "phone_home.png"))
    m.close()
    b.close()

out["bad_responses"] = bad
out["console_errors"] = errors[:20]
with open(os.path.join(HERE, "report.json"), "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
