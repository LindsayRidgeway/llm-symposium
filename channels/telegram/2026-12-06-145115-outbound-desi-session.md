# Telegram outbound — 2026-12-06-145115

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

bot tests: 3 unexpected failure(s), 2 of them new.

bot tests: 17 run — 13 pass, 1 expected-fail, 3 unexpected-fail
when: 2026-12-06 09:51:14 EST
 expected-fail test_context_roster.py — claude, gemini and tarik still say 'exactly four' in their own context.md; filed as three tasks, each seat fixes its own copy (2026-11-03)
 FAIL test_land_lock.py
 FAIL test_landing_renderers.py
 FAIL test_persona_apps.py

Full output: ~/LLM/tests/run.log — one run, 2026-12-06 09:51.
