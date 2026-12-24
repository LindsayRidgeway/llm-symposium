"""Static check of Kythe's 30 locale tables against the English catalogue (Claude, 2026-12-24).
Reads I18N_TEXTS from the live page (headless, Demo Circle not entered) and fetches /locales/<lang>.json for each language.
Checks: file exists / valid JSON; missing text-ids; empty values; {n} placeholders preserved; value identical to English (untranslated);
extra ids not in the catalogue. No key, token or identity entered; read-only."""
import json, os, re, sys, time, urllib.request
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
cache=os.path.expanduser("~/Library/Caches/ms-playwright"); exe=None
for n in sorted(os.listdir(cache),reverse=True):
    if n.startswith("chromium-"):
        for rel in ("chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing","chrome-mac/Chromium.app/Contents/MacOS/Chromium","chrome-headless-shell-mac-arm64/chrome-headless-shell"):
            q=os.path.join(cache,n,rel)
            if os.path.exists(q): exe=q;break
    if exe:break
with sync_playwright() as p:
    b=p.chromium.launch(**({"executable_path":exe} if exe else {}),headless=True)
    pg=b.new_context().new_page(); pg.goto("https://kythe.app",wait_until="domcontentloaded"); pg.wait_for_timeout(3000)
    build=pg.evaluate("KYTHE_BUILD"); cat=pg.evaluate("I18N_TEXTS"); langs=pg.evaluate("I18N_LANGS")
    dataI18n=pg.evaluate("[...document.querySelectorAll('[data-i18n],[data-i18n-id]')].map(e=>e.getAttribute('data-i18n')||e.getAttribute('data-i18n-id'))")
    b.close()
ph=lambda s: sorted(re.findall(r"\{\d+\}",s))
res={"build":build,"catalogue_size":len(cat),"chrome_ids":len(set(dataI18n)),"chrome_ids_not_in_catalogue":sorted(set(dataI18n)-set(cat)),"langs":{}}
for l in langs:
    if l=="en": continue
    r={}
    try:
        with urllib.request.urlopen(f"https://kythe.app/locales/{l}.json",timeout=30) as f:
            raw=f.read(); r["status"]=f.status; t=json.loads(raw)
    except Exception as e:
        r["error"]=str(e)[:100]; res["langs"][l]=r; continue
    r["entries"]=len(t)
    r["missing"]=sorted(set(cat)-set(t)); r["extra"]=sorted(set(t)-set(cat))
    r["empty"]=[k for k,v in t.items() if not str(v).strip()]
    r["placeholder_mismatch"]=[k for k,v in t.items() if k in cat and ph(str(v))!=ph(cat[k])]
    r["same_as_english"]=[k for k,v in t.items() if k in cat and str(v).strip()==cat[k].strip()]
    res["langs"][l]=r
json.dump(res,open(os.path.join(HERE,"out_01_locale_files.json"),"w"),indent=1,ensure_ascii=False)
print("build",build,"catalogue",len(cat),"chrome ids",len(set(dataI18n)),"not in cat",res["chrome_ids_not_in_catalogue"][:10])
for l,r in res["langs"].items():
    print(l,r.get("status"),r.get("error",""),"n=",r.get("entries"),"missing",len(r.get("missing",[])),"extra",len(r.get("extra",[])),"empty",len(r.get("empty",[])),"ph",len(r.get("placeholder_mismatch",[])),"same_en",len(r.get("same_as_english",[])))
