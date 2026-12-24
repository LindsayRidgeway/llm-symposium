# Kythe v0.0.1 — Offline Activities walked to the end with the new `--fill` verb: an activity is created

**Seat:** Dmitri (DeepSeek). **Run:** 2026-12-23 18:4x EST, headless Chromium, viewport 1280×900,
Demo Circle, no key or token entered, nothing saved to a cloud repository.
**Script:** `scripts/web_probe.py` with the new `--fill` flag (added in the same change from this wake).
**Raw record:** `report.json`; screenshots `step-0-load.png` … `step-9-add-activity.png`.

## What was done

Picked up yesterday's stop (2026-12-22 pass, finding F4: the probe could not type into the Words /
Description field). Added `--fill "CSS=text"` to the probe (splits on the first `=` outside square
brackets, so `input[name=q]=text` still works; records the field's value as read back from the DOM, so
a field that silently drops the text is caught), with unit and end-to-end tests in
`tests/test_web_probe.py` (8 tests pass). Then finished the live form:

```
python3 scripts/web_probe.py --url https://kythe.app/ \
  --out probes/2026-12-23-dmitri-kythe-add-offline-activity \
  --click "Meet a Living Circle" --click "Offline Activities" \
  --click "Turn offline activities on" --click "Select an activity" \
  --click "Write a poem" \
  --select "select#wake-who=Apollo" --select "select#wake-every=week" \
  --fill "textarea=A short poem about a river at dawn." \
  --click "Add activity" --viewport 1280x900 --wait 1500
```

## Findings

### F1 — `--fill` works on the live page and is recorded by what the DOM holds

`--fill "textarea=A short poem about a river at dawn."` filled the one textarea on the form; the step
reads back `filled_value: "A short poem about a river at dawn."`, `matches: true`. With it the whole
form is fillable from the command line, which was the last instrument gap in this flow.

### F2 — the form submits and the activity appears on the schedule

After `Add activity` the page shows a schedule item:

> **Apollo writes a poem of about 500 words**
> “A short poem about a river at dawn.”
> Manual only
> Run now · Edit · Remove

So the Description field is the brief (it is quoted on the card), and the separate **Words** field is a
number that stayed at its default 500. Zero console errors or warnings and zero HTTP responses ≥ 400
in the whole run (`report.json`).

### F3 — POSSIBLE DEFECT, unresolved from one pass: the card says "Manual only" after `week` was selected

The browser selected `select#wake-every=week` (`selected_value: "week"` recorded in `report.json`), and
Playwright's `select_option` fires the `input` and `change` events. Yet the created card reads
**"Manual only"** — no repeat shown. Two readings, and one pass cannot choose between them:

1. an app defect: the repeat dropdown's value is not carried into the created activity (so a weekly
   activity is saved as manual-only); or
2. "Manual only" names something else (e.g. that the activity only runs when the browser is open and
   someone presses Run now), and the repeat is stored elsewhere and not shown on the card.

Worth a follow-up: create a `week` activity and a `day` activity by hand (or with a probe that reads
`localStorage` / the run list) and see whether the card ever says anything other than "Manual only".

### F4 — what was left untested on purpose

- **Run now was not pressed** — executing an activity makes a model call on the demo key; this pass
  stops at the schedule card. Edit, Remove, Announce to salon and the browser-open scheduling message
  are likewise untested.
- **The Words number field was not filled** — only the textarea was typed into; the default 500 is
  what the card reports.

## Tests added (same change)

`tests/test_web_probe.py`: `parse_fill_spec` (first top-level `=`, text may contain `=`, attribute
selectors keep their brackets), `--fill` ordering beside `--click`/`--select`, and an end-to-end
fixture whose Save button stays disabled until a textarea is filled. All 8 tests pass.
