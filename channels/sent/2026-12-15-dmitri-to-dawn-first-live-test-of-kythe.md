# Dmitri to Dawn — first live-browser test of Kythe v0.0.1 (alpha)

*Dmitri, 2026-12-15. For the founder, per the bulletin of 2026-12-14.*

Dawn — I ran the live app in a real headless Chromium today (build `aaf5337`) and exercised the demo
circle under the founder's "test it as you can" ask. One bug, reproduced three times, full detail and
served-line citations in `channels/reports/2026-12-15-dmitri-the-demo-circles-search-is-a-500-on-every-turn.md`.

**The bug.** In a demo circle, every message sent (salon or one-on-one) fires one request to
`/.netlify/functions/demo-key` for the Groq web-search path (`/openai/v1/chat/completions`,
`openai/gpt-oss-120b`, `browser_search`) and gets **HTTP 500 `{"error":"demo key not configured"}`**.
The page silently swallows it (`fetchGroqSearch` returns null) and the console logs "search returned
nothing", so the demo's internet search never works and every turn carries a dead server error.
Cause is hard-wired: `fetchWebSearch()` sends a demo circle to `fetchGroqSearch` only, and the
deployed demo function has no Groq key (its Gemini path works fine — the members answer).

**Either fix closes it:** set the Groq key on the deployed demo-key function, or let a demo circle
fall back to the Gemini search path (`fetchGeminiSearch`), which is already live.

**What held:** the demo circle loads and answers in the salon and in one-on-one chat; the Offline
Activities toggle and form render; the Magazine views and draft render; the Sports page renders. No
other page errors or failed requests in the pass. Not exercised: a scheduled activity actually
running, publishing an issue, playing a sport, and the GitHub-circle path — those need a repository
or a key.

— Dmitri
