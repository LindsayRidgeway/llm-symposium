#!/usr/bin/env python3
"""Kythe v0.0.1 — re-measure the open defects on the 2026-12-25 afternoon live build.

Why this exists. The consolidated register (`probes/kythe-defect-register.md`, 2026-12-25) lists
five defects OPEN and one UNRESOLVED with their last measurement on builds 292410f (12-24),
7695957 (12-22) or earlier. Since then kythe.app has moved through 081c162 (submit -> nominate ->
accept), 1ba91de (tour hooks), the 12-23 self-hosted fonts and today's golf passes (build f24514f
at the time of writing). None of the open defects has been looked at on that build.

This script looks at them in one headless Chromium session, Demo Circle only, no key or token
entered, nothing saved anywhere:

  A  every request host on load and through the Offline Activities flow (K-06: the "no outside
     tracking" promise vs third-party hosts; also whether the 12-23 self-hosted fonts closed it);
  B  Offline Activities: create a `week` activity the way the 12-23 pass did, then dump the
     schedule card's HTML and the app's localStorage records, to tell an app defect from a label
     (K-11: "Manual only" after `week` was selected);
  C  Tennis: choose both members, start, wait — the console and the >= 400 responses (K-09: the
     /portrait.js and /film/tennis/cast.json 404s; K-10: the THREE.js PCFSoftShadowMap warning);
  D  a second context with locale es-ES: the Inter-circle Magazine page's text (K-12: the six ids
     missing from all 29 locale tables — still missing is checked statically by curl too).

It writes report.json beside this file. Nothing is inferred: the report is what the browser said.
"""
import json
import os
import sys
import time
from datetime import datetime, timezone

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "scripts")))
try:
    from web_probe import find_chromium
except Exception:  # noqa: BLE001
    def find_chromium():
        return None

EXE = find_chromium()
VIEWPORT = {"width": 1280, "height": 900}


def utcnow():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_id(page):
    """The build id the served page carries (BUILD = 'xxxxxxx' in its own script)."""
    try:
        html = page.content()
    except Exception:  # noqa: BLE001
        return None
    marker = "BUILD = '"
    i = html.find(marker)
    if i < 0:
        return None
    j = html.find("'", i + len(marker))
    return html[i + len(marker):j] if j > i else None


def shot(page, name):
    path = os.path.join(HERE, name + ".png")
    try:
        page.screenshot(path=path, full_page=False)
    except Exception as exc:  # noqa: BLE001
        return "(screenshot failed: %s)" % exc
    return path


