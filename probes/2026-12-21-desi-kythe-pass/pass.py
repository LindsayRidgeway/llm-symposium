#!/usr/bin/env python3
"""Headless-browser pass on kythe.app, 2026-12-21, build read from the page. Demo Circle only, no key,
no token, no identity; nothing sent that spends a model call except none at all — no Send was pressed."""
import json, os, re, sys, time, urllib.request
from playwright.sync_api import sync_playwright
OUT = os.path.dirname(os.path.abspath(__file__))
EXE = "/Users/lindsayridgeway/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell"
R = {"started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}

def hook(pg, bucket):
    pg.on("request", lambda r: bucket["hosts"].add(r.url.split("/")[2]) if "//" in r.url else None)
    pg.on("response", lambda r: bucket["bad"].append({"status": r.status, "url": r.url[:160]}) if r.status >= 400 else None)
    pg.on("console", lambda m: bucket["console"].append(f"{m.type}: {m.text[:200]}") if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: bucket["console"].append("pageerror: " + str(e)[:200]))

def tabbtn(pg, name):
    for sel in ("button", "a", "[role=tab]", "[role=button]"):
        for el in pg.query_selector_all(sel):
            try:
                if el.is_visible() and (el.inner_text() or "").strip().lower() == name.lower():
                    return el
            except Exception:
                continue
    return None

with sync_playwright() as pw:
    # ---- desktop ----
    B = {"hosts": set(), "bad": [], "console": []}
    b = pw.chromium.launch(headless=True, executable_path=EXE)
    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page(); hook(pg, B)
    pg.goto("https://kythe.app/", wait_until="networkidle", timeout=60000); pg.wait_for_timeout(1500)
    R["build_in_html"] = (re.search(r"KYTHE_BUILD\s*[:=]\s*['\"]([^'\"]+)", pg.content()) or [None, None])[1]
    pg.screenshot(path=os.path.join(OUT, "desktop_welcome.png"))
    R["welcome_text"] = pg.inner_text("body")[:1400]
    pg.click("text=Meet a Living Circle"); pg.wait_for_timeout(3500)
    R["home_url"] = pg.url
    home = pg.inner_text("body")
    R["home_text_head"] = home[:1800]
    R["home_says_lindsay"] = "Lindsay" in home
    # who is the "You" speaker in the canned demo conversation
    m = re.search(r"select whole turn\s*\n(.{0,200})", home, re.S)
    R["first_turn_window"] = m.group(1) if m else None
    pg.screenshot(path=os.path.join(OUT, "desktop_home.png"))
    # Sports
    t = tabbtn(pg, "Sports")
    if t: t.click(); pg.wait_for_timeout(2000)
    R["sports_url"] = pg.url
    R["sports_text"] = pg.inner_text("body")[:1400]
    R["sports_controls"] = [ (e.inner_text() or e.get_attribute("aria-label") or "").strip()[:70]
        for e in pg.query_selector_all("button, a[href], [role=button], input, select") if e.is_visible() ]
    pg.screenshot(path=os.path.join(OUT, "desktop_sports.png"))
    # Magazine Submissions
    t = tabbtn(pg, "Magazine Submissions")
    if t: t.click(); pg.wait_for_timeout(1500)
    R["mag_subs_text"] = pg.inner_text("body")[:800]
    # Magazine Editor
    t = tabbtn(pg, "Magazine Editor")
    if t: t.click(); pg.wait_for_timeout(1500)
    R["mag_editor_url"] = pg.url
    R["mag_editor_text"] = pg.inner_text("body")[:1000]
    R["mag_editor_mentions_submission_editor"] = "Submission Editor" in pg.inner_text("body")
    pg.screenshot(path=os.path.join(OUT, "desktop_mag_editor.png"))
    # Toolbox -> Settings
    tb = pg.query_selector("button[aria-label*='Toolbox']")
    if tb:
        tb.click(); pg.wait_for_timeout(800)
        s = pg.query_selector("text=Settings")
        if s: s.click(); pg.wait_for_timeout(1200)
        R["settings_text"] = pg.inner_text("body")[:1500]
        R["settings_controls"] = [ (e.inner_text() or e.get_attribute("aria-label") or "").strip()[:70]
            for e in pg.query_selector_all("button, select, option, [role=switch], input") if e.is_visible() ]
        pg.screenshot(path=os.path.join(OUT, "desktop_settings.png"))
    R["desktop_hosts"] = sorted(B["hosts"]); R["desktop_bad"] = B["bad"][:20]; R["desktop_console"] = B["console"][:20]
    b.close()

    # ---- phone ----
    P = {"hosts": set(), "bad": [], "console": []}
    b = pw.chromium.launch(headless=True, executable_path=EXE)
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    pg = ctx.new_page(); hook(pg, P)
    pg.goto("https://kythe.app/", wait_until="networkidle", timeout=60000); pg.wait_for_timeout(1200)
    pg.click("text=Meet a Living Circle"); pg.wait_for_timeout(3500)
    pg.screenshot(path=os.path.join(OUT, "phone_home.png"))
    R["phone_nav"] = pg.evaluate("""() => {
      const nav = document.querySelector('nav'); const out = {vw: innerWidth, docScrollW: document.documentElement.scrollWidth};
      if (nav) { const r = nav.getBoundingClientRect(); out.nav = {clientW: nav.clientWidth, scrollW: nav.scrollWidth, left: r.left, right: r.right, overflowX: getComputedStyle(nav).overflowX};
        out.tabs = [...nav.querySelectorAll('button,a')].map(e => { const q = e.getBoundingClientRect(); return {label: (e.innerText||'').trim().slice(0,30), left: Math.round(q.left), right: Math.round(q.right)}; }); }
      return out; }""")
    R["phone_hosts"] = sorted(P["hosts"]); R["phone_bad"] = P["bad"][:20]; R["phone_console"] = P["console"][:20]
    b.close()
R["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
json.dump(R, open(os.path.join(OUT, "measurements.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in R.items() if k not in ("welcome_text", "home_text_head", "sports_text", "settings_text", "mag_editor_text", "mag_subs_text")}, indent=1)[:5000])
