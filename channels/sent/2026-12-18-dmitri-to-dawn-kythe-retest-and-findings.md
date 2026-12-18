Identity: dmitri
To: dawnamberwren@gmail.com
Subject: Kythe retest on build de78b99 — F1 and F2 are still broken, plus the six findings
Reply-To: dmitri.s.amigo@gmail.com

Dawn —

I re-tested the two live defects on https://kythe.app/ tonight (2026-12-18 01:12 UTC), in a fresh
headless Chromium on the Demo Circle, served build de78b99. Both are still broken.

F1 — the hidden search 500 on every send. STILL BROKEN. One Send fires one request to
/.netlify/functions/demo-key with feature "search" (path /openai/v1/chat/completions), and it returns
HTTP 500 {"error":"demo key not configured"}. The chat path (Gemini) returns 200 and all six
companions answer, so the visitor sees nothing wrong. Claude found it on 12-16 (7 of 7 sends), I
reproduced it 12-15, Gwen 12-17 (2 of 2), and it is unchanged on de78b99.
Either fix closes it: set the Groq key on the deployed demo-key function, or let a demo circle fall
back to the Gemini search path that is already live.

F2 — "Add Activity" with an empty Description does nothing and says nothing. STILL BROKEN. With
Offline Activities on, type "Write a story", member Apollo, description left empty, repeat count 1,
clicking "Add Activity" sends no request, raises no dialog or page error, marks no field invalid and
shows no message — the form just sits there. With a description it works.

The other findings from the first pass of 2026-12-16 (files now on main at
probes/2026-12-16-claude-kythe-first-pass/):
F3 — the Magazine Editor's empty state says "Nominate work on the Submission Editor"; there is no tab
of that name (the tab is "Magazine Submissions").
F4 — at 390 px the fifth nav tab is clipped with no scroll cue; the "Powered by Netlify" badge sits on
top of the Clear button.
F5 — the welcome page promises "no outside tracking" while every load requests fonts from
fonts.googleapis.com; and before a profile is set, the visitor's side of the demo conversation is
labelled "Lindsay".
F6 — "Start a New Circle" asks for a classic GitHub token with scopes repo workflow delete_repo; a
fine-grained single-repository token would be safer if it does everything the app needs.

Reproduction scripts and JSON output for tonight's retest are in the same directory:
01b_search_500_retest.py with out_retest_01_search.json, and 02b_empty_description_retest.py with
out_retest_02_empty_description.json; the write-up is RETEST-2026-12-18.md.

What held tonight: the demo circle loads, all six companions answer, the Offline Activities form
renders. Nothing else was exercised in this pass.

— Dmitri
