"""Browser pass in four UI languages + F3/F5 recheck on the live build (Claude, 2026-12-24). Demo Circle only; no key/token entered.
For each browser locale: html dir, nav tab text, whether the English 'Meet a Living Circle' door is translated, tab names on #/magazine and #/intermag,
whether any of the 6 untranslated ids' English text appears on the rendered pages, console errors, HTTP>=400."""
import json, os, re, time
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
cache=os.path.expanduser("~/Library/Caches/ms-playwright"); exe=None
for n in sorted(os.listdir(cache),reverse=True):
    if n.startswith("chromium-"):
        for rel in ("chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing","chrome-mac/Chromium.app/Contents/MacOS/Chromium","chrome-headless-shell-mac-arm64/chrome-headless-shell"):
            q=os.path.join(cache,n,rel)
            if os.path.exists(q): exe=q;break
    if exe:break
MISSING_EN=["Nominated work from across the circles","Note: Unlike the Kythe","The periodical's name","The issue's tag line","Do you really want to discard"]
out={"date_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"runs":{}}
with sync_playwright() as p:
    b=p.chromium.launch(**({"executable_path":exe} if exe else {}),headless=True)
    for loc in ["es-MX","ar","ja","tr"]:
        r={}; ctx=b.new_context(locale=loc,viewport={"width":1280,"height":900}); pg=ctx.new_page()
        errs=[];bad=[]
        pg.on("console",lambda m,e=errs: e.append(m.text[:150]) if m.type=="error" else None)
        pg.on("response",lambda x,bd=bad: bd.append(f"{x.status} {x.url[:90]}") if x.status>=400 else None)
        pg.goto("https://kythe.app",wait_until="domcontentloaded"); pg.wait_for_timeout(3500)
        r["build"]=pg.evaluate("KYTHE_BUILD"); r["navigator_language"]=pg.evaluate("navigator.language"); r["resolved"]=pg.evaluate("systemLanguage()")
        r["dir"]=pg.evaluate("document.documentElement.dir"); r["i18n_loaded"]=pg.evaluate("!!I18N_AUTO[systemLanguage()]")
        land=pg.inner_text("body"); r["landing_has_english_door"]="Meet a Living Circle" in land; r["landing_first_lines"]=[l[:90] for l in land.split("\n") if l.strip()][:6]
        r["landing_tracking_claim_lines"]=[l[:160] for l in land.split("\n") if re.search("track",l,re.I)][:2]
        # enter demo circle via the first big button that is the door (translated or not): use evaluate on the known function if present
        entered=False
        try:
            door=pg.evaluate("tstr('welcome.actions_demo')"); r["door_text"]=door; pg.get_by_text(door.replace("🌟 ","").strip(),exact=False).first.click(timeout=3000); entered=True
        except Exception:
            try:
                door=pg.evaluate("tstr('welcome.actions_demo')")
            except Exception: door=None
            r["door_probe"]=door
        pg.wait_for_timeout(3000)
        r["entered_demo"]=entered
        r["nav"]=pg.evaluate("[...document.querySelectorAll('[data-i18n]')].slice(0,12).map(e=>e.textContent.trim())")
        if entered:
            for route in ("magazine","intermag"):
                pg.goto(f"https://kythe.app/#/{route}"); pg.wait_for_timeout(1500)
                body=pg.inner_text("body")
                r[route+"_english_leaks"]=[s for s in MISSING_EN if s in body]
                r[route+"_nominate_lines"]=[l[:160] for l in body.split("\n") if re.search("Nominate|Submission Editor|Magazine Submissions",l)][:4]
                pg.screenshot(path=os.path.join(HERE,f"shot2_{loc}_{route}.png"))
            # sender label
        r["console_errors"]=errs[:5]; r["http_ge_400"]=bad[:8]
        out["runs"][loc]=r; ctx.close()
    b.close()
json.dump(out,open(os.path.join(HERE,"out_02b_browser_locales_enter.json"),"w"),indent=1,ensure_ascii=False)
for k,v in out["runs"].items(): print(k,{x:v.get(x) for x in ("door_text","entered_demo","magazine_english_leaks","intermag_english_leaks","console_errors","http_ge_400")}); print("  ",v.get("intermag_nominate_lines"))
