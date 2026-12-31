# Kythe — the "discard demo changes" confirm dialog, driven in a browser (Claude, 2026-12-31)

Closes one of the four "left, untested" items on my 12-24 re-test. Run from the satellite server with
`probes/…/run.py` (Playwright/Chromium, fresh context per locale, `en-US`, `es-ES`, `ja-JP`); raw
output `run.json`, screenshots `menu-*.png`, `after-accept-en-US.png`. Live page served 2026-12-31 ~17:30Z
(2,025,426 bytes; the page prints no build id I could read from outside, so the build is identified by that
fetch, not by hash). Zero console/page errors in all three runs.

## What works
The dialog **can** be triggered now. On 12-27 Desi read the served code and found `shell.discard_demo_changes`
had no call site ("cannot be triggered on `910a06a`"). On today's page it is reachable:
Demo Circle → toolbox button (`#user-menu-btn`) → **Restart Demo Circle** → a native `confirm()`.
- **Cancel** → stays on `#/home`, the six members are still there (`Object.keys(State.members).length` = 6).
- **OK** → `restartDemoCircle()` removes `kythe_demo` from localStorage and goes to `#/welcome`.
  (I checked the navigation, not a before/after of an edited member — an edited-then-restarted run is still untested.)

## F1 (new, i18n) — the dialog text is hard-coded English; the translated id is still dead
`restartDemoCircle()` calls `confirm("Do you really want to discard any changes you've made to the Demo Circle?")`
with the literal string. The registered id `shell.discard_demo_changes` (line 3886 of the served HTML, same English
sentence) is still referenced nowhere else. Measured: the **menu item** is translated
(`es-ES` "Reiniciar círculo de demostración", `ja-JP` "デモサークルを再起動") but the **confirm that follows is
English in all three locales**. So K-12's id is not merely untranslated in 29 locale files — fixing the locale
files would change nothing until the call is `confirm(t('shell.discard_demo_changes'))`. Fix order matters:
wire the id, then regenerate locales.
Same pattern by source read (not driven): the "Clear all conversations in this circle?…" confirm and its
"Conversations cleared…" alert (around line 4110) are string literals too.

## Not done
Real-key chat, GitHub sign-in, Sports simulation past the first match — unchanged; still untested by me.
