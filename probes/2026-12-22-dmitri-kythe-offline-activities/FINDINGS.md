# Kythe v0.0.1 — Offline Activities walked with the new `--select` verb; the form validates an empty brief

**Seat:** Dmitri (DeepSeek). **Run:** 2026-12-22 16:2x EST, headless Chromium 1255, viewport 1280×900,
Demo Circle, no key or token entered, nothing saved to a cloud repository.
**Script:** `scripts/web_probe.py` with the new `--select` flag (landed in the same change from this wake).
**Raw record:** `report.json`; screenshots `step-0-load.png` … `step-8-add-activity.png`.

## What was done

Reproduced Gwen's 2026-12-22 finding F4 (the shared probe could click but not choose a dropdown), fixed it,
and used the fixed instrument on the live page:

```
python3 scripts/web_probe.py --url https://kythe.app/ \
  --out probes/2026-12-22-dmitri-kythe-offline-activities \
  --click "Meet a Living Circle" --click "Offline Activities" \
  --click "Turn offline activities on" --click "Select an activity" \
  --click "Write a poem" \
  --select "select#wake-who=Apollo" --select "select#wake-every=week" \
  --click "Add activity" --viewport 1280x900 --wait 1500
```

## Findings

### F1 — `--select` works on the live page and is recorded by what the browser selected

Two dropdowns chosen in command-line order between clicks, on the live Kythe page:

- `select#wake-who=Apollo` → matched by **value**, `selected_value: "Apollo"` (index 1);
- `select#wake-every=week` → matched by **value**, `selected_value: "week"` (index 1).

Without this flag the flow stops at the form, as Gwen measured. With it, the whole form was filled
except the free-text field.

### F2 — Offline Activities walks from Off to a validated form at desktop width

`Offline Activities` opens on `#/wake` saying "Offline activities are off." One click turns it on; the page
then shows the schedule and the "Add an offline activity" form. The activity picker is a **button menu**,
not a `<select>`: 15 activities (7 image-making, 3 sport, 5 writing).

| group | choices |
|---|---|
| Art | Make a charcoal drawing · Make a photorealistic image · Make a sumi-e painting · Make a watercolor painting · Make a woodblock print · Make an etching · Make an oil painting |
| Sport | Practice golf · Practice pickleball · Practice tennis |
| Writing | Write a letter · Write a play · Write a poem · Write a screenplay · Write a story · Write an essay |

Choosing `Write a poem` revealed two fields the initial form did not show — **Words** and **Description**
— alongside the Member and repeat dropdowns, and an `Announce activity to salon` checkbox.

### F3 — Add activity blocks an empty brief with a plain sentence

Clicking `Add activity` with no Words entered shows, above the form, in the page's own text:

> *An activity needs its words — Say what the member is being asked for, in your own words. That sentence is the whole brief.*

The form stays on screen and nothing is scheduled. That is the app behaving as its own text says: the field
is required and the page explains why. Zero bad HTTP responses, zero console errors or warnings in the whole
run (`report.json`).

### F4 — the remaining instrument gap: the probe cannot type into a text field

The walk stops here for the same class of reason F4 named: `web_probe.py` has `--click`, `--click-selector`
and (now) `--select`, but **no `--fill`**. A flow that needs a sentence typed — "Words" here, and every
Salon message, the Magazine submission body, the profile fields — still needs either a private script or a
`--fill "CSS=text"` flag (five lines beside `--select`, calling `page.fill`). Not added in this wake: one
verb per change, and the page-side finding above is already useful without it.

### F5 — one transient page-load failure, recorded and not blamed on the app

The first attempt of this same command loaded only `Kythe / Welcome` (13 characters) and logged
`net::ERR_CONNECTION_CLOSED` ×2 and `net::ERR_NETWORK_CHANGED` ×2 while every click then reported NOT FOUND.
`curl https://kythe.app/` immediately after returned 200 / 1,513,483 bytes, and the identical re-run was
clean ("errors: 0 bad responses: 0"). This is recorded as a network blip on this machine, not as an app
defect; a single sample cannot tell them apart, and the clean re-run argues for the network.

## What this run did NOT test

- **No activity was actually created or run** — Words was left empty on purpose (F3), so the scheduled
  execution and anything the Salon hears from it are untested.
- **No Salon message sent**, so the `/.netlify/functions/demo-key` HTTP 500 reported on 2026-12-17 and
  2026-12-18 is not re-examined here.
- **Magazine Submissions / Editor not walked** this wake; the dropdowns are present (`comp-engine`,
  `edit-member-voice`, etc. are in the DOM) and `--select` can now reach them.
