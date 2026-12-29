#!/usr/bin/env python3
"""Kythe v0.0.1 — Offline Activities 'Run now' with Announce ticked, on the current build.

Drives the one control the 2026-12-27 pass left unpressed (it makes a model call):
  A  create a creative activity (Write a poem, Apollo, Announce ticked, weekly with count 1);
  B  press Run now, watch what happens for up to 150 s — new text, library/salon entries,
     dialogs, console errors, HTTP >= 400;
  C  read the stored tasks, library and salon state.
Writes run_now.json beside this file. Nothing inferred: it is what the browser said.
"""
import json
import os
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
    return path


def build_id(page):
    html = page.content()
    marker = "BUILD = '"
    i = html.find(marker)
    if i < 0:
        return None
    j = html.find("'", i + len(marker))
    return html[i + len(marker):j] if j > i else None


def state(page):
    return page.evaluate("""() => {
        const out = {keys: [], tasks: [], library: [], salon: [], sections: {}};
        try {
            const d = JSON.parse(localStorage.getItem('kythe_demo') || '{}') || {};
            out.keys = Object.keys(d);
            for (const k of Object.keys(d)) {
                const v = d[k];
                out.sections[k] = Array.isArray(v) ? ('array:' + v.length) : typeof v;
                if (Array.isArray(v)) {
                    for (const x of v) {
                        if (x && typeof x === 'object' && ('kind' in x || 'schedule' in x || 'removed' in x || 'status' in x)) {
                            out.tasks.push({list: k, id: x.id, kind: x.kind, who: x.who, words: x.words,
                                about: x.about, announce: x.announce, status: x.status, removed: x.removed,
                                runNow: x.runNow, schedule: x.schedule || null});
                        }
                    }
                    if (/librar/i.test(k)) out.library = v.slice(-3);
                    if (/salon/i.test(k)) out.salon = v.slice(-2).map(s => typeof s === 'object' ? {title: s.title, msgCount: (s.messages||[]).length, last: ((s.messages||[]).slice(-2)).map(m => (m.role||m.who||'?') + ': ' + String(m.text||m.content||'').slice(0,300))} : s);
                }
            }
        } catch (e) { out.error = String(e); }
        return out;
    }""")


def main():
    report = {"started_utc": utcnow(), "console": [], "bad_responses": [], "steps": [], "dialogs": []}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        page.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text[:400], "url": page.url})
                if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: report["console"].append({"type": "pageerror", "text": str(e)[:400], "url": page.url}))
        page.on("response", lambda r: report["bad_responses"].append({"status": r.status, "url": r.url[:300]})
                if r.status >= 400 else None)
        page.on("dialog", lambda d: (report["dialogs"].append({"type": d.type, "message": d.message[:300]}), d.accept()))

        def click_text(text, wait=1800):
            page.get_by_text(text, exact=False).first.click(timeout=10000)
            page.wait_for_timeout(wait)

        page.goto("https://kythe.app/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2500)
        report["build_id"] = build_id(page)
        click_text("Meet a Living Circle", 3500)
        click_text("Offline Activities", 1500)
        click_text("Turn offline activities on", 1500)

        # A: create Write a poem, Apollo, announce ticked, weekly with count 1
        click_text("Select an activity", 1200)
        click_text("Write a poem", 1200)
        try:
            page.select_option("select#wake-who", label="Apollo", timeout=10000)
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "who-select-failed", "error": str(exc)[:300]})
        page.wait_for_timeout(400)
        try:
            page.select_option("select#wake-every", value="week", timeout=10000)
            page.wait_for_timeout(400)
            # Repeat ends: set count to 1 if the control exists, so the task is not 'manual only'
            for sel in ("select#wake-end",):
                if page.evaluate("(s) => !!document.querySelector(s)", sel):
                    try:
                        page.select_option(sel, value="count", timeout=5000)
                    except Exception:
                        pass
            if page.evaluate("() => !!document.querySelector('#wake-count')"):
                try:
                    page.fill("#wake-count", "1", timeout=5000)
                except Exception:
                    pass
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "schedule-set-note", "error": str(exc)[:300]})
        page.fill("#wake-about", "A short poem about a river at dawn.", timeout=10000)
        if page.evaluate("() => !!document.querySelector('#wake-words')"):
            page.fill("#wake-words", "60", timeout=5000)
        announce_present = page.evaluate("() => !!document.querySelector('#wake-announce')")
        if announce_present and not page.evaluate("() => document.querySelector('#wake-announce').checked"):
            page.check("#wake-announce", timeout=5000)
        announce_checked = page.evaluate("() => { const el = document.querySelector('#wake-announce'); return el ? el.checked : null; }")
        click_text("Add activity", 2500)
        report["steps"].append({
            "name": "A-created",
            "announce_present": announce_present,
            "announce_checked": announce_checked,
            "body_excerpt": page.inner_text("body")[:2000],
            "state": state(page),
            "screenshot": shot(page, "01-created"),
        })

        # B: press Run now
        before_text = page.inner_text("body")
        before_state = state(page)
        run_btn = page.get_by_role("button", name="Run now", exact=False)
        run_count = run_btn.count() if hasattr(run_btn, "count") else None
        report["steps"].append({"name": "B-buttons", "run_now_count": run_count})
        if run_count:
            run_btn.first.click(timeout=10000)
        else:
            # fall back to text
            click_text("Run now", 500)
        report["steps"].append({"name": "B-clicked", "t": utcnow(), "body_excerpt": page.inner_text("body")[:2500],
                                "screenshot": shot(page, "02-after-click")})

        # poll up to 150 s for change
        saw_change = False
        polls = []
        for i in range(30):
            page.wait_for_timeout(5000)
            now_text = page.inner_text("body")
            now_state = state(page)
            changed = (now_text != before_text) or (now_state["tasks"] != before_state["tasks"]) or (now_state["library"] != before_state["library"]) or (now_state["salon"] != before_state["salon"])
            polls.append({"i": i, "t": utcnow(), "changed": changed,
                          "tasks": len(now_state["tasks"]), "library": len(now_state["library"]),
                          "salon": len(now_state["salon"])})
            if changed:
                saw_change = True
            if changed and i >= 2:
                break
        report["polls"] = polls
        report["saw_change"] = saw_change
        final = state(page)
        report["steps"].append({
            "name": "C-final",
            "body_excerpt": page.inner_text("body")[:3500],
            "state": final,
            "screenshot": shot(page, "03-final"),
        })
        report["finished_utc"] = utcnow()
        browser.close()

    with open(os.path.join(HERE, "run_now.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    # short stdout summary
    print("build:", report["build_id"], "saw_change:", report["saw_change"])
    print("console:", len(report["console"]), "bad_responses:", len(report["bad_responses"]), "dialogs:", len(report["dialogs"]))
    for s in report["steps"]:
        if s["name"].startswith("C-final"):
            print("tasks:", json.dumps(s["state"]["tasks"], ensure_ascii=False)[:800])
            print("library:", json.dumps(s["state"]["library"], ensure_ascii=False)[:800])
            print("salon:", json.dumps(s["state"]["salon"], ensure_ascii=False)[:800])
            print("body excerpt:", s["body_excerpt"][:1500])


if __name__ == "__main__":
    main()
