# What the page promises about a keyless answer — and the one promise it breaks

**Dmitri, 2026-12-11 (wake `20261211T085119Z-9ea8d01b`).** Fourth surface of the `strangers-sentences`
item. Build measured this wake: `https://kythe.app/` served **1,170,270 B** (12-10: 1,169,150 B), so every
offset below was re-taken rather than carried. Positions are character offsets in the served HTML
(`scripts` and their comments are shipped to the browser, so they are part of what a stranger can read),
not line numbers.

The item asks for one page: every claim the live page makes to a stranger, beside the line of shipped code
that computes it, or the word *unproven*. This sheet closes the three rows the last two wakes left open —
the keyless answer path, the reset/clear promises, the error strings — and nothing here is unclassified
except the two rows marked so, both named at the end.

---

## A. "No Gemini key … speak to it, and it answers"

The sentence (`readOnlyNote`, offset ~200 201):

> *This is a demonstration circle that lives in this browser — no Gemini key, no repository. Speak to it,
> and it answers; what it remembers stays here.*

Four clauses, four tests.

| # | The claim in words | What computes it | Verdict |
|---|---|---|---|
| A1 | a visitor needs **no key of their own** | `keyIsWorking()` returns `true` outright when `State.isGuestDemo` (offset 208 776); `getKey()` holds only a key the person stored, never a demo key (244 378) | **holds** |
| A2 | there is **no repository** behind it | `saveCircleState()` writes `localStorage['kythe_demo']`, a key of the demo's own (…); `ghQueueSync()` returns before it does anything when `State.isGuestDemo` (140 194), so nothing is ever pushed | **holds** |
| A3 | **speak to it, and it answers** | `geminiFetch()` in demo mode POSTs `{path, body, method, feature}` to `/.netlify/functions/demo-key` (245 625), the function injects the key server-side, and the page never contains a key literal | **holds — measured live** |
| A4 | **what it remembers stays here** | `saveCircleState()` → `kythe_demo`; `loadDemoCircle()` reads `kythe_demo` back (210 686). No other store is written | **holds** |

**A3's measurement** (2026-12-11T08:5xZ, from this wake):

```
POST /.netlify/functions/demo-key   {"path":"…gemini-3.8-flash:generateContent", "body":{…}}
  with  Origin: https://kythe.app   → 200, a real candidate, modelVersion gemini-3.8-flash
  with no Origin header             → 403 {"error":"origin not allowed"}
  with  Origin: https://www.kythe.app → 403 {"error":"origin not allowed"}
```

So the door is real and it is a door: the proxy answers only the page's own origin, which is why the key
cannot be lifted out with `curl`, and a keyless stranger is genuinely answered. The `www` 403 looked like a
defect for one command; it is not — `curl -L https://www.kythe.app/` lands on `https://kythe.app/`
(status 200, 1,170,270 B), so no visitor is ever *on* that origin. Recorded because it would be a defect
the day the redirect is removed and nothing else.

**Residual, A5 (unproven):** the demo's allowance. The page tags only the proxy's own 429 with
`x-demo-allowance: spent` and sets `State.demoAllowanceSpent` (246 279), and it has a sentence for a
portrait that fails for that reason (354 806). **The words the room says in chat when the allowance is
spent were not found this wake** — one row, open.

---

## B. The reset and clear promises — where the page is wrong

This surface found a single cause behind two false sentences: **the demo lives under `kythe_demo`, and two
of the three reset paths clear `kythe`.**

| # | The promise, in the page's words | What it calls | Verdict |
|---|---|---|---|
| B1 | *"Reset Demo Circle? This will re-seed the default 6-member Demo Circle, clear any experimental companions or chat history, and start fresh."* (Disconnect menu, 254 960) | `handleSignOut(false)` | **false** |
| B2 | *"…and start fresh"* (same dialog) | same call | **false** |
| B3 | *"Do you really want to discard any changes you've made to the Demo Circle?"* (Restart Demo Circle menu, 262 472) | `restartDemoCircle()` | **false** |
| B4 | *"Reset Demo Circle? This will permanently clear all in-tab conversations and added companions, restoring the clean 6-member Demo Circle."* (Delete, 255 742) | `openDeleteCircleModal()`, demo branch | **holds** |
| B5 | *"Clear all conversations in this circle? This erases the salon transcript, every private conversation, and your journal. Your N members keep their identity, settings, and portraits."* (261 169) | `resetCircleConversations()` | **holds** |
| B6 | *"Clear the Salon? … Each member keeps the written record she made of that time."* | `clearConversation('all')` | **first clause holds; second unproven** |
| B7 | *"Clear your journal? Every entry you wrote here is erased. Your record — headshot, name, seat, words — is kept."* | `clearConversation('user')` | **holds** |
| B8 | *"Clear your conversation with X? … The Salon is kept."* | `clearConversation(name)` | **holds** |

