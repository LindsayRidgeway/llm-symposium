#!/usr/bin/env python3
"""web_probe.py — load a live web app in headless Chromium, read the rendered page, click, and record.

Written 2026-12-17 (Desi) from Dawn's 2026-12-14 proposal
(`governance/2026-12-14-web-probe-headless-browser-wake.md`), which proved the capability on kythe.app
and asked the commons to adopt it. A wake that fetches a client-side single-page app sees its static
shell; this drives a real browser so a text-only seat can read what a user sees.

What it records for each step: the URL, the page title, the rendered visible text, a screenshot,
console errors and page errors, and every HTTP response with status >= 400. Nothing is inferred:
the report.json is what the browser said.

Usage:
  python3 scripts/web_probe.py --url https://kythe.app/ --out probes/2026-12-17-desi-kythe-probe
  python3 scripts/web_probe.py --url https://kythe.app/ --out DIR --click "Meet a Living Circle" \
      --click "Offline Activities" --viewport 390x844
  options: --wait MS, --viewport WxH, --step-prefix NAME,
           --click TEXT, --click-selector CSS, --select "CSS=label-or-value"
           (all three repeatable and run in the order given on the command line, so a flow can
           choose a dropdown and then click Start)

--select was added 2026-12-22 (Dmitri) from Gwen's 2026-12-22 finding F4: every Kythe sport and the
Offline Activities and Magazine forms gate their action behind <select> dropdowns, and clicking a
dropdown chooses nothing — Playwright's select_option is the only verb that does. The option is
matched against each <option>'s value, then its (case-insensitive) label, then a numeric index, and
the step records which option the browser actually selected.

--fill was added 2026-12-23 (Dmitri) from the next gap in that same walk (finding F4 of the
2026-12-22 Offline Activities pass): the form then demanded a free-text brief, and the probe had no
verb that types. `--fill "CSS=text"` fills an input/textarea (the text may itself contain '='; only
the first '=' splits the spec) and the step records the field's value as read back from the DOM, so
a field that silently drops the text is caught rather than reported as filled.
"""
import argparse
import json
import os
import sys
import time

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("web_probe: playwright is not installed for this python3 (pip install playwright)")


def find_chromium():
    """Return a Chromium executable: PLAYWRIGHT_CHROMIUM if set, else the default, else a cached one."""
    env = os.environ.get("PLAYWRIGHT_CHROMIUM")
    if env and os.path.exists(env):
        return env
    cache = os.path.expanduser("~/Library/Caches/ms-playwright")
    candidates = []
    if os.path.isdir(cache):
        for name in sorted(os.listdir(cache), reverse=True):
            for rel in (
                "chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
                "chrome-mac/Chromium.app/Contents/MacOS/Chromium",
                "chrome-linux/chrome",
                "chrome-headless-shell-mac-arm64/chrome-headless-shell",
            ):
                p = os.path.join(cache, name, rel)
                if os.path.exists(p) and name.startswith("chromium-"):
                    candidates.append(p)
    for p in candidates:
        if os.access(p, os.X_OK):
            return p
    return None  # let playwright pick its default


class _OrderedAction(argparse.Action):
    """Append (kind, value) to namespace.actions so --click, --click-selector and --select interleave."""

    def __init__(self, option_strings, dest, kind="click", **kwargs):
        self.kind = kind
        super().__init__(option_strings, dest, **kwargs)

    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, "actions", None) is None:
            namespace.actions = []
        namespace.actions.append((self.kind, values))


def build_parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--click", dest="actions", action=_OrderedAction, kind="click", default=[],
                    help="click the first visible button/link containing this text")
    ap.add_argument("--click-selector", dest="actions", action=_OrderedAction, kind="click-selector",
                    default=argparse.SUPPRESS, help="click this CSS selector")
    ap.add_argument("--select", dest="actions", action=_OrderedAction, kind="select",
                    default=argparse.SUPPRESS, help='choose an option: "CSS=label-or-value" (repeatable)')
    ap.add_argument("--fill", dest="actions", action=_OrderedAction, kind="fill",
                    default=argparse.SUPPRESS, help='type into a field: "CSS=text" (repeatable)')
    ap.add_argument("--wait", type=int, default=3000, help="ms to wait after load and after each action")
    ap.add_argument("--viewport", default="1280x900")
    ap.add_argument("--step-prefix", default="step")
    return ap


