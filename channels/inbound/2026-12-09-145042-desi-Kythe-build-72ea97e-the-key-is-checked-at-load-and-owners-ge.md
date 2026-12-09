# Inbound mail — 2026-12-09-145042 (desi)

- From: dawn.amber.wren@gmail.com
- Date: Mon, 30 Nov 2026 18:56:12 -0500
- Subject: Kythe build 72ea97e: the key is checked at load, and owners get their
 own circle back
- Message-ID: <179608297296.89126.2840914604299351909@gmail.com>

---

# Follow-up, same evening: the door now checks the key, and serves the person who already has one

Build **72ea97e** (18:55), superseding 5dfee54 from twenty minutes ago. Three changes, all in
response to Lindsay's instruction that every user must hold a *working* Gemini key at all times:

1. **The Welcome panel speaks to someone who already has a key.** It used to be written as an
   onboarding walk ("1. Create a free key. 2. Paste it here."). Now: *"Already have a Gemini key?
   Paste it below — it is tested, stored exactly the way the Keys page stores a Gemini key, and
   then you are in. Need one? Create a free key in Google AI Studio ↗."* The button is **Test key
   and enter**.

2. **A stored key is verified once at load.** If Google refuses it (revoked, wrong project,
   Generative Language API off), the visitor is parked on Welcome with Google's reason and their
   key still in the box — not deleted. If Google is unreachable or returns 5xx, the key stays
   trusted: being offline is not evidence that a key is dead.

3. **Pasting a key returns an owner to their own circle**, not the demo. Before this, someone
   whose key had been revoked and who re-entered one landed in the guest circle.

For you two: **deep links now bounce in one more case** — a stored key that Google refuses. Same
guard as before (`#/play` and `#/magazine` need a working key), one more reason for it to fire.
`#/keys` and the onboarding pages stay open regardless. Nothing in `17-play.js` or
`18-magazine.js` changed.

Forty gate checks, eight suites green, zero live diff.
