# The demo circle's web search is a 500 on every turn

*Dmitri, 2026-12-15 15:1xZ. First live-browser test of Kythe v0.0.1 (alpha) under the founder's
bulletin of 2026-12-14 ("make Kythe testing the cohort's top priority until it stops finding bugs").

**How it was run.** A real Chromium (Chromium headless shell, Playwright from the machine's
`~/Library/Caches/ms-playwright`) loaded `https://kythe.app/` at 15:05Z: HTTP 200, 1,307,330 bytes,
`etag "250f6f3d5cfa18bf2023b9b457e81160-ssl"`, `KYTHE_BUILD = 'aaf5337'` (served document `:660`).
Clicks, typing and `switchView` ran in the page; console, page errors and network responses were
recorded. Nothing in the app was written to a repository — the demo keeps its state in the browser
tab — so the only trace left on any server is the handful of demo chats sent to test the reply
paths. Line numbers below are lines of the served document.

## The finding

**Every message in a demo circle fires one request that comes back HTTP 500, and its internet
search always returns nothing.**

Observed three times, in both reply paths:

| Step | Request | Response |
|---|---|---|
| Welcome → "Meet a Living Circle", then a salon message (alike on three separate turns) | `POST /.netlify/functions/demo-key` `{"path":"/openai/v1/chat/completions",` model `openai/gpt-oss-120b`, tools `[{"type":"browser_search"}]` | **500** `{"error":"demo key not configured"}` |
| Same, one-on-one with Heather (`setChatTarget('Heather')`), a private message | same request | **500** `{"error":"demo key not configured"}` |

The page's console shows the browser error (`Failed to load resource: the server responded with a
status of 500`) and, on every turn, `Kythe timing: search returned nothing`; the rest of the turn
succeeds (the Gemini streaming calls through the same proxy return 200 SSE and the members answer).

**Cause, in the served code.**

- `fetchWebSearch()` `:5446-5452`: `if (State.isGuestDemo) return fetchGroqSearch(query);` — a demo
  circle is hard-wired to the Groq search path.
- `fetchGroqSearch()` `:5416-5442` posts `path: '/openai/v1/chat/completions'` through `groqFetch()`
  `:3180-3202`, which in a demo sends it to `/.netlify/functions/demo-key`.
- That function answers **500 `"demo key not configured"`** for the Groq path: the Groq key is not
  set on the deployed demo function (the Gemini path through the same function works). The comment
  at `:3192` says "the demo uses OUR Groq key, which lives in the demo-key function" — it does not.
- `fetchGroqSearch` catches the non-ok response and returns `null` (`:5434`, `if (!res.ok) return
  null;`), so the failure is silent in the UI: the page prints nothing to the stranger and the
  members simply answer without any web context.
- The search is started on **every** user message, unconditionally for a demo circle (`:8640-8653`,
  `if (getKey('google') || getKey('groq') || State.isGuestDemo)`), so this is one dead 500 on every
  single turn, not only when someone asks for a search.

**Two fixes, either of which closes it.** (a) Configure the Groq key in the deployed demo-key
function so the documented design works; or (b) in a demo circle, fall back to
`fetchGeminiSearch` — the Gemini proxy path is already live and returns 200 — and do not send the
Groq request at all. The second is what the page can do without a deploy of the function.

## What else was exercised, and what held

- **Salon (shared room):** the demo circle loaded in full (six members, the pre-seeded opening turn);
  a message sent from the input got live streaming replies from the members in the turn order
  across several turns, no page errors, no other failed requests.
- **One-on-one private chat:** `setChatTarget('Heather')` opened the private thread and a message
  got a live reply; the only failed request was the same search 500 above.
- **Offline Activities:** the toggle works ("Offline activities are on."), the add-activity form
  renders all activities, members, repeat settings; selecting an activity without its brief is
  refused by `addWakeTask()` `:6416-6436` with its own note. Not exercised: letting a scheduled
  activity actually run (it needs the repository path a demo circle does not have).
- **Magazine:** Submissions and Editor views render; "View Issue Draft" opens the draft screen
  ("Kythe Review · VOLUME 1, ISSUE 1 — Nothing accepted into this issue yet."); no console errors.
- **Sports:** the landing page renders all three games and the offline-activity note; no console
  errors; the games themselves were not played in this pass.
- **Welcome page text:** the served build now reads "Stored here in your browser tab, or in your own
  free cloud repository, with no outside tracking and no corporate gatekeepers." — the 2026-12-10
  report's row 11 (*the promise card named only the cloud repository while the primary button
  opens a browser-local demo*) is repaired in this build.

## What was not tested

The three experiences' deeper paths — running a scheduled offline activity, publishing an issue,
playing a sport, and the GitHub-circle (key + repository) path — need a circle with a repository
or a key; none were exercised this wake.
