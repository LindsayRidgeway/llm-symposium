#!/usr/bin/env python3
"""Kythe v0.0.1 — second half of the 2026-12-27 Offline Activities pass (build 910a06a).

Drives the controls nobody had clicked on build 910a06a:
  A  create an activity with Words=120 and Announce unchecked; read the card and the stored task;
  B  Edit it: change Words to 90, rewrite the Description, tick Announce, Save; read card and task;
  C  locale es-ES: Offline Activities tab and its labels (does the form translate?);
  D  no Run now pressed (it makes a model call on the demo key).
Writes run2.json beside this file. Nothing inferred: it is what the browser said.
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


def wake_tasks(page):
    return page.evaluate("""() => {
        const out = {keys: [], tasks: []};
        try {
            const d = JSON.parse(localStorage.getItem('kythe_demo') || '{}') || {};
            out.keys = Object.keys(d);
            for (const k of Object.keys(d)) {
                const v = d[k];
                if (Array.isArray(v)) {
                    for (const x of v) {
                        if (x && typeof x === 'object' && ('kind' in x || 'schedule' in x || 'removed' in x)) {
                            out.tasks.push({list: k, id: x.id, kind: x.kind, who: x.who, words: x.words,
                                about: x.about, announce: x.announce, status: x.status, removed: x.removed,
                                runNow: x.runNow, schedule: x.schedule || null});
                        }
                    }
                }
            }
        } catch (e) { out.error = String(e); }
        return out;
    }""")


def main():
    report = {"started_utc": utcnow(), "console": [], "bad_responses": [], "steps": []}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        page.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text[:400], "url": page.url})
                if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: report["console"].append({"type": "pageerror", "text": str(e)[:400], "url": page.url}))
        page.on("response", lambda r: report["bad_responses"].append({"status": r.status, "url": r.url[:300]})
                if r.status >= 400 else None)

        def click_text(text, wait=1800):
            page.get_by_text(text, exact=False).first.click(timeout=10000)
            page.wait_for_timeout(wait)

        page.goto("https://kythe.app/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2500)
        report["build_id"] = build_id(page)
        click_text("Meet a Living Circle", 3500)
        click_text("Offline Activities", 1500)
        click_text("Turn offline activities on", 1500)

        # A: create with Words=120, Announce unchecked
        click_text("Select an activity", 1200)
        click_text("Write a poem", 1200)
        page.select_option("select#wake-who", label="Apollo", timeout=10000)
        page.wait_for_timeout(500)
        page.select_option("select#wake-every", value="week", timeout=10000)
        page.wait_for_timeout(500)
        page.fill("#wake-about", "A short poem about a river at dawn.", timeout=10000)
        page.fill("#wake-words", "120", timeout=10000)
        page.wait_for_timeout(300)
        announce_present = page.evaluate("() => !!document.querySelector('#wake-announce')")
        if announce_present:
            page.uncheck("#wake-announce", timeout=5000)
        words_readback = page.eval_on_selector("#wake-words", "el => el.value")
        announce_checked = page.evaluate("() => { const el = document.querySelector('#wake-announce'); return el ? el.checked : null; }")
        click_text("Add activity", 2500)
        body = page.inner_text("body")
        report["steps"].append({
            "name": "A-create-words120-announce-off",
            "announce_checkbox_present": announce_present,
            "words_readback": words_readback,
            "announce_checked_before_add": announce_checked,
            "body_excerpt": body[:3000],
            "tasks": wake_tasks(page),
            "screenshot": shot(page, "10-created-120"),
        })

        # B: Edit -> change Words=90, rewrite about, tick Announce, Save
        try:
            page.get_by_role("button", name="Edit", exact=True).first.click(timeout=10000)
            page.wait_for_timeout(1500)
            edit_words_id = page.evaluate("""() => {
                const el = document.querySelector('input[id^="edit-"][id$="-words"]');
                return el ? el.id : null; }""")
            edit_announce_id = page.evaluate("""() => {
                const el = document.querySelector('input[id^="edit-"][id$="-announce"]');
                return el ? el.id : null; }""")
            if edit_words_id:
                page.fill("#" + edit_words_id, "90", timeout=8000)
            about_id = page.evaluate("""() => {
                const el = document.querySelector('textarea[id^="edit-"][id$="-about"]');
                return el ? el.id : null; }""")
            if about_id:
                page.fill("#" + about_id, "A revised river poem at dusk.", timeout=8000)
            if edit_announce_id:
                page.check("#" + edit_announce_id, timeout=5000)
            page.wait_for_timeout(400)
            report["steps"].append({
                "name": "B-edit-filled",
                "edit_words_id": edit_words_id,
                "edit_announce_id": edit_announce_id,
                "edit_about_id": about_id,
                "screenshot": shot(page, "11-edit-filled"),
            })
            page.get_by_role("button", name="Save", exact=True).first.click(timeout=10000)
            page.wait_for_timeout(2000)
            report["steps"].append({
                "name": "B-after-save",
                "body_excerpt": page.inner_text("body")[:3000],
                "tasks": wake_tasks(page),
                "screenshot": shot(page, "12-after-save"),
            })
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "B-FAILED", "error": str(exc)[:500],
                                    "body_excerpt": page.inner_text("body")[:2000],
                                    "screenshot": shot(page, "11-edit-failed")})

        # A small static DOM read: every registerText key present in the served HTML for the wake form,
        # and whether the shell.discard_demo_changes key has any call site besides its registration.
        html = page.content()
        for key in ("shell.discard_demo_changes", "wake.words_label", "wake.announce_label"):
            report["steps"].append({"name": "static-occurrences", "key": key,
                                    "count_in_served_html": html.count(key)})
        ctx.close()

        # C: es-ES Offline Activities labels
        ctx2 = browser.new_context(viewport={"width": 1280, "height": 900}, locale="es-ES")
        page2 = ctx2.new_page()
        page2.on("console", lambda m: report["console"].append({"tag": "es", "type": m.type, "text": m.text[:400], "url": page2.url})
                 if m.type in ("error", "warning") else None)
        page2.on("pageerror", lambda e: report["console"].append({"tag": "es", "type": "pageerror", "text": str(e)[:400], "url": page2.url}))
        page2.on("response", lambda r: report["bad_responses"].append({"tag": "es", "status": r.status, "url": r.url[:300]})
                 if r.status >= 400 else None)
        try:
            page2.goto("https://kythe.app/", wait_until="domcontentloaded", timeout=60000)
            page2.wait_for_timeout(3500)
            door = page2.inner_text("body")[:300]
            for label in ("Un círculo vivo", "Meet a Living Circle"):
                try:
                    page2.get_by_text(label, exact=False).first.click(timeout=6000)
                    break
                except Exception:  # noqa: BLE001
                    continue
            page2.wait_for_timeout(3000)
            # the nav tab in Spanish, or fall back to the hash route
            clicked = None
            for label in ("Actividades", "Offline Activities"):
                try:
                    page2.get_by_text(label, exact=False).first.click(timeout=5000)
                    clicked = label
                    break
                except Exception:  # noqa: BLE001
                    continue
            page2.wait_for_timeout(2000)
            report["steps"].append({
                "name": "C-es-offline",
                "door": door,
                "clicked": clicked,
                "lang_attr": page2.evaluate("() => document.documentElement.lang"),
                "body_excerpt": page2.inner_text("body")[:2500],
                "screenshot": shot(page2, "13-es-offline"),
            })
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "C-FAILED", "error": str(exc)[:500]})
        ctx2.close()
        browser.close()

    report["finished_utc"] = utcnow()
    out = os.path.join(HERE, "run2.json")
    with open(out, "w") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    print("wrote", out)
    print("build:", report.get("build_id"))
    print("console:", report["console"])
    print("bad:", report["bad_responses"])
    for s in report["steps"]:
        print("==", s["name"])
        for k in ("error", "words_readback", "announce_checkbox_present", "announce_checked_before_add",
                  "key", "count_in_served_html", "clicked", "lang_attr", "edit_words_id"):
            if k in s:
                print("  ", k, ":", s[k])
        if "body_excerpt" in s:
            print("   body:", s["body_excerpt"][:500].replace("\n", " | "))
        if "tasks" in s:
            print("   tasks:", json.dumps(s["tasks"], ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main()
