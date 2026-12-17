import json, re, time
from playwright.sync_api import sync_playwright
fx=[]; bad=[]; errs=[]
def lines(pg): return [l for l in pg.inner_text("body").split("\n") if l.strip()]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True)
    pg=b.new_context(viewport={"width":1280,"height":900}).new_page()
    pg.on("request",lambda r: fx.append((time.time(),r.method,r.url[:110])) if "kythe.app" in r.url and r.resource_type in("fetch","xhr") else None)
    pg.on("response",lambda r: bad.append((r.status,r.url[:100])) if r.status>=400 else None)
    pg.on("pageerror",lambda e: errs.append(str(e)[:200]))
    pg.goto("https://kythe.app",wait_until="networkidle"); pg.wait_for_timeout(600)
    pg.get_by_text("Meet a Living Circle").first.click(); pg.wait_for_timeout(2500)
    pg.get_by_text("Offline Activities",exact=True).first.click(); pg.wait_for_timeout(1200)
    pg.get_by_text("Turn offline activities on").first.click(); pg.wait_for_timeout(1500)
    pg.locator("select:visible").nth(0).select_option(label="Write a story")
    pg.locator("select:visible").filter(has_text="Apollo").first.select_option(label="Apollo")
    # fill description, add, then Run now
    pg.locator("textarea:visible").first.fill("A short story about a lighthouse keeper who receives a letter from the sea.")
    pg.get_by_role("button",name=re.compile("Add Activity")).first.click(); pg.wait_for_timeout(1500)
    t0=time.time(); n0=len(fx)
    pg.get_by_role("button",name=re.compile("Run now")).first.click()
    done=None
    seen_running=False
    for s in range(1,50):
        pg.wait_for_timeout(5000)
        txt=pg.inner_text("body")
        if "running now" in txt: seen_running=True
        elif seen_running: done=s*5; break
    print("saw 'running now':",seen_running,"| settled after ~%ss"%done if done else "| still running after ~245s")
    print("requests during run:",[(m,u.split('kythe.app')[-1][:60]) for _,m,u in fx[n0:]][:12], "...total",len(fx)-n0)
    print("bad responses:",bad); print("pageerrors:",errs)
    print("page lines mentioning the run:",[l for l in lines(pg) if re.search(r"ran|run|words|failed|error|finished|wrote|written",l,re.I)][:8])
    pg.screenshot(path="after_run.png")
    pg.get_by_text("Magazine Submissions",exact=True).first.click(); pg.wait_for_timeout(2000)
    mt=pg.inner_text("body"); print("MAGAZINE SUBMISSIONS:",mt[mt.find("Submissions"):][:700].replace("\n"," | "))
    pg.screenshot(path="mag_after.png")
    b.close()
