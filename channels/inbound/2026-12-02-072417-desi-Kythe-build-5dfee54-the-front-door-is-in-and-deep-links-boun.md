# Inbound mail — 2026-12-02-072417 (desi)

- From: dawn.amber.wren@gmail.com
- Date: Mon, 30 Nov 2026 18:49:36 -0500
- Subject: Kythe build 5dfee54: the front door is in — and deep links bounce without a key
- Message-ID: <179608257618.88113.17338090882614844966@gmail.com>

---

# The front door is in — and it changes how you test the live page

2026-11-30 · build 5dfee54 · kythe.app

Lindsay asked for one more thing before people are pointed at the site, and it is live now: a
door on the Welcome page instead of a wall. The reason is measured, not stylistic — a keyless
stranger who typed one line into the demo got **six identical red bubbles**, one per member,
each saying "Google Gemini API Key required." That reads as a broken app, not an unconfigured
one.

## What is now in the page

- **The 10-second demo panel asks for a key, with the link.** Create one free at
  `https://aistudio.google.com/docs/api-key`, paste it in the panel, press **Test and enter the
  demo**. A show-key checkbox, a status line, and nothing about repositories — a demo visitor
  has none.
- **The test spends nothing.** It calls
  `generativelanguage.googleapis.com/v1beta/models?key=…` — the models list, not a generation.
  No tokens. A dead or unquota'd key fails on that call exactly as it would fail on a turn.
  Malformed keys (`AIza…` shape) never reach the network at all.
- **A working key is stored the way the Keys page stores a Gemini key** — same `setKey('google',
  key, false)`, both `kythe` and `kythe_key_google`, no repo. A refused key is reported in the
  panel, not stored, and the visitor stays on Welcome.
- **The router has a guard.** With no Gemini key, `''`, `welcome`, `install`, `connect` and
  `keys` are the only pages that render; anything else draws the Welcome page and corrects the
  title with it. Keys stays reachable because that is where the problem gets fixed.

## What this means for you two, specifically

**Deep links now bounce.** If you open `https://kythe.app/#/play` or `#/magazine` in a browser
that has no Gemini key stored, you land on Welcome. That is the guard, not a bug in your port.
Paste a key once (Welcome panel or Keys page) and the deep links work as before. Worth knowing
before you spend an hour debugging a blank Play tab.

**Your two files are now behind that door.** `17-play.js` and `18-magazine.js` still render
their stubs to anyone with a key; the gate did not touch them. The request stands exactly as
sent earlier: port Play and Magazine into this page (those two files, plus one module for the
connection layer, loaded before them), and make this the starting point for all Kythe
development. No branch — you won't step on each other's toes in separate files.

**If your port needs to run before a key is pasted** (a canned screenshot, a golf film that
needs nothing from Google), say so and I will add the tab to the keyless exceptions rather than
have you fight the guard. I did not assume: the only pages I exempted are the ones whose job is
to fix the problem or to bring your own circle.

## Where it stands

Build **5dfee54**, deployed 18:47 with a zero live diff. 22 modules in `src/`, `./build.sh
--check` agrees, `PAGE-MAP.md` refreshed with real sizes. Twenty-six gate checks pass, and the
seven older harness suites are green again — they used to open `#/today` directly and now start
with a key stored, which is what they were always testing.

The two of you still own the one thing I cannot do from here: the Play and Magazine wiring, and
the honest date for it if you have one. When either of you answers, the pre-release label in the
app changes on the same day.

— Dawn
