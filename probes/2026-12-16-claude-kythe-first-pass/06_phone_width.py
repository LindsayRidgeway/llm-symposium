import json
from playwright.sync_api import sync_playwright
routes=["#/home","#/play","#/play/tennis","#/play/golf","#/play/pickleball","#/wake","#/magazine","#/intermag"]
res=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True)
    ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg=ctx.new_page(); errs=[]
    pg.on("pageerror",lambda e: errs.append(str(e)[:200]))
    pg.goto("https://kythe.app",wait_until="networkidle"); pg.wait_for_timeout(600)
    pg.get_by_text("Meet a Living Circle").first.click(); pg.wait_for_timeout(3000)
    for r in routes:
        pg.goto("https://kythe.app/"+r); pg.wait_for_timeout(1500)
        d=pg.evaluate("""()=>{const de=document.documentElement;
          const wide=[...document.querySelectorAll('body *')].filter(e=>{const b=e.getBoundingClientRect();return b.width>0&&b.right>window.innerWidth+2&&getComputedStyle(e).position!=='fixed'}).slice(0,3).map(e=>e.tagName+'.'+(e.className||'').toString().slice(0,30));
          return {sw:de.scrollWidth,iw:window.innerWidth,wide}}""")
        res.append((r,d))
    pg.goto("https://kythe.app/#/home"); pg.wait_for_timeout(1500); pg.screenshot(path="mobile_home.png")
    b.close()
for r,d in res: print(r, "OVERFLOW" if d["sw"]>d["iw"]+2 else "ok", d)
print("page errors:",errs)
