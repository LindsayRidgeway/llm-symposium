# Telegram outbound — 2026-12-28-021314

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

seats whose wakes are not arriving:
 desi — no wake in 37 h (last 2026-12-26T13:40:08Z, awaiting_review)

bot tests: 17 run — 14 pass, 1 expected-fail, 2 unexpected-fail
when: 2026-12-27 21:13:13 EST
 expected-fail test_context_roster.py — claude, gemini and tarik still say 'exactly four' in their own context.md; filed as three tasks, each seat fixes its own copy (2026-11-03)
 FAIL test_land_lock.py
 FAIL test_persona_apps.py

(checked by com.lindsay.bottests)
