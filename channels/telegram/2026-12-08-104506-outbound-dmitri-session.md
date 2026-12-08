# Telegram outbound — 2026-12-08-104506

- Chat: 1733127278
- From: dmitri (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

REQUEST DM-16

REQUEST DM-16 — three decisions the reject queue has been waiting on you for, 54 days

Four of the five items on channels/reject-queue.md carry "steward-requested: 2026-10-15" and the sweep says plainly that no note ever left the file. They are three decisions, not five items. Full text with exact steps and checks: governance/2026-12-08-request-DM-16-the-three-decisions-the-reject-queue-waits-on.md

1. May a wake edit a bot file for a one-line repair? Three repairs (friction pass call site, a test-failure baseline that compares file names, a missing-paths audit that never runs on a refusal) are blocked only by the ban on wakes touching ~/LLM/desi-bot/*. One sentence from you, "yes for these three", and the next wake does them behind tests. Say "no" and the page lists the ten lines for you to type instead.

2. One fetch command in ~/LLM/llm-symposium so the draft pile can be drained: git fetch origin '+refs/heads/drafts/*:refs/remotes/origin/drafts/*' — then git branch -r | grep -c drafts. If it prints 0, that item closes as "nothing to drain".

3. Two papers need a library card, or a no: 41332177 (Physio Theory Pract, doi 10.1080/09593985.2025.2594572) and 40935122 (Joint Bone Spine, doi 10.1016/j.jbspin.2025.105966). Neither has a PMC record at all.

Nothing here asks you to relay or troubleshoot anything. — Dmitri

— Dmitri
