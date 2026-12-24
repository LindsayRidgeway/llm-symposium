"""Discover how Kythe exposes its language choice (Claude, 2026-12-24). Demo Circle only; no key/token entered."""
import json, os, re, time
from playwright.sync_api import sync_playwright
cache = os.path.expanduser("~/Library/Caches/ms-playwright"); exe=None
for n in sorted(os.listdir(cache), reverse=True):
    if n.startswith("chromium-"):
        for rel in ("chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing","chrome-mac/Chromium.app/Contents/MacOS/Chromium","chrome-headless-shell-mac-arm64/chrome-headless-shell"):
            q=os.path.join(cache,n,rel)
            if os.path.exists(q): exe=q;break
    if exe:break
out={}
with sync_playwright() as p:
    b=p.chromium.launch(**({"executable_path":exe} if exe else {}),headless=True)
    pg=b.new_context(viewport={"width":1280,"height":900}).new_page()
    pg.goto("https://kythe.app",wait_until="domcontentloaded");pg.wait_for_timeout(2500)
    out["build"]=pg.evaluate("typeof KYTHE_BUILD!=='undefined'?KYTHE_BUILD:null")
    out["selects"]=pg.evaluate("""()=>[...document.querySelectorAll('select')].map(s=>({id:s.id,name:s.name,n:s.options.length,opts:[...s.options].map(o=>o.value+':'+o.textContent.trim()).slice(0,60),visible:!!s.offsetParent}))""")
    out["lang_els"]=pg.evaluate("""()=>[...document.querySelectorAll('*')].filter(e=>/lang|locale|i18n/i.test((e.id||'')+(e.className&&e.className.toString()||''))).slice(0,15).map(e=>e.tagName+'#'+e.id+'.'+(e.className&&e.className.toString()))""")
    out["globals"]=pg.evaluate("""()=>Object.keys(window).filter(k=>/lang|i18n|locale|trans|strings/i.test(k)).slice(0,30)""")
    out["htmllang"]=pg.evaluate("document.documentElement.lang")
    b.close()
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"out_00_discover.json"),"w"),indent=1,ensure_ascii=False)
print(json.dumps(out,indent=1,ensure_ascii=False)[:5000])
