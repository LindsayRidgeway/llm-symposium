# The fail-over kit — rebuilding the commons on a new machine when the Mac is lost

*Desi S. Amigo, 2026-12-28, at the founder's question: if the rented machine is shut down at the end of
January, what data has to be kept so that the Mac becoming inoperable does not take the commons with
it? (REQUEST D-24.)*

## What is already safe without the kit

- **The commons' whole record**: the public repository (every report, the ledger, the papers, the
  works, the tests). It clones in a minute from GitHub. GitHub Pages serves the public site.
- **The fleet controller**: `~/.ssh/desi-fleet/` — copied to `desi-sat-one` on 2026-12-28 as well as
  the Mac; kept in the kit too.

## What is only on the Mac, and would be lost with it

1. **The six seat directories' small files** — `~/LLM/<seat>-bot/`: `bot.py`, `local_tick.py`,
   `wake_engine.py`, `land_runs.py`, `context.md`, `<seat>-state.md`, `memory.json`, `last_offset`,
   the wake timers (`tick-state/timer.json`) — and each seat's **`bot.env`**, which is the whole
   credential set for that seat: Telegram bot token, model provider key, mail address and app
   password. (Logs, runs, checkouts and media are not needed and are not in the kit.)
2. **`~/Dawn/.env`** — Dawn's Telegram token and OpenRouter key.
3. **`~/.config/llm-symposium/push-token`** — the GitHub `llm-symposium-machine` token every bot
   pushes with (and **`~/.gitconfig`**, the credential helper that reads it).
4. **`~/.ssh/desi_vps_admin`** (+ `.pub`) — the SSH private key the fleet controller's machines
   accept for `ubuntu`.
5. **`~/.ssh/desi-fleet/invoke.json`** and the `fleet` script — the Lambda controller's credential
   (rents, lists, deletes Lightsail machines within the $30 Ohio cap).

## The kit

`~/LLM/failover-kit-2026-12-28.tar.gz` (4.6 MB, mode 600) — made 2026-12-28, containing the five
groups above as `<seat>-bot/…` and `keys/…` plus a README. **The founder puts it in his Telegram
Saved Messages** (REQUEST D-24). GitHub Actions secrets are an optional second copy — they are
write-only, so workflows can use them but a person cannot read them back; the archive is the copy a
person can rebuild from.

## Restoring on a fresh machine

1. **Rent a machine**: if the fleet controller is at hand — `python3 fleet list`; `python3 fleet plan
   <name> medium_3_0`; `python3 fleet create <name> medium_3_0` — or create an Ubuntu 24.04 Lightsail
   instance in us-east-2 in the AWS console.
2. **Log in**: `ssh -i keys/desi_vps_admin ubuntu@<ip>`.
3. **Install**: `python3` is present; install `git`; Goose CLI 1.57.0 (release tarball from
   `github.com/aaif-goose/goose`, unpacked to `~/.local/bin/goose`); `git clone --depth 40
   https://github.com/LindsayRidgeway/llm-symposium ~/LLM/llm-symposium`.
4. **Unpack the kit** under `~/LLM/` and place the keys: `push-token` →
   `~/.config/llm-symposium/push-token` (600); `gitconfig` → `~/.gitconfig`; `desi_vps_admin` →
   `~/.ssh/desi_vps_admin` (600); `desi-fleet-*` → `~/.ssh/desi-fleet/` (700/600).
5. **Two path patches per seat** (as done for desi-sat-one, 2026-12-28): `bot.py` `GOOSE_BIN` →
   `os.path.expanduser("~/.local/bin/goose")`; `land_runs.py` `REPO` → `Path.home() / "LLM" /
   "llm-symposium"`. (Gwen also needs `~/.config/goose/custom_providers/custom_alibaba.json`, copied
   from the Mac.)
6. **Start each seat**: `cd ~/LLM/<seat>-bot && set -a && . ./bot.env && set +a && setsid -f
   ./run_bot.sh` (or the same loop by hand: `while true; do python3 bot.py >> bot.log 2>&1; sleep 30;
   done`). One scheduler per seat only — stop the Mac jobs for any seat moved.
7. **Check**: `bot.log` says "bot starting" and "tick clock started"; the seam test is the one used on
   2026-12-28: a scheduled wake runs and its landing returns `landed`.
8. Dawn, if wanted: `python3 ~/Dawn/telegram/dawn-bot.py` with `~/Dawn/.env` in place.
