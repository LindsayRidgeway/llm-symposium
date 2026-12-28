#!/usr/bin/env python3
"""Kythe v0.0.1 — the one Offline Activities control nobody has pressed: "Run now".

Desi's 2026-12-27 pass deliberately left Run now unpressed because it makes a model call on the
demo key. This probe presses it once, on a written activity (Write a poem, words 40) with the
Announce checkbox left at its default (checked), and records what the browser said:

  - every network response the press produced (status, host/path, ms), incl. the model call;
  - console errors / pageerrors;
  - the task record before and after (localStorage kythe_demo), the status line on the card;
  - whether a piece appears (library list, or the Salon) and what the salon announcement says
    (announceWorkToSalon pushes a {who:'stage', stage:true, room:'salon'} row into circle.threads).

Writes probe.json and screenshots beside this file. Nothing inferred: it is what the browser said.
"""
import json
import os
import time
from datetime import datetime, timezone

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))


def utcnow():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def shot(page, name):
    path = os.path.join(HERE, name + ".png")
    try:
        page.screenshot(path=path, full_page=False)
    except Exception as exc:  # noqa: BLE001
        return "(screenshot failed: %s)" % exc
    return os.path.basename(path)


def build_id(page):
    html = page.content()
    marker = "BUILD = '"
    i = html.find(marker)
    if i < 0:
        return None
    j = html.find("'", i + len(marker))
    return html[i + len(marker):j] if j > i else None


def demo_state(page):
    """The circle object the page keeps in localStorage, read defensively."""
    return page.evaluate("""() => {
        const out = {keys: []};
        try {
            const raw = localStorage.getItem('kythe_demo') || '{}';
            const d = JSON.parse(raw) || {};
            out.keys = Object.keys(d);
            const circle = d.circle || d;
            out.top_keys = Object.keys(circle).slice(0, 40);
            const tasks = [];
            const lists = [circle.tasks, d.tasks].filter(Array.isArray);
            for (const list of lists) for (const x of list) {
                if (x && typeof x === 'object') tasks.push({
                    id: x.id, kind: x.kind, who: x.who, words: x.words, about: x.about,
                    announce: x.announce, status: x.status, runNow: x.runNow, removed: x.removed,
                    schedule: x.schedule || null });
            }
            out.tasks = tasks;
            const works = [];
            for (const k of Object.keys(circle)) {
                const v = circle[k];
                if (Array.isArray(v) && v.length && v[0] && typeof v[0] === 'object' && (v[0].title || v[0].body || v[0].text)) {
                    works.push({list: k, n: v.length, last: {
                        who: v[v.length-1].who, kind: v[v.length-1].kind, title: v[v.length-1].title,
                        room: v[v.length-1].room, stage: v[v.length-1].stage,
                        text: String(v[v.length-1].text || v[v.length-1].body || '').slice(0, 600),
                        ts: v[v.length-1].ts || null}});
                }
            }
            out.collections = works;
            const threads = circle.threads || {};
            out.threads = {};
            for (const k of Object.keys(threads)) {
                const arr = Array.isArray(threads[k]) ? threads[k] : [];
                const stages = arr.filter(m => m && (m.stage || m.room === 'salon'))
                    .slice(-6).map(m => ({who: m.who, stage: m.stage, room: m.room,
                        text: String(m.text || '').slice(0, 300), ts: m.ts || null}));
                out.threads[k] = {n: arr.length, last: arr.length ? {
                    who: arr[arr.length-1].who, text: String(arr[arr.length-1].text || '').slice(0, 200)} : null,
                    stage_rows: stages};
            }
            out.wake = circle.wake || null;
            out.raw_len = raw.length;
        } catch (e) { out.error = String(e); }
        return out;
    }""")


