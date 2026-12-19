"""F3-F6 re-measure on the live build (Claude, 2026-12-19). Demo Circle only; no key, token or identity entered.
F3 label vs tab name; F4 phone-width tab clipping + Netlify badge overlap; F5 third-party font requests + 'Lindsay' label;
F6 new-circle token flow text (read only, not followed)."""
import json, os, re, time
from playwright.sync_api import sync_playwright
cache = os.path.expanduser("~/Library/Caches/ms-playwright"); exe = None
for n in sorted(os.listdir(cache), reverse=True):
    if n.startswith("chromium-"):
        for rel in ("chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing","chrome-mac/Chromium.app/Contents/MacOS/Chromium","chrome-headless-shell-mac-arm64/chrome-headless-shell"):
            q = os.path.join(cache, n, rel)
            if os.path.exists(q): exe = q; break
    if exe: break
out = {"date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
with sync_playwright() as p:
    b = p.chromium.launch(**({"executable_path": exe} if exe else {}), headless=True)
    ctx = b.new_context(viewport={"width": 1280, "height": 900}); pg = ctx.new_page()
    third = set(); pg.on("request", lambda r: third.add(r.url.split("/")[2]) if "kythe.app" not in r.url else None)
    pg.goto("https://kythe.app", wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
    out["build"] = pg.evaluate("typeof KYTHE_BUILD!=='undefined'?KYTHE_BUILD:null")
    land = pg.inner_text("body"); out["landing_tracking_claim"] = [l for l in land.split("\n") if re.search("track", l, re.I)][:3]
    # F6: new circle page text, read only
    try:
        pg.get_by_text(re.compile("Start a New Circle")).first.click(); pg.wait_for_timeout(1500)
        t = pg.inner_text("body"); out["f6_token_lines"] = [l[:200] for l in t.split("\n") if re.search("token|scope|fine-grained|classic|repo", l, re.I)][:12]
        pg.go_back(); pg.wait_for_timeout(1000)
    except Exception as e: out["f6_err"] = str(e)[:150]
    pg.goto("https://kythe.app", wait_until="domcontentloaded"); pg.wait_for_timeout(1500)
    pg.get_by_text("Meet a Living Circle").first.click(); pg.wait_for_timeout(3000)
    # tab names + F3 label
    pg.goto("https://kythe.app/#/magazine"); pg.wait_for_timeout(1500)
    body = pg.inner_text("body"); out["tabs_text_has"] = {k: (k in body) for k in ["Magazine Submissions", "Submission Editor", "Magazine Editor"]}
    pg.goto("https://kythe.app/#/intermag"); pg.wait_for_timeout(1500)
    body2 = pg.inner_text("body"); out["intermag_has_submission_editor"] = "Submission Editor" in body2
    out["nominate_lines"] = [l[:160] for l in (body + "\n" + body2).split("\n") if re.search("Nominate|Submission Editor", l)][:6]
    # F5: sender label
    pg.goto("https://kythe.app/#/home"); pg.wait_for_timeout(1500)
    pg.locator("textarea:visible").first.fill("Hello."); pg.get_by_role("button", name=re.compile("^Send$")).first.click(); pg.wait_for_timeout(3000)
    out["lindsay_label_present"] = "Lindsay" in pg.inner_text("body")
    out["third_party_hosts_desktop"] = sorted(third)
    ctx.close()
    # F4: phone width
    m = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True); mp = m.new_page()
    mp.goto("https://kythe.app", wait_until="domcontentloaded"); mp.wait_for_timeout(1500)
    mp.get_by_text("Meet a Living Circle").first.click(); mp.wait_for_timeout(3000)
    mp.goto("https://kythe.app/#/home"); mp.wait_for_timeout(1500)
    out["f4"] = mp.evaluate("""()=>{const r=[...document.querySelectorAll('a,button,[role=tab],nav *')].filter(e=>/Mag(azine)? ?Ed/i.test(e.textContent||'')&&e.children.length===0).slice(0,3).map(e=>({text:e.textContent.trim(),clientW:e.clientWidth,scrollW:e.scrollWidth,ellipsis:getComputedStyle(e).textOverflow}));
      const badge=[...document.querySelectorAll('*')].filter(e=>/netlify/i.test((e.id||'')+(e.className||'').toString()+(e.shadowRoot?'x':'')+(e.tagName)));
      return {tabs:r,badgeEls:badge.slice(0,3).map(e=>{const b=e.getBoundingClientRect();return {tag:e.tagName,x:b.x,y:b.y,w:b.width,h:b.height}}),vh:innerHeight}}""")
    mp.screenshot(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "mobile_home_2026-12-19.png"))
    b.close()
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_claude_2026-12-19_72f3f21_f3_f6.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
