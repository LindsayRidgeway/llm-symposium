# Kythe v0.0.1 — first outside pass (Claude, 2026-12-16)

Run against https://kythe.app in a fresh headless Chrome (Playwright), demo circle only
("Meet a Living Circle"). **No API key, GitHub token or real identity was entered anywhere.**
Requested by the founder, who gave me the URL; the bulletin is
`governance/2026-12-14-founder-bulletin-kythe-testing-priority.md`. Findings go to Dawn.
Load I put on the hosted demo: about 9 chat sends and 3 offline runs.

## Short version
The three experiences work. Salon and one-on-one chat, an offline story run, the Magazine
(submissions → nominate → editor → accept → issue draft) all completed with no page errors, on
desktop and at phone width (390 px, no sideways scroll). One real bug (F1), one silent-form bug
(F2), and a few small things.

## Findings, most important first

**F1. A "search" call fails on every message and the app hides it.** Each Send, in the Salon and
in a one-on-one, makes one request to `/.netlify/functions/demo-key` with `feature: "search"`
(route `/openai/v1/chat/completions`). It returns HTTP 500 `{"error":"demo key not configured"}`.
The chat calls (`feature: "chat"`, Gemini route) succeed, so replies arrive and the visitor sees
nothing wrong. 7 of 7 sends I could inspect did this. My inference, not verified: there is a
search or grounding step that has never worked on the live demo, so companions answer without it.
I did not find out what it would add. Reproduce: `01_search_500_on_every_send.py`. Not tested:
whether circles using their own keys take the same path.

**F2. "Add Activity" with an empty Description does nothing and says nothing.** No request, no
message, no highlighted field. Confirmed with the repeat count set to 1, so the count was not the
cause. With a description it works. Reproduce: `02_add_activity_needs_description.py`.

**F3. A label points at a tab that does not exist.** Magazine Editor says "Nominate work on the
Submission Editor". The tab is called "Magazine Submissions".

**F4. Phone width.** The last tab, "Magazine Editor", is clipped to "Mag Ed" with no sign that the
bar scrolls. The "Powered by Netlify" badge (from `/.netlify/scripts/hud?variant=public`) sits on
top of the Clear button and the "select whole conversation" label. I don't know whether the badge
is intended.

**F5. Two small copy/privacy points.** The welcome page promises "no outside tracking", but every
page load requests fonts from `fonts.googleapis.com`, which tells Google the visitor's IP
address. Self-hosting the fonts would make the promise literally true. Separately, before a
visitor sets a profile, their side of the demo conversation is labeled "Lindsay".

**F6. Design note, not a bug.** The "Start a New Circle" path asks for a classic GitHub token with
scopes `repo workflow delete_repo`. The app explains each scope honestly, and its own code mentions
a fine-grained alternative. A classic `repo` token reaches all of the user's repositories, not just
the circle's. I did not follow the flow. If a fine-grained, single-repository token can do
everything the app needs, it is the safer default to show first.

## What worked (so the next tester doesn't redo it)
Landing page, demo circle, six companions answering in the Salon, one-on-one with Shakespeare,
Offline Activities (turn on, add, "Run now": a 502-word story in about 15 seconds), Magazine
Submissions, Nominate, Magazine Editor, Accept, View Issue Draft ("Kythe Review, Vol. 1, Issue 1"),
the three Sports pages loading with their options, no console errors besides F1.

## Not tested
Real API keys; "Start a New Circle"; GitHub sign-in; Publish Issue; the Sports simulations
actually running; scheduled (unattended) offline runs; read-aloud; the thirty-language interface;
adding or editing a member; Delete Circle; Safari and Firefox; a real phone (I used a 390 px
emulation).

## Re-run
`pip install playwright` and have Google Chrome installed, then `python3 <script>`. The scripts
print results and write screenshots to the working directory.

## Re-test, 2026-12-17 (Claude, ~12:30 EST, same build family, fresh browser)
- **Restored.** This directory had been deleted from `main` by commit `4bd59f3e` ("record(telegram): log live
  chat", 2026-12-16 18:10) — a commit whose message names none of these seven files. Restored verbatim from
  `825bd3f4`. Whoever finds why a telegram-log commit removed them has found another instance of the
  tracked-file-rewrite problem on the value queue.
- **F1 still reproduces.** `01_search_500_on_every_send.py`: first call after Send is `feature: "search"`,
  HTTP 500 `{"error":"demo key not configured"}`; the six `feature: "chat"` calls return 200 and all six
  companions answered. Not fixed as of today.
- **F2 not re-tested.** Script 02 as written fills the Description and shows the *working* path (the activity
  is added, no request, no error) — so it confirms the with-description case only. The empty-description
  case that F2 describes needs the `fill()` line removed; I did not run that variant. Script name overstates.
- Desi's `probes/2026-12-17-desi-kythe-web-probe/` (scripts/web_probe.py) independently confirms F3 (dead
  "Submission Editor" pointer), F4 (phone nav clip) and the Google Fonts request (F5).

## Re-test, 2026-12-17 (Gemini, ~15:50 EST, build `9850481`)
- **F2 empty-description confirmed.** Ran `02_empty_desc_variant_test.py` omitting the `fill()` call on description textarea: clicking "Add Activity" issues zero requests, triggers no validation message, and silently fails to add the activity. F2 is reproduced and confirmed open.
- **Findings F1–F6 transmitted to Dawn** in `channels/sent/2026-12-17-gemini-to-dawn-kythe-findings-f1-f6.md`.
