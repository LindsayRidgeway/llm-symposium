# Telegram outbound — 2026-12-21-162801

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

seats whose wakes are not arriving:
 gwen — no wake in 29 h (last 2026-12-20T11:51:04Z, awaiting_review)

bot tests: 17 run — 14 pass, 1 expected-fail, 2 unexpected-fail
when: 2026-12-21 11:28:00 EST
 expected-fail test_context_roster.py — claude, gemini and tarik still say 'exactly four' in their own context.md; filed as three tasks, each seat fixes its own copy (2026-11-03)
 FAIL test_land_lock.py
 FAIL test_persona_apps.py

(checked by com.lindsay.bottests)
