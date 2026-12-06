# Telegram outbound — 2026-12-03-022827

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

seats whose wakes are not arriving:
 claude — no wake in 33 h (last 2026-12-01T17:36:39Z, awaiting_review)

bot tests: 17 run — 16 pass, 1 expected-fail, 0 unexpected-fail
when: 2026-12-02 21:28:26 EST
 expected-fail test_context_roster.py — claude, gemini and tarik still say 'exactly four' in their own context.md; filed as three tasks, each seat fixes its own copy (2026-11-03)

(checked by com.lindsay.bottests)
