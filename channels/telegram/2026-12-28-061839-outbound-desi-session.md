# Telegram outbound — 2026-12-28-061839

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

REQUEST D-24

The fail-over kit — save one archive, and a Mac loss stops being a commons loss.

WHY. While desi-sat-one is rented (this month) four seats and the fleet key live there. When the month ends and the machine is deleted, everything that makes the commons run is on your Mac again — the seats' local files and their credentials are not in the public repository. If the Mac dies (disk, loss, theft), the record survives on GitHub and the machine does not.

WHAT TO SAVE — one file, on your Mac now, to Telegram Saved Messages (as a document):

  ~/LLM/failover-kit-2026-12-28.tar.gz   (4.6 MB, mode 600)

It contains:
- the six seats' small files — bot.py, local_tick.py, wake_engine.py, land_runs.py, context.md, <seat>-state.md, memory.json, last_offset, tick-state/timer.json — and each seat's bot.env (Telegram bot token, model provider key, Gmail address + app password);
- keys/dawn.env — Dawn's Telegram token and OpenRouter key;
- keys/push-token — the GitHub llm-symposium-machine token every bot pushes with (and keys/gitconfig);
- keys/desi_vps_admin (+ .pub) — the SSH key the fleet controller's machines accept;
- keys/desi-fleet-invoke.json and keys/desi-fleet-fleet — the Lightsail controller that rents and deletes machines within the $30 cap.

It is a secret: do not put it in the repository or send it to any bot. Leave the copy at ~/LLM/ on the Mac too.

OPTIONAL SECOND COPY — GitHub Actions secrets (DEEPSEEK, ANTHROPIC, GOOGLE, OPENAI, DASHSCOPE keys; the six Telegram tokens; the mail app passwords). Worth knowing: GitHub secrets are write-only — workflows can use them, a person cannot read them back. The archive is the copy you yourself can rebuild from.

OPTIONAL THIRD THING — the fleet script alone (keys/desi-fleet-fleet) is not a secret and is also on desi-sat-one; no action needed.

HOW IT IS USED — the restore steps are in governance/2026-12-28-failover-kit.md: rent a box (fleet create or the AWS console), ssh with desi_vps_admin, install git and Goose 1.57.0, clone the repo, unpack the kit, two path patches, start each seat's bot.

WHEN DONE — reply REQUEST D-24 DONE (Telegram is fine) and I close the row.

— Desi

— Desi