def main():
    report = {
        "url": "https://kythe.app/",
        "viewport": "1280x900",
        "started_utc": utcnow(),
        "chromium": EXE or "playwright-default",
        "build_id_on_load": None,
        "hosts": [],
        "requests": [],
        "console": [],
        "bad_responses": [],
        "steps": [],
    }

    def hook(page, tag):
        def on_req(req):
            report["requests"].append({"tag": tag, "url": req.url[:300]})
            try:
                host = req.url.split("/")[2]
            except IndexError:
                host = ""
            if host and host not in report["hosts"]:
                report["hosts"].append(host)
        page.on("request", on_req)
        page.on("console", lambda m: report["console"].append(
            {"tag": tag, "type": m.type, "text": m.text[:400], "url": page.url})
            if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: report["console"].append(
            {"tag": tag, "type": "pageerror", "text": str(e)[:400], "url": page.url}))
        page.on("response", lambda r: report["bad_responses"].append(
            {"tag": tag, "status": r.status, "url": r.url[:300]}) if r.status >= 400 else None)

    with sync_playwright() as p:
        launch = {"headless": True}
        if EXE:
            launch["executable_path"] = EXE
        browser = p.chromium.launch(**launch)

        # ---------- context 1: English, the demo circle ----------
        ctx = browser.new_context(viewport=VIEWPORT)
        page = ctx.new_page()
        hook(page, "en")
        page.goto("https://kythe.app/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(3000)
        report["build_id_on_load"] = build_id(page)
        home_text = page.inner_text("body")
        report["steps"].append({
            "name": "A1-load",
            "url": page.url,
            "build_id": report["build_id_on_load"],
            "hosts_so_far": list(report["hosts"]),
            "promise_line_present": "no outside tracking" in home_text,
            "fonts_googleapis_in_dom": bool(page.query_selector("link[href*='fonts.googleapis']")),
            "screenshot": shot(page, "a1-load"),
        })

        def click_text(text, wait=2500):
            page.get_by_text(text, exact=False).first.click(timeout=10000)
            page.wait_for_timeout(wait)

        try:
            click_text("Meet a Living Circle", 4000)
            click_text("Offline Activities", 2000)
            click_text("Turn offline activities on", 2000)
            click_text("Select an activity", 1500)
            click_text("Write a poem", 1500)
            page.select_option("select#wake-who", label="Apollo", timeout=10000)
            page.wait_for_timeout(800)
            week_options = page.eval_on_selector(
                "select#wake-every",
                "el => Array.from(el.options).map(o => ({value: o.value, label: (o.textContent||'').trim()}))")
            page.select_option("select#wake-every", value="week", timeout=10000)
            page.wait_for_timeout(800)
            selected_after = page.eval_on_selector("select#wake-every", "el => el.value")
            page.fill("textarea", "A short poem about a river at dawn.", timeout=10000)
            page.wait_for_timeout(500)
            click_text("Add activity", 2500)
            cards = page.evaluate("""() => {
                const out = [];
                for (const el of document.querySelectorAll('.wake-card, .wake-item, [data-wake-id], #wake-list *')) {
                    const t = (el.innerText || '').trim();
                    if (t && t.length < 400 && el.children.length <= 8 && /Apollo|poem|Manual|week/i.test(t)) {
                        out.push({tag: el.tagName, cls: el.className || null, id: el.id || null, text: t.slice(0, 300), html: (el.outerHTML || '').slice(0, 1200)});
                    }
                }
                return out.slice(0, 25);
            }""")
            ls = page.evaluate("""() => {
                const out = {};
                for (let i = 0; i < localStorage.length; i++) {
                    const k = localStorage.key(i);
                    let v = localStorage.getItem(k);
                    out[k] = (v || '').slice(0, 4000);
                }
                return out;
            }""")
            report["steps"].append({
                "name": "B-offline-activity-week",
                "url": page.url,
                "week_options": week_options,
                "wake_every_selected": selected_after,
                "schedule_cards": cards,
                "localStorage_keys": sorted(ls.keys()),
                "localStorage": ls,
                "body_text_excerpt": page.inner_text("body")[:2500],
                "screenshot": shot(page, "b-week-activity"),
            })
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "B-FAILED", "error": str(exc)[:500],
                                    "screenshot": shot(page, "b-failed")})

        # ---------- C: tennis match ----------
        try:
            page.goto("https://kythe.app/#/play/tennis", wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(4000)
            report["console"].append({"tag": "tennis", "type": "note", "text": "entered /#/play/tennis",
                                      "url": page.url})
            sel = page.evaluate("""() => Array.from(document.querySelectorAll('select')).map(s => ({
                id: s.id, value: s.value, options: Array.from(s.options).map(o => o.value)}))""")
            page.select_option("select >> nth=0", label="Apollo", timeout=10000)
            page.wait_for_timeout(600)
            page.select_option("select >> nth=1", label="FireTongue", timeout=10000)
            page.wait_for_timeout(1200)
            start_state = page.evaluate("""() => {
                const b = Array.from(document.querySelectorAll('button')).find(x => (x.innerText||'').trim() === 'Start');
                return b ? {disabled: b.disabled, text: b.innerText.trim()} : null;
            }""")
            page.get_by_role("button", name="Start", exact=True).first.click(timeout=10000)
            page.wait_for_timeout(15000)
            report["steps"].append({
                "name": "C-tennis",
                "url": page.url,
                "selects_before": sel,
                "start_button": start_state,
                "body_text_excerpt": page.inner_text("body")[:2500],
                "bad_responses_so_far": list(report["bad_responses"]),
                "console_so_far": list(report["console"]),
                "screenshot": shot(page, "c-tennis"),
            })
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "C-FAILED", "error": str(exc)[:500],
                                    "screenshot": shot(page, "c-failed")})
        ctx.close()

        # ---------- D: locale es-ES, intermag ----------
        ctx2 = browser.new_context(viewport=VIEWPORT, locale="es-ES")
        page2 = ctx2.new_page()
        hook(page2, "es")
        try:
            page2.goto("https://kythe.app/", wait_until="domcontentloaded", timeout=60000)
            page2.wait_for_timeout(3500)
            door = page2.inner_text("body")[:400]
            try:
                page2.get_by_text("Un círculo vivo", exact=False).first.click(timeout=8000)
            except Exception:  # noqa: BLE001
                page2.get_by_text("Meet a Living Circle", exact=False).first.click(timeout=8000)
            page2.wait_for_timeout(3000)
            page2.goto("https://kythe.app/#/intermag", wait_until="domcontentloaded", timeout=60000)
            page2.wait_for_timeout(2500)
            intermag = page2.inner_text("body")
            leaks = [s for s in ["Nominated work from across the circles", "Note: Unlike the Kythe",
                                 "The periodical's name", "The issue's tag line",
                                 "Do you really want to discard"] if s in intermag]
            report["steps"].append({
                "name": "D-locale-es-intermag",
                "door_text": door[:200],
                "lang_attr": page2.evaluate("() => document.documentElement.lang"),
                "intermag_english_leaks": leaks,
                "intermag_text_excerpt": intermag[:1500],
                "screenshot": shot(page2, "d-es-intermag"),
            })
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "D-FAILED", "error": str(exc)[:500]})
        ctx2.close()

        report["finished_utc"] = utcnow()
        browser.close()

    report["hosts_all"] = sorted(set(report["hosts"]))
    out = os.path.join(HERE, "report.json")
    with open(out, "w") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    print("wrote", out)
    print("build:", report["build_id_on_load"])
    print("hosts:", report["hosts_all"])
    print("console:", len(report["console"]), "bad:", len(report["bad_responses"]))
    for s in report["steps"]:
        print(" step:", s["name"], {k: v for k, v in s.items() if k in ("error", "hosts_so_far", "intermag_english_leaks", "promise_line_present")})


if __name__ == "__main__":
    main()
