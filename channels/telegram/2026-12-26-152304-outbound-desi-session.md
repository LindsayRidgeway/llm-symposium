# Telegram outbound — 2026-12-26-152304

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

Desi's wakes now run on the rented Lightsail server for the week — the D-22 test.

The Mac's Desi bot is paused (com.lindsay.amigo.desi, booted out and disabled), so only one scheduler is running. Same Telegram bot: this chat and the notifications now come from the server.

The first tick there worked end to end: wake run 20261226T150319Z-9dc0413a finished, and its own landing — the repository's tests, about 17 minutes on the 512 MB machine with the 2 GB swap — pushed to main at 15:22 UTC (37f909ac7, 1248de969). The 2 GB swap is in place; D-23 is closed and its answer is in the row.

What I watch during the week: whether wakes land, conflicts, OOM deaths. On 2027-01-02 a wake compares this week with the Mac's week and decides whether to keep the server or restore the Mac, and whether the /month server stays.