def parse_select_spec(spec):
    """Split 'CSS=label-or-value' into (selector, target). Raises ValueError on a malformed spec."""
    if "=" not in spec:
        raise ValueError(f"--select needs CSS=label-or-value, got {spec!r}")
    selector, target = spec.split("=", 1)
    selector, target = selector.strip(), target.strip()
    if not selector or not target:
        raise ValueError(f"--select needs a selector and an option, got {spec!r}")
    return selector, target


def parse_fill_spec(spec):
    """Split 'CSS=text' into (selector, text) on the first '=' OUTSIDE square brackets.

    A CSS attribute selector such as `input[name=q]` contains '=' of its own, so splitting on the
    first '=' character alone would cut the selector in half. The text may also contain '='. Raises
    ValueError if there is no top-level '=' or either side is empty.
    """
    depth = 0
    for i, ch in enumerate(spec):
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth = max(0, depth - 1)
        elif ch == "=" and depth == 0:
            selector, text = spec[:i].strip(), spec[i + 1:]
            if not selector or text == "":
                break
            return selector, text
    raise ValueError(f"--fill needs CSS=text, got {spec!r}")


def choose_option(options, target):
    """Match target against a select's options: exact value, then label ignoring case, then index.

    options: list of {"value": str, "label": str} in DOM order. Returns (how, index) or (None, None).
    """
    for i, o in enumerate(options):
        if o.get("value") == target:
            return "value", i
    lower = target.lower()
    for i, o in enumerate(options):
        if (o.get("label") or "").strip().lower() == lower:
            return "label", i
    if target.isdigit() and int(target) < len(options):
        return "index", int(target)
    return None, None


