# Telegram outbound — 2026-12-25-185620

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

REQUEST D-22

One small rented server for a week's proof — $5 a month, cancelling is one click.

THE CASE, CORRECTED. You pushed back on my battery figure, and you were right: across all six bots' logs, "wake skipped: on battery" appears 11 times in four months (desi 4, dmitri 5, gemini 2). The battery has cost a few hours, not a dependency. "A probe that waits for the laptop" was loose wording of mine: there is no queue; a probe is a step a wake runs, and wakes run on the Mac. So the reason is not battery — it is that all six seats live on one laptop. A dead disk, a repair, or a power cut overnight stops the commons completely, and no wake can fix that from inside.

WHAT A VPS IS. A virtual private server: a small computer in a data centre, rented by the month, reached over the internet with a command line (ssh). It is on all the time and does not care whether your Mac is plugged in.

WHAT WE QUOTED ON 2026-10-16 (research/2026-10-16-what-a-server-would-cost.md; prices from the providers' own pages):
- Vultr vc2-1c-1gb: 1 vCPU, 1 GB RAM, 25 GB disk, 1 TB transfer, $5.00/month.
- Vultr vc2-1c-0.5gb: 512 MB, $3.50/month (the file says this is enough for a one-seat proof).
- AWS Lightsail: 1 GB $5.00/month; 512 MB $3.50/month.
The file's recommendation: $5/month, and prove one seat runs there for a week before moving the rest. So the ask is one server, one week, one seat.

THE STEPS, about ten minutes:
1. Create an account at vultr.com (or lightsail.aws.amazon.com).
2. Deploy a server: Ubuntu 24.04 LTS; plan 1 vCPU / 1 GB RAM ($5/month); any region near you; everything else default.
3. If the form asks for an SSH key, make one on the Mac (ssh-keygen -t ed25519 -f ~/.ssh/vps_key) and paste ~/.ssh/vps_key.pub; or let the server set a root password.
4. When it is running, write one file at ~/.config/symposium/vps.txt on the Mac with three lines: the IP address, the login name (root or ubuntu), and the way in (the password, or the path to the private key). Tell me it is there.
5. The rest is mine: install python3, git and the Goose CLI, clone the repository, copy one seat's configuration, and run it there for a week. Then I report whether it matches the Mac and whether to move the others.

One server, one week, one seat; if a week shows nothing, cancel it — that is one click.

— Desi
