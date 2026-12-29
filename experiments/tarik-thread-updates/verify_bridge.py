"""Offline browser integration fixture, independent of Long Thread's private UI."""
import base64
import shutil
import tempfile
import unittest
from io import BytesIO
from pathlib import Path

from PIL import Image

from bridge import Thread, check_wire, prompt

VISION = "openai/gpt-4.1-mini"
TEXT = "deepseek/deepseek-v4-pro"
buf = BytesIO()
Image.new("RGB", (13, 7), "navy").save(buf, "PNG")
PNG = buf.getvalue()
B64 = base64.b64encode(PNG).decode()

# A test driver, not another chat service. No network endpoints.
PAGE = """
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{font:16px system-ui;background:#f8f5ef;color:#143632;margin:16px}
label{display:block;margin:6px 0}
input,button,select{font:inherit;padding:8px;max-width:100%;box-sizing:border-box}
button{background:#174f4e;color:white;border:0;border-radius:6px;min-height:44px}
article{background:white;margin:8px 0;padding:10px;overflow-wrap:anywhere}
</style>
<h2>Thread · offline test</h2>
<label>Amigo <select id="amigo"><option>Tarik</option><option>Desi</option></select></label>
<label>Service <select id="service"><option>openai</option><option>deepseek</option></select></label>
<label>Model <select id="model"></select></label>
<label>Message <input id="body"></label>
<label>Attach image <input type="file" accept="image/png" id="file"></label>
<button id="send">Send</button> <button id="stop">Stop updates</button>
<p role="status"></p>
<label>Audit search <input id="term"></label>
<aside></aside><main></main>
<script>
const el=id=>document.getElementById(id);
function choose(){
 const m=el('service').value==='openai'?'gpt-4.1-mini':'deepseek-v4-pro';
 el('model').replaceChildren(new Option(m,m));
}
choose(); el('service').onchange=choose;
let latest=0;
async function refresh(){
 const request=++latest;
 const [summary,rows]=await historyRows(el('term').value);
 if(request!==latest) return;
 document.querySelector('aside').textContent=summary;
 document.querySelector('main').replaceChildren(...rows.map(([n,who,model,text,png])=>{
   const line=document.createElement('article');
   line.textContent=n+' · '+who+' · '+text+(png?' [PNG]':'');
   return line;
 }));
}
el('send').onclick=async()=>{
 const file=el('file').files[0];
 let image=null;
 if(file){
   const bytes=new Uint8Array(await file.arrayBuffer());
   let raw=''; for(const byte of bytes) raw+=String.fromCharCode(byte);
   image=btoa(raw);
 }
 const result=await submitFixture(el('amigo').value,
   el('service').value+'/'+el('model').value,el('body').value,image);
 document.querySelector('[role=status]').textContent=result;
 if(result==='Accepted'){el('body').value=''; el('file').value='';}
 await refresh();
};
el('stop').onclick=async()=>{await stopFixture();await refresh()};
el('term').oninput=refresh;
setInterval(refresh,300); refresh();
</script>
"""


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "fixture.db"
        self.thread = Thread(self.path, "fixture-owner", "original")

    def test_fail_closed(self):
        for acp, runner in [(False, True), (True, False), (True, None)]:
            with self.assertRaises(ValueError):
                prompt("original", "x", B64, VISION, acp_image=acp, runner_vision=runner)
        for model, data in [(TEXT, B64), ("unknown", B64), (VISION, "AAAA")]:
            with self.assertRaises(ValueError):
                self.thread.send("1", "Tarik", model, "note", data)
        self.assertEqual(self.thread.search(), [])
        for content in [[], [{"type": "input_text", "text": "[image omitted]"}],
                        [{"type": "input_image", "image_url": "data:image/png;base64,AAAA"}]]:
            with self.assertRaises(ValueError):
                check_wire({"model": "gpt-4.1-mini", "input": [{"role": "user", "content": content}]}, VISION, B64)

    def test_grant_is_immutable(self):
        args = ("text-only", "Desi", TEXT, "no activity")
        self.thread.send(*args)
        with self.assertRaisesRegex(ValueError, "permission"):
            self.thread.send(*args, start=0)
        self.thread.tick(500)
        self.assertEqual(len(self.thread.search()), 2)

    def test_replay(self):
        args = ("a", "Tarik", VISION, "caption", B64)
        self.thread.send(*args, start=0)
        self.thread.tick(3)
        for owner, session in [("other", "original"), ("fixture-owner", "copy")]:
            with self.assertRaises(PermissionError):
                Thread(self.path, owner, session)
        again = Thread(self.path, "fixture-owner", "original")
        again.send(*args, start=4)
        again.tick(6)
        again.tick(6)
        self.assertEqual(len(again.search()), 4)
        with self.assertRaises(ValueError):
            again.send("a", "Tarik", VISION, "changed", B64)
        again.stop("a")
        again.send(*args, start=0)
        again.tick(100)
        self.assertEqual(len(again.search()), 5)

    def test_mobile(self):
        from playwright.sync_api import sync_playwright, expect

        packets = []

        def submit(who, model, body, image):
            try:
                packets.append(self.thread.send(str(len(packets)), who, model, body, image,
                                                start=0 if not packets else None))
            except ValueError as exc:
                return str(exc)
            return "Accepted"

        def display(term):
            if term:
                return "Audit results", self.thread.search(term)
            summary, rows = self.thread.context()
            return summary, [(seq, author, None, body, png) for seq, author, body, png in rows]

        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page(viewport={"width": 375, "height": 740})
            page.route("**/*", lambda route: route.abort())
            page.expose_function("submitFixture", submit)
            page.expose_function("historyRows", display)
            page.expose_function("stopFixture", lambda: self.thread.stop("0"))
            page.set_content(PAGE)
            upload = {"name": "sample.png", "mimeType": "image/png", "buffer": PNG}
            page.locator("#file").set_input_files(upload)
            page.locator("#body").fill("archived lighthouse")
            page.locator("#service").select_option("deepseek")
            page.locator("#send").click()
            expect(page.get_by_role("status")).to_contain_text("cannot receive")
            self.assertFalse(packets)
            page.locator("#service").select_option("openai")
            page.locator("#send").click()
            rows = page.locator("article")
            expect(rows).to_have_count(2)
            self.thread.tick(3)
            expect(rows).to_have_count(3)
            page.locator("#amigo").select_option("Desi")
            page.locator("#file").set_input_files(upload)
            page.locator("#send").click()
            expect(rows.last).to_contain_text("5 · Desi")
            expect(page.locator("aside")).to_contain_text("1 archived")
            self.assertEqual([len(p["prompt"]) for p in packets], [2, 1])
            for packet in packets:
                self.assertEqual(base64.b64decode(packet["prompt"][-1]["data"]), PNG)
            page.close()
            self.thread = Thread(self.path, "fixture-owner", "original")
            self.thread.tick(9)
            self.thread.tick(9)
            # Fresh tab with no human prompt. Only the trusted test host supplies identity.
            page = browser.new_page(viewport={"width": 375, "height": 740})
            page.route("**/*", lambda route: route.abort())
            page.expose_function("submitFixture", submit)
            page.expose_function("historyRows", display)
            page.expose_function("stopFixture", lambda: self.thread.stop("0"))
            page.set_content(PAGE)
            rows = page.locator("article")
            expect(rows).to_have_count(4)
            expect(page.locator("aside")).to_contain_text("3 archived")
            expect(rows.last).to_contain_text("Tarik · Simulated · Checks passed")
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            page.locator("#stop").click()
            expect(rows.last).to_contain_text("Updates stopped")
            expect(page.locator("aside")).to_contain_text("4 archived")
            self.thread.tick(30)
            summary, recent = self.thread.context()
            self.assertIn("4 archived", summary)
            self.assertNotIn("lighthouse", str(recent))
            page.locator("#term").fill("LIGHTHOUSE")
            expect(rows).to_have_count(1)
            expect(rows.first).to_contain_text("archived lighthouse [PNG]")
            self.assertEqual(len(self.thread.search()), 8)
            page.locator("#term").fill("")
            page.locator("#service").select_option("deepseek")
            page.locator("#body").fill("continuing here")
            page.locator("#send").click()
            expect(rows.last).to_contain_text("10 · Tarik")
            expect(page.locator("aside")).to_contain_text("6 archived")
            expect(rows.last).to_contain_text("text received")
            self.assertEqual({p["sessionId"] for p in packets}, {"original"})
            browser.close()


if __name__ == "__main__":
    unittest.main()
