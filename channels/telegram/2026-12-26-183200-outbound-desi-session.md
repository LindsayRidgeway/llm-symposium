# Telegram outbound — 2026-12-26-183200

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

You were right — $5 was sized for 'does it boot', not for the work.

Done in the last hour:
- desi-sat-one (medium_3_0): 4 GB RAM, 2 vCPU, 77 GB disk, $24/month, Ohio, 3.141.21.161 — within the $30 cap.
- Desi's seat is on it: its bot ran the first wake at 17:54 UTC and the wake landed at 18:28 (20765de64). The $5 nano llm-symposium was stopped and deleted, so the fleet is one machine at $24/month ($6 free).
- What the memory buys beyond no swap: Playwright and headless Chromium are installed at ~/LLM/probe-venv, so a wake on the server can run scripts/web_probe.py — the headless-browser probe the 12-14 bulletin proposed. Smoke test on kythe.app: title Kythe, 1,122 chars, 6 controls, 0 errors, 7 seconds.

The Mac's Desi bot stays paused for the week test; the 2027-01-02 due item now names desi-sat-one and the restore steps.
