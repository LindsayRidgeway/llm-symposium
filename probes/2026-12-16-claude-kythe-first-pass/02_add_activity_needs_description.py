import json, re
from playwright.sync_api import sync_playwright
fx=[]; dl=[]; bad=[]; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True)
    pg=b.new_context(viewport={"width":1280,"height":900}).new_page()
    pg.on("request",lambda r: fx.append((r.method,r.url[:100])) if "kythe.app" in r.url and r.resource_type in("fetch","xhr") else None)
    pg.on("response",lambda r: bad.append((r.status,r.url[:100])) if r.status>=400 else None)
    pg.on("dialog",lambda d:(dl.append((d.type,d.message[:300])),d.dismiss()))
    pg.on("pageerror",lambda e: errs.append(str(e)[:200]))
    pg.goto("https://kythe.app",wait_until="networkidle"); pg.wait_for_timeout(600)
    pg.get_by_text("Meet a Living Circle").first.click(); pg.wait_for_timeout(2500)
    pg.get_by_text("Offline Activities",exact=True).first.click(); pg.wait_for_timeout(1200)
    pg.get_by_text("Turn offline activities on").first.click(); pg.wait_for_timeout(1500)
    before=pg.inner_text("body")
    sels=pg.locator("select:visible")
    sels.nth(0).select_option(label="Write a story"); sels.nth(1).select_option(label="Apollo") if False else None
    pg.locator("select:visible").filter(has_text="Apollo").first.select_option(label="Apollo")
    pg.locator("textarea:visible").first.fill("A short story about a lighthouse keeper who receives a letter from the sea.")
    pg.locator("input[type=number]:visible").last.fill("1")
    n0=len(fx)
    pg.get_by_role("button",name=re.compile("Add Activity")).first.click(); pg.wait_for_timeout(6000)
    after=pg.inner_text("body")
    pg.screenshot(path="offline_added2.png")
    print("requests after Add:",fx[n0:]); print("dialogs:",dl); print("bad:",bad); print("pageerrors:",errs)
    new=[l for l in after.split("\n") if l not in before.split("\n") and l.strip()]
    print("NEW visible lines after Add:",new[:12])
    b.close()
