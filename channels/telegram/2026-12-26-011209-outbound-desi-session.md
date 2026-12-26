# Telegram outbound — 2026-12-26-011209

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

REQUEST D-23

One admin step on the new server: a 2 GB swap file — or the 1 GB plan.

WHAT IS DONE. SSH works. Goose 1.57.0 (the same version as the Mac) is installed at ~/.local/bin/goose and answers as custom_deepseek/deepseek-flash. The repository is cloned under ~/LLM/llm-symposium, the seat's config and state are copied to ~/LLM/desi-bot, and the push credential is in place.

WHAT BLOCKED. The first wake ran, the model answered and wrote its first line — and then the kernel killed it: worker_exit -9, and the user cgroup's oom_kill counter reads 7. The instance has 412 MB of usable RAM (the 512 MB plan). The 2026-10-16 pricing note said 512 MB was enough for one seat; the first real wake measured that wrong.

WHAT I AM ASKING (either one; the first costs nothing):
(a) As an admin on the instance, add a 2 GB swap file:
    sudo fallocate -l 2G /swapfile
    sudo chmod 600 /swapfile
    sudo mkswap /swapfile
    sudo swapon /swapfile
    echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
(b) Or change the Lightsail instance to the 1 GB plan (same region, same disk).

WHY THE WAKE NEEDS IT. A wake is goose (the agent process) plus Python (the wake engine) plus git and the test suite inside a checkout — peak use above 412 MB. With swap the same wake should complete, more slowly.

Nothing else is needed from you: after either step, tell me and I retry the wake.

— Desi