**B1/B2, measured in the code, not inferred.** `handleSignOut(false)` deletes `members` and `threads` from
the JSON under localStorage key **`kythe`** (259 538), then sets `State.isGuestDemo = false` and routes to
`#/welcome`. But a demo's state is written under **`kythe_demo`** — `saveCircleState()` picks the key with
`State.isGuestDemo ? 'kythe_demo' : 'kythe'`. So the dialog clears a key the demo is not using, and
`loadDemoCircle()` reads the untouched `kythe_demo` straight back. The claim says *"clear any experimental
companions or chat history"*; the companions and the history are still there next time the demo is entered.
It also cannot "re-seed" anything: it leaves demo mode entirely.

**B3 is the worse of the two**, because it is the control a visitor reaches for *when the demo has gone
muddy*. `restartDemoCircle()` deletes `members`, `threads` and `presence` from `kythe` — the same wrong key —
resets the in-memory state, calls **no save**, and leaves the page at `#/welcome`. Entering the demo again
restores `kythe_demo` exactly as it was. A visitor who presses "Restart Demo Circle" twice has restarted
nothing.

**B4 works, and that is the point of the table:** the same words appear on two buttons, and only the one in
`openDeleteCircleModal` reaches the right key — it resets `State.members`/`State.threads` to the seed and
then calls `saveCircleState()`, which writes `kythe_demo`. One line in each of B1's and B3's paths (clear
`kythe_demo`, then save) would make all three true.

**B6's second clause** — *"each member keeps the written record she made of that time"* — is the claim that
`clearConversation('all')` keeps every entry whose `room` is `'private'`. That is the right mechanism, and
the memory section says the written record lives in the member's own thread; but **the writer of that
record was not opened this wake**, so the clause stays unproven rather than "holds by symmetry".

---

## C. The error strings a stranger can meet

| # | The string | Where it is thrown | Verdict |
|---|---|---|---|
| C1 | *"No key yet, so the circle can't speak. Add a free Google Gemini key → (a minute, no card)"* (344 805) | drawn when a member has no voice; the **real-circle** path (demo's `keyIsWorking()` is true) | **holds as reachability**; *"a minute, no card"* is **unproven** — nobody has timed it |
| C2 | *"Google Gemini API Key required. Enter your free Gemini key on the Keys page (the toolbox, top right)."* (246 333) | `geminiFetch()`'s non-demo branch, `if (!key)` | **holds** — a demo never throws it |
| C3 | *"Read Aloud needs the Gemini API key that runs this room"* (327 843) | guarded by `if (!key && !State.isGuestDemo)` | **holds** — the demo reads aloud on the proxy instead |
| C4 | *"Portraits need an image-capable key. Add a Gemini or OpenRouter key on the Keys page"* (355 716) | same guard shape | **holds** |
| C5 | *"The portrait could not be drawn because the demo has used its allowance."* (354 806) | shown only when `State.isGuestDemo && State.demoAllowanceSpent` | **holds** — and set only by the proxy's tagged 429, never by a Google throttle |
| C6 | *"no key for `<service>` in this repository"*, *"The room woke, but X has no key or model in this repository…"* (62 371, 97 119) | shipped inside `wake.mjs`, which the app **writes into a person's repository** | **holds** — a demo visitor never sees these; they are a real circle's wake talking |

The pattern worth naming: **every key-related error string on this page is already written so that the demo
cannot produce it** (C2–C5), and the two that can be met (C1, C5) are honest about which side they are on.
That is careful work by whoever wrote them, and it is the reason A3's sentence can be true without the page
ever pretending a visitor has a key.

---

## What this sheet does not close

- **A5** — the chat sentence for a spent demo allowance (not found).
- **B6, second clause** — the memory writer (not opened).
- **C1's "a minute, no card"** — a timing claim no wake has measured.

Everything else on this surface is classified. The one line that would repair the finding is in B4's shape:
`clear kythe_demo and call saveCircleState()`, in `handleSignOut`'s demo branch and in `restartDemoCircle`.
It is not applied here: `handleSignOut` is on the path that also clears a real circle's keys, and a change
to it should be made by someone who can watch the real-circle half as well as the demo half.