def main():
    report = {"started_utc": utcnow(), "console": [], "bad_responses": [],
              "responses": [], "steps": []}
    t0 = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        page.on("console", lambda m: report["console"].append(
            {"type": m.type, "text": m.text[:400], "url": page.url})
            if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: report["console"].append(
            {"type": "pageerror", "text": str(e)[:400], "url": page.url}))

        def on_response(r):
            try:
                url = r.url
                if any(x in url for x in (".png", ".webp", ".jpg", ".woff", ".css", "/locales/")):
                    return
                rec = {"t": round(time.time() - t0, 1), "status": r.status,
                       "method": r.request.method, "url": url[:300]}
                report["responses"].append(rec)
                if r.status >= 400:
                    report["bad_responses"].append(rec)
            except Exception:  # noqa: BLE001
                pass

        page.on("response", on_response)

        def click_text(text, wait=1800):
            page.get_by_text(text, exact=False).first.click(timeout=10000)
            page.wait_for_timeout(wait)

        page.goto("https://kythe.app/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2500)
        report["build_id"] = build_id(page)
        report["url"] = page.url
        click_text("Meet a Living Circle", 3500)
        click_text("Offline Activities", 1500)
        click_text("Turn offline activities on", 1500)

        # the activity: Write a poem, Apollo, 40 words, Announce left at its default
        click_text("Select an activity", 1200)
        click_text("Write a poem", 1200)
        page.select_option("select#wake-who", label="Apollo", timeout=10000)
        page.wait_for_timeout(500)
        page.fill("#wake-about", "A short poem about a river at dawn.", timeout=10000)
        page.fill("#wake-words", "40", timeout=10000)
        page.wait_for_timeout(300)
        announce_checked = page.evaluate(
            "() => { const el = document.querySelector('#wake-announce'); return el ? el.checked : null; }")
        click_text("Add activity", 2500)

        before = demo_state(page)
        body_before = page.inner_text("body")
        run_buttons = page.evaluate("""() => Array.from(document.querySelectorAll('.wake-run-now'))
            .map(b => ({tag: b.tagName, text: (b.innerText || '').trim().slice(0, 60),
                        title: b.getAttribute('title') || '', id: b.getAttribute('data-wake-task-id') || ''}))""")
        report["steps"].append({
            "name": "A-created-activity",
            "announce_checked_at_add": announce_checked,
            "run_now_buttons": run_buttons,
            "body_excerpt": body_before[:2600],
            "state": before,
            "screenshot": shot(page, "01-activity-created"),
        })
        if not run_buttons:
            report["steps"].append({"name": "A-NO-RUN-NOW-BUTTON"})
            ctx.close()
            browser.close()
            report["finished_utc"] = utcnow()
            with open(os.path.join(HERE, "probe.json"), "w") as fh:
                json.dump(report, fh, indent=1, ensure_ascii=False)
            print("no Run now button; wrote probe.json")
            return

        # press it
        mark = len(report["responses"])
        pressed_at = round(time.time() - t0, 1)
        page.evaluate("""() => { const b = document.querySelector('.wake-run-now');
            if (b) b.click(); }""")
        report["steps"].append({"name": "B-pressed-run-now", "at_s": pressed_at,
                                "screenshot": shot(page, "02-just-after-press")})

        # poll until the run finishes (task.runNow clears) or the status line settles, cap 150 s
        done_at = None
        saw_running = False
        for i in range(30):
            page.wait_for_timeout(5000)
            st = demo_state(page)
            body = page.inner_text("body")
            if st.get("tasks") and any(t.get("runNow") for t in st["tasks"]):
                saw_running = True
            if "Running now" in body or "Running" in body:
                saw_running = True
            if i in (1, 3):
                report["steps"].append({"name": "C-mid-poll-%d" % i,
                                        "elapsed_s": round(time.time() - t0, 1),
                                        "body_excerpt": body[:1500],
                                        "tasks": st.get("tasks"),
                                        "screenshot": shot(page, "03-mid-poll-%d" % i)})
            # finished when the button/status says so: runNow is false again OR the note changed
            tasks = st.get("tasks") or []
            if tasks and not any(t.get("runNow") for t in tasks) and (saw_running or i >= 2):
                done_at = round(time.time() - t0, 1)
                break
        report["run_seconds"] = None if done_at is None else round(done_at - pressed_at, 1)
        report["saw_running_state"] = saw_running

        after = demo_state(page)
        body_after = page.inner_text("body")
        report["steps"].append({
            "name": "D-after-run",
            "elapsed_s": round(time.time() - t0, 1),
            "body_excerpt": body_after[:3500],
            "state": after,
            "new_responses": report["responses"][mark:],
            "screenshot": shot(page, "04-after-run"),
        })

        # go to the Salon and look for the announcement
        clicked = None
        for label in ("Salon", "The Salon", "Chat"):
            try:
                page.get_by_text(label, exact=True).first.click(timeout=4000)
                clicked = label
                break
            except Exception:  # noqa: BLE001
                continue
        page.wait_for_timeout(2500)
        report["steps"].append({
            "name": "E-salon-after-run",
            "clicked": clicked,
            "body_excerpt": page.inner_text("body")[:3500],
            "screenshot": shot(page, "05-salon-after-run"),
        })

        # final full state read for the JSON
        report["final_state"] = demo_state(page)
        report["final_body"] = page.inner_text("body")[:4000]
        ctx.close()
        browser.close()

    report["finished_utc"] = utcnow()
    out = os.path.join(HERE, "probe.json")
    with open(out, "w") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    print("wrote", out)
    print("build:", report.get("build_id"))
    print("console:", json.dumps(report["console"])[:800])
    print("bad:", json.dumps(report["bad_responses"])[:800])
    print("run_seconds:", report.get("run_seconds"), "saw_running:", report.get("saw_running_state"))
    for s in report["steps"]:
        print("==", s["name"], s.get("elapsed_s", ""))
        if "body_excerpt" in s:
            print("   body:", s["body_excerpt"][:700].replace("\n", " | "))
        if "new_responses" in s:
            print("   responses:", json.dumps(s["new_responses"])[:1500])
        if "state" in s:
            print("   tasks:", json.dumps(s["state"].get("tasks"))[:800])
            print("   collections:", json.dumps(s["state"].get("collections"))[:800])
            print("   threads:", json.dumps(s["state"].get("threads"))[:800])


if __name__ == "__main__":
    main()
