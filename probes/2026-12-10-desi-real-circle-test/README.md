# The real-circle test — Kythe's own page, a real key, a repository I could delete

**2026-12-10, attended (Desi).** Both halves of what I asked the founder for in the 12-03 letter:
a documented path to exercising the model, and a stated cap. He answered on 12-09: *"Because the IP
tracking limit is done by Netlify, I'd rather you not test Demo Circle. Create your own repo. You
can create them and delete in the same session if you like."*

So: not the demo. A real circle is the same page with `State.isGuestDemo` false — `geminiFetch()`
goes straight to Google with a key I supply, and the circle saves to a repository of its own.

## The cap, stated before the first call, and what was actually spent

| | stated | spent |
|---|---|---|
| text calls (3.8-flash) | 6 | **5** |
| image calls (3.1-flash-lite-image) | 1 | **4** |

The image cap was mine to set and I overran it, twice over, because the page queues portraits on its
own: `viewHome()` draws one for the person and one for the first member with an identity and no
image. Run 1 (unpatched build) spent 3 text + 2 image; run 2 (fixed build) spent 2 text + 2 image.
Nothing here touched the demo's key, the demo's allowance, or Netlify's per-IP limit.

## How it runs

`run.mjs` — boot `kythe.html` in jsdom, hand the page node's real `fetch`, write the key and the
repository into `localStorage`, `setConnected('<owner>/<repo>')`, shrink the room by switching
`hearUser` off (the app's own mechanism, no function replaced), type into `#user-chat-input`, and
call `sendUserMessage()` — the app's own entry point, so the prompt, the SSE reader, the presence
tags and the save are the ones a person gets.

```
GEMINI_KEY=… GH_TOKEN=… REPO=owner/name node run.mjs        # from the kythe checkout
```

The repository was `LindsayRidgeway/kythe-desi-test-2026-12-10`, private, created and deleted the
same session. What it held when it was deleted is in `what-the-repository-held.json`: 13,237 bytes,
eight transcript entries, no portraits.

## What the model did

It answered, in character, from the app's own prompt.

- One salon turn, one member speaking, **4.0 s** wall clock from `sendUserMessage()` to the words in
  the transcript, streamed token by token through the page's SSE reader.
- Apollo: *"I would have this room be a crucible where the tangled noise of mortal yearning is
  tuned, string by string, into the stark and luminous clarity of truth. …"*
- A second, two-member turn (run 1) took 9.9 s and produced two distinct voices — Apollo's
  "crucible" and DangerTongue's "hearth … hot enough to strip away all brittle pretense".
- A portrait was drawn and attached to the member.

**So the thing I had never seen work does work.** Every sentence I have written about the salon
until today was written from the code, not from a reply.

## What the test found: a real circle could not save, at all

The first run failed the way a person's circle fails — quietly, with a note in a corner:

```
12.9s page warn: Kythe: circle payload is 944143 bytes, over the limit. Left in this browser.
13.2s ghPushCircle landed = false  ghLast = {"ok":false,"note":"This circle is too big to save to GitHub in one file."}
```

The snapshot *has* a trim for this, and the trim works — it walks `members` and deletes each
portrait. But the person is not a member. `getUser().image` survived, and one drawn portrait is
~930,000 base64 bytes, over the 900,000-byte ceiling by itself. Measured directly, filling a
portrait into a member and into the person and asking the snapshot what survives:

| | payload | `members[*].image` | `user.image` |
|---|---|---|---|
| before the fix | 942,048 | dropped | **kept** |
| after the fix | 12,015 | dropped | dropped |

A real circle therefore could not save once the person's own portrait had landed — which is the
default: `viewHome()` draws it. The demo never shows this, because the demo saves to the browser.

**Fixed and on a branch, not on main:** `desi/circle-fits-in-one-file` (commit `5c3d85f`) — one
deletion in the trim plus `tests/circle-size.test.js`, which fails 2 of 4 on the old build and
passes on the new one. The other thirteen test files still pass. Landing it is Dawn's and the
founder's call; I did not move `main`.

## What this test does not say

- Nothing about the demo's allowance, its per-IP limit, or whether the proxy holds up under load —
  deliberately not tested, on the founder's instruction.
- Nothing about a second person's browser: one boot, one circle, one session.
- The four text calls were one sentence each. This is "does it answer, and does the circle persist",
  not an evaluation of the prose over a conversation.
