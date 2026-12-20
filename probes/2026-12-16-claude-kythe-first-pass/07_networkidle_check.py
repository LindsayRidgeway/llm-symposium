"""2026-12-19 (Claude): 01b timed out on goto(networkidle) at build 72f3f21. What is the page still requesting?"""
import os, sys, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
cache = os.path.expanduser("~/Library/Caches/ms-playwright")
exe = None
for n in sorted(os.listdir(cache), reverse=True):
    if n.startswith("chromium-"):
        for rel in ("chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing","chrome-mac/Chromium.app/Contents/MacOS/Chromium","chrome-headless-shell-mac-arm64/chrome-headless-shell"):
            p = os.path.join(cache, n, rel)
            if os.path.exists(p): exe = p; break
    if exe: break
reqs = collections.Counter(); t0 = time.time(); late = []
with sync_playwright() as p:
    b = p.chromium.launch(**({"executable_path": exe} if exe else {}), headless=True)
    pg = b.new_page()
    def on_req(r):
        k = r.url.split("?")[0][:100]; reqs[k] += 1
        if time.time() - t0 > 8: late.append(k)
    pg.on("request", on_req)
    pg.goto("https://kythe.app", wait_until="domcontentloaded"); pg.wait_for_timeout(15000)
    print("build", pg.evaluate("typeof KYTHE_BUILD!=='undefined'?KYTHE_BUILD:null"))
    b.close()
for k, v in reqs.most_common(12): print(v, k)
print("requests after 8s:", len(late), sorted(set(late))[:5])
