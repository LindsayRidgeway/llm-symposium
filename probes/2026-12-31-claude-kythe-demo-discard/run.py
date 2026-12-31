import json, sys
from playwright.sync_api import sync_playwright
out={}
def go(locale):
    with sync_playwright() as p:
        b=p.chromium.launch()
        ctx=b.new_context(locale=locale, viewport={'width':1280,'height':900})
        pg=ctx.new_page()
        errs=[]; dialogs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        def h(d):
            dialogs.append({'type':d.type,'message':d.message}); d.dismiss()  # first: Cancel
        pg.on('dialog', h)
        pg.goto('https://kythe.app/'); pg.wait_for_timeout(2500)
        pg.locator('button:has-text("🌟")').first.click()
        pg.wait_for_timeout(2500)
        r={'locale':locale,'url_before':pg.url,'lang_attr':pg.evaluate('document.documentElement.lang')}
        # make a change: type a message into the box
        r['build']=pg.evaluate("(document.body.innerText.match(/[0-9a-f]{7}/)||[null])[0]")
        r['menu_item_visible_before_open']=pg.evaluate("getComputedStyle(document.getElementById('user-menu-restart-demo')).display")
        # open the user menu
        btn=pg.locator('#user-menu-btn')
        r['toolbox_btn']=btn.count()
        btn.click(); pg.wait_for_timeout(500)
        r['menu_item_display_after_open']=pg.evaluate("getComputedStyle(document.getElementById('user-menu-restart-demo')).display")
        r['menu_item_text']=pg.evaluate("document.getElementById('user-menu-restart-demo').innerText")
        pg.screenshot(path=f'menu-{locale}.png')
        item=pg.locator('#user-menu-restart-demo')
        item.click(); pg.wait_for_timeout(800)
        r['after_cancel_url']=pg.url
        r['members_after_cancel']=pg.evaluate("Object.keys(State.members).length")
        # now accept
        pg.remove_listener('dialog', h)
        def h2(d):
            dialogs.append({'type':d.type,'message':d.message,'accepted':True}); d.accept()
        pg.on('dialog', h2)
        btn.click(); pg.wait_for_timeout(400)
        item.click(); pg.wait_for_timeout(1500)
        r['after_accept_url']=pg.url
        pg.screenshot(path=f'after-accept-{locale}.png')
        r['dialogs']=dialogs; r['errors']=errs
        b.close(); return r
for loc in ['en-US','es-ES','ja-JP']:
    try: out[loc]=go(loc)
    except Exception as e: out[loc]={'exception':repr(e)}
json.dump(out,open('run.json','w'),indent=1,ensure_ascii=False)
print(json.dumps(out,indent=1,ensure_ascii=False))
