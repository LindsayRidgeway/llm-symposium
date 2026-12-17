import json, re
from playwright.sync_api import sync_playwright
rows=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True)
    pg=b.new_context(viewport={"width":1280,"height":900}).new_page()
    def on_resp(r):
        if "demo-key" not in r.url: return
        req=r.request; body=req.post_data or ""
        try: j=json.loads(body)
        except Exception: j={}
        def pick(d,keys=("model","provider","service","stream","reasoning","max_tokens","temperature")):
            return {k:d[k] for k in keys if isinstance(d,dict) and k in d and not isinstance(d[k],(dict,list))}
        meta=pick(j)
        if isinstance(j,dict): meta["top_level_fields"]=sorted(j.keys()); meta["feature"]=j.get("feature"); meta["method"]=j.get("method"); meta["path"]=str(j.get("path"))[:80]
        text=""
        if r.status>=400:
            try: text=r.text()[:80]
            except Exception: text="(unreadable)"
        rows.append({"status":r.status,"meta":meta,"error_text":text})
    pg.on("response",on_resp)
    pg.goto("https://kythe.app",wait_until="networkidle"); pg.wait_for_timeout(600)
    pg.get_by_text("Meet a Living Circle").first.click(); pg.wait_for_timeout(3000)
    pg.locator("textarea:visible").first.fill("One short line, please.")
    pg.get_by_role("button",name=re.compile("^Send$")).first.click(); pg.wait_for_timeout(16000)
    # who actually spoke in this round?
    t=pg.inner_text("body"); i=t.find("One short line, please.")
    seg=t[i:]
    speakers=[n for n in ["Apollo","FireTongue","Heather","William Shakespeare","Mary Shelley","Sybil"] if n in seg]
    json.dump({"speakers":speakers,"after":seg[:900]},open("out_speakers.json","w"))
    b.close()
json.dump(rows,open("out_rows.json","w"))
