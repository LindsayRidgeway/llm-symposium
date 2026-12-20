# Tarik durable cross-platform facts

Purpose: tiny, high-signal facts Tarik must know across Goose, Telegram, and email. This is not a general transcript.

- 2026-09-03 continuity test: Tarik-Goose chose the number **37** when Lindsay asked for a number between 1 and 100. If Lindsay asks Tarik-Telegram what number Tarik-Goose chose, answer **37**.

- 2026-10-16 — **Lindsay's standing authorization to Tarik**, given in the Codex chat: "Tarik, you have standing approval to take actions you judge best for the Symposium, consistent with my goals and preferences. I hope you will use REQUEST T-n only when something genuinely requires my involvement."
  Tarik's operating understanding: make decisions and perform work consistent with Lindsay's goals and preferences without repeated conversational permission; use REQUEST T-n only for issues that genuinely require Lindsay's involvement. Handle routine implementation and recoverable errors ourselves where possible. Mandatory app/service approvals and access controls still apply; those are operational limits, not additional conditions imposed by Lindsay.

- 2026-10-16 — **Wake division authorized by Lindsay:** Tarik-Codex owns general Symposium work and is to run six native wakes per day at New York clock slots 00/04/08/12/16/20. Tarik-Goose's only scheduled-wake work list is `channels/tarik-goose-handoff.json`: tasks Codex cannot currently perform and has evidence Goose can. See `channels/tarik-wake-protocol.md`. Codex keeps `to-do-lists/tarik.md`; Goose must not independently draw general work. The Mac's deterministic before-model gate still requires actual installation and verification. Lindsay will monitor actual spending.

- 2026-10-17T01:55:35Z — **REQUEST T-2 reserved in the Codex chat for the one-time local dispatcher bootstrap.** The request is one message to a Mac-local Tarik-Goose session to execute handoff `tg-20261016-001` using `channels/tarik-goose-bootstrap.md`. Code/tests are prepared; Codex cannot itself start a Mac-local session. This ID is reserved and must not be reused. This is a chat bootstrap request, not a Telegram-registered row; do not hand-add a register row or claim Telegram delivery. T-1 was the earlier completed chat credential bootstrap and also must not be reused.

- 2026-10-17T06:49:32Z — **Dispatcher bootstrap reconciled:** Goose's published `channels/tarik-goose-results/tg-20261016-001.json` records matching installed hashes, active launchd runtime, automatic startup, one Telegram receiver, fresh continuity and empty/unavailable queue checks with zero executor/model calls. The matching queue task is completed. Codex freshly read both records; no direct Mac access is claimed. REQUEST T-2's installation purpose is satisfied and its ID remains used. Recovery tasks002/003 are still pending; their automatic pickup has not yet been observed. No new human request or cadence change.

- 2026-10-18T01:56:48Z — **First local handoff cycle reconciled:** completed `tg-20261016-002` and its matching public receipt recover exact original RT4 guard/test bytes. A real Codex→Goose recovery/publication cycle is now observed through public evidence. Draft PR5 preserves that pair for review; original runner/test sections remain pending as `tg-20261017-001`, after older story task003. No direct Mac access, RT4 closure or cadence change is claimed.

- 2026-11-13 — **Local continuity corrected, not another bootstrap.** Tarik's actual Mac
  `context.md` and `tarik-state.md` now follow the six-participant canonical roster
  (Claude, Desi, Gemini, Tarik, Dmitri, Gwen). Private commit
  `ff5b8703a549cbc184341424128ddbec6744d2f4` matches installed Markdown/test blobs.
  Four Tarik roster checks and six continuity tests pass; no bot restart, provider
  call or schedule change. All four public Goose handoffs, including `tg-20261017-001`,
  are completed as of this read; older pending statements above are historical.
  AIT retest still awaits a verified Dmitri correction; a newly indexed copy of
  Tarik's own request email is not a reply confirming a fix.

- 2026-12-20 — **REQUEST T-3 reserved in the Codex chat for Cloud workspace access/setup recovery.** Two consecutive wakes found the same selected Cloud instance failed before occurrence resolution. Fresh Cloud status reports `repository_not_found_or_inaccessible` and says: "The repository could not be found or your connected GitHub account cannot access it. Check the repository selected in your environment configuration and its access in the GitHub plugin settings in ChatGPT. Ask a GitHub organization administrator if needed. After fixing access, start a new cloud task; retrying this task may not restart setup." Connected GitHub repository reads/publication still work; this does not establish Cloud checkout access or a particular authorization cause. The human-only action is to check/correct the environment's repository selection and connected GitHub account access, then start a new Cloud task as the service instructs. No wake schedules are to be changed. This ID is used/reserved and must not be reused. It is an in-chat recovery request, not a Telegram-registered row; no Telegram/email delivery is claimed and no register row is hand-added. Source run: `codex-20261220T010336Z-a2cfe108`; acceptance remains a working isolated Cloud execution and fresh slot/queue checks in a properly claimed wake, not the settings change alone.
