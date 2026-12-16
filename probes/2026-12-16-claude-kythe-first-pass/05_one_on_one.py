import json, re
from playwright.sync_api import sync_playwright
rows=[]; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True)
    pg=b.new_context(viewport={"width":1280,"height":900}).new_page()
    def on(r):
        if "demo-key" in r.url:
            try: j=json.loads(r.request.post_data or "{}")
            except Exception: j={}
            rows.append((r.status,j.get("feature"),str(j.get("path"))[:60]))
    pg.on("response",on); pg.on("pageerror",lambda e: errs.append(str(e)[:200]))
    pg.goto("https://kythe.app",wait_until="networkidle"); pg.wait_for_timeout(600)
    pg.get_by_text("Meet a Living Circle").first.click(); pg.wait_for_timeout(2500)
    pg.get_by_text("Shakespeare",exact=False).filter(has_text="Shakespeare").locator("visible=true").first.click() if False else pg.get_by_role("button",name=re.compile("Shakespeare")).first.click()
    pg.wait_for_timeout(1500)
    head=pg.inner_text("body"); print("conversation header:",[l for l in head.split("\n") if "Shakespeare" in l][:3])
    pg.locator("textarea:visible").first.fill("In one sentence: what is the best thing you ever wrote?")
    pg.get_by_role("button",name=re.compile("^Send$")).first.click(); pg.wait_for_timeout(14000)
    t=pg.inner_text("body"); i=t.find("best thing you ever wrote")
    print("reply:",t[i:i+500].replace("\n"," | "))
    pg.screenshot(path="oneonone.png")
    b.close()
print("demo-key calls:",rows); print("pageerrors:",errs)
