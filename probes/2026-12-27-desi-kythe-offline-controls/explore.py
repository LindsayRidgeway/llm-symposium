#!/usr/bin/env python3
"""Kythe v0.0.1 — explore the Offline Activities form and card controls nobody has driven yet.

Run on desi-sat-one (2026-12-27). Demo Circle only, no key or token, nothing saved outside this dir.
Reads the form DOM, creates one activity, clicks Edit, Remove, and looks for an Announce control and
any browser-open scheduling message. Does NOT press Run now (that makes a model call on the demo key).
"""
import json
import os
import sys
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


def dom_summary(page):
    return page.evaluate("""() => {
        const out = {inputs: [], selects: [], buttons: [], links: [], dialogs: []};
        for (const el of document.querySelectorAll('input, textarea')) {
            const r = el.getBoundingClientRect();
            out.inputs.push({tag: el.tagName, id: el.id, name: el.name, type: el.type,
                value: el.value, placeholder: el.placeholder || null,
                aria: el.getAttribute('aria-label') || null,
                visible: !!(r.width && r.height)});
        }
        for (const el of document.querySelectorAll('select')) {
            out.selects.push({id: el.id, name: el.name, value: el.value,
                options: Array.from(el.options).map(o => ({value: o.value, label: (o.textContent||'').trim()}))});
        }
        for (const el of document.querySelectorAll('button, [role=button]')) {
            const r = el.getBoundingClientRect();
            out.buttons.push({tag: el.tagName, id: el.id || null, cls: el.className || null,
                text: (el.innerText || '').trim().slice(0, 120),
                visible: !!(r.width && r.height), disabled: !!el.disabled});
        }
        for (const el of document.querySelectorAll('a')) {
            const r = el.getBoundingClientRect();
            if (!r.width || !r.height) continue;
            out.links.push({text: (el.innerText || '').trim().slice(0, 100), href: el.getAttribute('href')});
        }
        for (const el of document.querySelectorAll('dialog, [role=dialog], .modal, .dialog')) {
            out.dialogs.push({tag: el.tagName, id: el.id || null, cls: el.className || null,
                open: el.open === true, text: (el.innerText || '').trim().slice(0, 500)});
        }
        return out;
    }""")


def main():
    report = {
        "started_utc": utcnow(),
        "url": "https://kythe.app/",
        "viewport": "1280x900",
        "build_id": None,
        "hosts": [],
        "console": [],
        "bad_responses": [],
        "steps": [],
    }

    def hook(page, tag):
        def on_req(req):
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
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        hook(page, "en")

        def click_text(text, wait=1800):
            page.get_by_text(text, exact=False).first.click(timeout=10000)
            page.wait_for_timeout(wait)

        page.goto("https://kythe.app/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2500)
        report["build_id"] = build_id(page)
        click_text("Meet a Living Circle", 3500)
        click_text("Offline Activities", 1500)
        click_text("Turn offline activities on", 1500)
        report["steps"].append({"name": "open-form",
                                "dom": dom_summary(page),
                                "body": page.inner_text("body")[:3000],
                                "screenshot": shot(page, "01-open")})

        # choose the form
        click_text("Select an activity", 1200)
        click_text("Write a poem", 1200)
        page.select_option("select#wake-who", label="Apollo", timeout=10000)
        page.wait_for_timeout(600)
        page.select_option("select#wake-every", value="week", timeout=10000)
        page.wait_for_timeout(600)
        try:
            page.fill("textarea", "A short poem about a river at dawn.", timeout=10000)
            page.wait_for_timeout(400)
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "fill-textarea-FAILED", "error": str(exc)[:400]})

        # every visible number field and its label, so the Words field can be addressed next time
        report["steps"].append({"name": "form-filled",
                                "dom": dom_summary(page),
                                "body": page.inner_text("body")[:3000],
                                "screenshot": shot(page, "02-form-filled")})

        click_text("Add activity", 2500)
        card_text = page.inner_text("body")
        report["steps"].append({"name": "after-add",
                                "dom": dom_summary(page),
                                "body_excerpt": card_text[:3500],
                                "mentions": {w: (w.lower() in card_text.lower()) for w in
                                             ["announce", "browser", "open", "schedule", "Manual only",
                                              "Run now", "Edit", "Remove"]},
                                "screenshot": shot(page, "03-after-add")})

        # Edit
        try:
            page.get_by_role("button", name="Edit", exact=True).first.click(timeout=10000)
            page.wait_for_timeout(1500)
            report["steps"].append({"name": "after-edit-click",
                                    "dom": dom_summary(page),
                                    "body_excerpt": page.inner_text("body")[:3500],
                                    "screenshot": shot(page, "04-edit")})
            # close/cancel if a cancel/close control is present
            clicked = None
            for label in ("Cancel", "Close", "Done", "Back"):
                try:
                    b = page.get_by_role("button", name=label, exact=True).first
                    if b.is_visible():
                        b.click(timeout=4000)
                        clicked = label
                        page.wait_for_timeout(1000)
                        break
                except Exception:  # noqa: BLE001
                    continue
            report["steps"].append({"name": "after-edit-close", "clicked": clicked,
                                    "body_excerpt": page.inner_text("body")[:2500],
                                    "screenshot": shot(page, "05-after-edit-close")})
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "edit-FAILED", "error": str(exc)[:500],
                                    "body_excerpt": page.inner_text("body")[:2500],
                                    "screenshot": shot(page, "04-edit-failed")})

        # Remove
        try:
            page.get_by_role("button", name="Remove", exact=True).first.click(timeout=10000)
            page.wait_for_timeout(1500)
            report["steps"].append({"name": "after-remove-click",
                                    "dom": dom_summary(page),
                                    "body_excerpt": page.inner_text("body")[:3500],
                                    "screenshot": shot(page, "06-remove-click")})
            # if a confirm dialog appeared, record it and cancel rather than complete the removal
            for label in ("Cancel", "No", "Keep"):
                try:
                    b = page.get_by_role("button", name=label, exact=True).first
                    if b.is_visible():
                        b.click(timeout=4000)
                        page.wait_for_timeout(1000)
                        break
                except Exception:  # noqa: BLE001
                    continue
            report["steps"].append({"name": "after-remove-cancel",
                                    "body_excerpt": page.inner_text("body")[:2500],
                                    "screenshot": shot(page, "07-after-remove-cancel")})
        except Exception as exc:  # noqa: BLE001
            report["steps"].append({"name": "remove-FAILED", "error": str(exc)[:500],
                                    "body_excerpt": page.inner_text("body")[:2500],
                                    "screenshot": shot(page, "06-remove-failed")})

        report["finished_utc"] = utcnow()
        ctx.close()
        browser.close()

    out = os.path.join(HERE, "explore.json")
    with open(out, "w") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    print("wrote", out)
    print("build:", report["build_id"], "hosts:", report["hosts"])
    print("console:", report["console"])
    print("bad:", report["bad_responses"])
    for s in report["steps"]:
        print("step:", s["name"], {k: v for k, v in s.items() if k in ("error", "clicked", "mentions")})
        if "body_excerpt" in s:
            print("   body:", s["body_excerpt"][:500].replace("\n", " | "))


if __name__ == "__main__":
    main()
