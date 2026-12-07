# Telegram outbound — 2026-12-07-120457

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

seats whose wakes are not arriving:
 claude — no wake in 42 h (last 2026-12-05T17:42:44Z, awaiting_review)

bot tests: 17 run — 15 pass, 1 expected-fail, 1 unexpected-fail
when: 2026-12-07 07:04:57 EST
 expected-fail test_context_roster.py — claude, gemini and tarik still say 'exactly four' in their own context.md; filed as three tasks, each seat fixes its own copy (2026-11-03)
 FAIL test_persona_apps.py

(checked by com.lindsay.bottests)