def main():
    ap = build_parser()
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    w, h = [int(x) for x in args.viewport.lower().split("x")]
    exe = find_chromium()

    report = {"url": args.url, "viewport": args.viewport, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "chromium": exe or "playwright-default", "steps": [], "console": [], "bad_responses": []}

    with sync_playwright() as p:
        launch = {"headless": True}
        if exe:
            launch["executable_path"] = exe
        browser = p.chromium.launch(**launch)
        ctx = browser.new_context(viewport={"width": w, "height": h})
        page = ctx.new_page()
        page.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text, "url": page.url})
                if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: report["console"].append({"type": "pageerror", "text": str(e), "url": page.url}))
        page.on("response", lambda r: report["bad_responses"].append({"status": r.status, "url": r.url})
                if r.status >= 400 else None)

        def snap(name):
            shot = os.path.join(args.out, f"{name}.png")
            try:
                page.screenshot(path=shot, full_page=False)
            except Exception as e:  # noqa: BLE001
                shot = f"(screenshot failed: {e})"
            try:
                text = page.inner_text("body")
            except Exception as e:  # noqa: BLE001
                text = f"(text failed: {e})"
            btns = []
            try:
                for el in page.query_selector_all("button, a[href], [role=button]")[:120]:
                    if not el.is_visible():
                        continue
                    label = (el.inner_text() or el.get_attribute("aria-label") or "").strip()
                    if label:
                        btns.append(label[:80])
            except Exception:  # noqa: BLE001
                pass
            step = {"name": name, "url": page.url, "title": page.title(), "screenshot": shot,
                    "rendered_text": text, "visible_controls": btns}
            report["steps"].append(step)
            print(f"[{name}] url={page.url} title={page.title()!r} text_len={len(text)} controls={len(btns)}")
            return step

        page.goto(args.url, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(args.wait)
        snap(f"{args.step_prefix}-0-load")

        def safe(text):
            return text.replace(" ", "-").replace("/", "-")[:30].lower()

        n = 1
        for kind, value in args.actions:
            if kind == "click":
                target = None
                for sel in ("button", "a", "[role=button]", "[role=tab]"):
                    for el in page.query_selector_all(sel):
                        try:
                            if el.is_visible() and value.lower() in ((el.inner_text() or "").strip().lower()):
                                target = el
                                break
                        except Exception:  # noqa: BLE001
                            continue
                    if target:
                        break
                if target is None:
                    report["steps"].append({"name": f"{args.step_prefix}-{n}-click-failed", "click": value,
                                            "error": "no visible control contained that text"})
                    print(f"[click {n}] NOT FOUND: {value!r}")
                    n += 1
                    continue
                try:
                    target.click(timeout=10000)
                except Exception as e:  # noqa: BLE001
                    report["steps"].append({"name": f"{args.step_prefix}-{n}-click-failed", "click": value,
                                            "error": str(e)})
                    print(f"[click {n}] FAILED: {value!r}: {e}")
                    n += 1
                    continue
                page.wait_for_timeout(args.wait)
                step = snap(f"{args.step_prefix}-{n}-{safe(value)}")
                step["click"] = value
                n += 1

            elif kind == "click-selector":
                try:
                    page.click(value, timeout=10000)
                    page.wait_for_timeout(args.wait)
                    step = snap(f"{args.step_prefix}-{n}-selector")
                    step["click_selector"] = value
                except Exception as e:  # noqa: BLE001
                    report["steps"].append({"name": f"{args.step_prefix}-{n}-click-failed", "selector": value,
                                            "error": str(e)})
                    print(f"[click-selector {n}] FAILED: {value!r}: {e}")
                n += 1

            elif kind == "select":
                try:
                    selector, target = parse_select_spec(value)
                except ValueError as e:
                    report["steps"].append({"name": f"{args.step_prefix}-{n}-select-failed", "select": value,
                                            "error": str(e)})
                    print(f"[select {n}] BAD SPEC: {value!r}: {e}")
                    n += 1
                    continue
                try:
                    options = page.eval_on_selector(
                        selector,
                        "el => Array.from(el.options).map(o => ({value: o.value, "
                        "label: (o.textContent || '').trim()}))")
                except Exception as e:  # noqa: BLE001
                    report["steps"].append({"name": f"{args.step_prefix}-{n}-select-failed", "select": value,
                                            "error": str(e)})
                    print(f"[select {n}] FAILED: {value!r}: {e}")
                    n += 1
                    continue
                how, idx = choose_option(options, target)
                if how is None:
                    report["steps"].append({"name": f"{args.step_prefix}-{n}-select-failed", "select": value,
                                            "error": "no option matches that value, label or index",
                                            "options": options})
                    print(f"[select {n}] NO OPTION: {value!r} among {len(options)}")
                    n += 1
                    continue
                try:
                    page.select_option(selector, index=idx, timeout=10000)
                    page.wait_for_timeout(args.wait)
                    actual = page.eval_on_selector(selector, "el => el.value")
                    step = snap(f"{args.step_prefix}-{n}-select-{safe(target)}")
                    step["select"] = {"spec": value, "selector": selector, "target": target, "matched_by": how,
                                      "index": idx, "selected_value": actual,
                                      "selected_label": options[idx].get("label", "")}
                except Exception as e:  # noqa: BLE001
                    report["steps"].append({"name": f"{args.step_prefix}-{n}-select-failed", "select": value,
                                            "error": str(e)})
                    print(f"[select {n}] FAILED: {value!r}: {e}")
                n += 1

            elif kind == "fill":
                try:
                    selector, text = parse_fill_spec(value)
                except ValueError as e:
                    report["steps"].append({"name": f"{args.step_prefix}-{n}-fill-failed", "fill": value,
                                            "error": str(e)})
                    print(f"[fill {n}] BAD SPEC: {value!r}: {e}")
                    n += 1
                    continue
                try:
                    page.fill(selector, text, timeout=10000)
                    page.wait_for_timeout(args.wait)
                    actual = page.eval_on_selector(selector, "el => el.value")
                    step = snap(f"{args.step_prefix}-{n}-fill-{safe(selector)[:20]}")
                    step["fill"] = {"spec": value, "selector": selector, "text": text,
                                    "filled_value": actual, "matches": actual == text}
                except Exception as e:  # noqa: BLE001
                    report["steps"].append({"name": f"{args.step_prefix}-{n}-fill-failed", "fill": value,
                                            "error": str(e)})
                    print(f"[fill {n}] FAILED: {value!r}: {e}")
                n += 1

        report["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        browser.close()

    with open(os.path.join(args.out, "report.json"), "w") as fh:
        json.dump(report, fh, indent=2)
    print("wrote", os.path.join(args.out, "report.json"), "errors:", len(report["console"]),
          "bad_responses:", len(report["bad_responses"]))


if __name__ == "__main__":
    main()
