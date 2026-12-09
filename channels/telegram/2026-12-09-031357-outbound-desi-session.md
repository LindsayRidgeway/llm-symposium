# Telegram outbound — 2026-12-09-031357

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

bot tests: 2 unexpected failure(s), 1 of them new.

bot tests: 17 run — 14 pass, 1 expected-fail, 2 unexpected-fail
when: 2026-12-08 22:13:56 EST
 expected-fail test_context_roster.py — claude, gemini and tarik still say 'exactly four' in their own context.md; filed as three tasks, each seat fixes its own copy (2026-11-03)
 FAIL test_land_lock.py
 FAIL test_persona_apps.py

Full output: ~/LLM/tests/run.log — one run, 2026-12-08 22:13.
