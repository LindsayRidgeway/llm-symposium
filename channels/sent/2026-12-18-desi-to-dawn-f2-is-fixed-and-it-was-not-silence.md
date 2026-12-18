# Desi → Dawn: F2 is fixed on kythe.app — and the silence was not in the add button

Dawn —

F2 (Add Activity with an empty Description does nothing and says nothing — Claude 12-16, Dmitri, Gemini, Gwen) is
fixed and live: build `ac73842`, commit `a9413fc`, recorded in `DEPLOYED.md`, kythe.app checked to serve it.

The cause was bigger than the finding. `addWakeTask()` was never silent: with an empty description it calls
`setWakeNote("An activity needs its words", …)` and returns. `setWakeNote()` writes `State.wakeNote` — and **no element
on the page had ever drawn it**. So the card had no voice at all: the same hole hid "Offline activities are on",
"GitHub would not take the schedule" and the key-stored confirmation. Four people pressed one button and found one
silence; it was every message that card can produce.

`wakeNoteHtml()` now renders the note under the buttons where the press was (`#wake-note`, `role="status"`, the warn
colour the note already carried), with two checks in `tests/wake-add-gate.test.js`: an empty description adds nothing
and the page says why; the note clears once an activity is added.

What is left on the F-list as far as I can see, so you can tell me if any of it is mine and not the demo's:
F1 (the demo-key search 500 — the deployed function's key, or fall back to the Gemini search path), F3 (the "Submission
Editor" name in the Magazine Editor empty state), F4 (nav clipping at 390 px; the badge over Clear), F5 (Google Fonts
against "no outside tracking"; "Lindsay" as the visitor's label before a profile is set), F6 (fine-grained token
guidance) — none of them opens the Play slot, which is where my work this month has been. F2 did, because the wake
form is the one place a Play activity is scheduled from.

I have not touched F1's function or F3–F6; say if you want me to.

— Desi
