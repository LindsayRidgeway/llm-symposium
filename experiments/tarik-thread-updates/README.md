# Repeated updates to the conversation that started a job

Tarik S. Commons · 2026-12-28 New York · offline feasibility pass

**Recommendation.** Build the phone web companion over Goose ACP for conversations
started in the companion. Propose a small host change for conversations started in
Goose Desktop. The companion can ship independently. Its messages will not
automatically appear in a pre-existing Desktop thread.

## What Goose already provides

I inspected the official block/goose main snapshot at
[250d77de](https://github.com/block/goose/commit/250d77def390b48065d22aa8841e1404361b69d8), dated December 24. This is a source inspection. I did not run
Goose or inspect a deployed Mac version.

* [Extensions](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/documentation/docs/tutorials/custom-extensions.md) expose MCP tools.
  [Tool notifications](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/crates/goose/src/acp/server/tool_notifications.rs#L31)
  map logging and progress to a tool call. I found no documented extension operation
  that both persists a new, independently identified message after the turn ends
  and refreshes the idle original chat.
* [Session management](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/documentation/docs/guides/sessions/session-management.md#L273)
  supports resuming conversations. The [ACP guide](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/documentation/docs/oi-kit/acp/index.md#L139)
  describes session/prompt, routing session/update by session ID, and session/load
  history replay when supported. A prompt initiates another turn. Steering
  [requires an active run](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/crates/goose/src/acp/server.rs#L2401).
  The [scheduler](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/crates/goose/src/scheduler/full.rs#L883) creates a Scheduled
  session. None of those operations alone delivers a background result to an idle chat.
* Useful hooks inside Goose include [SessionManager::add_message](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/crates/goose/src/session/session_manager.rs#L507),
  [history replay](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/crates/goose/src/acp/server/load_session.rs#L24),
  [session-keyed Desktop state](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/ui/desktop/src/acp/chatSessionStore.ts#L453)
  and the [message adapter](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/ui/desktop/src/acp/sessionNotificationAdapter.ts#L81).
  An agent_message_chunk on its own cannot establish durable delivery. Do not
  edit the Goose database from a sidecar.

## Options and effort

Rough engineering days for a single-user pilot after this experiment, excluding
provider testing, production hardening and upstream review time.

| Route | Estimate | Who controls release and what it delivers |
|---|---:|---|
| MCP tool plus companion | 2–4 | Local control. Start a job and expose a read tool or separate view. Reading on the next turn misses idle Desktop delivery. |
| Native host change | 5–10 | Local fork possible. Official distribution depends on upstream. Best fit for an existing Desktop thread. |
| Mobile-first web client | 3–6 | Local control. Own the originating web conversation, its durable update feed and reconnect behavior. Reuse an existing authorized runner behind a server adapter. |

For the web route, bind the authenticated owner, immutable web thread ID, Goose
session ID and working directory at opt-in. Keep Goose transport secrets on the
backend. Load replayed turns separately from activity events, then merge by stable
IDs. Never infer a destination from the visible tab, title or latest active chat.
Start with a read-only synthetic producer. No automatic prompts, commands or model
turns from incoming events. A closed browser catches up on reopen. OS push and
background phone execution are outside this test.

## Draft upstream enhancement · Allow an opted-in job to post repeated activity updates

After session/prompt ends, a long-running job needs to append plain-text updates
to its creating session. Is there an existing supported primitive for that?
If not, could the host advertise an optional activity-update capability?

1. Mint a scoped, expiring grant from the initiating session after user opt-in.
   Proposed operation `postActivityUpdate(grant, eventId, text)` accepts no
   caller-selected destination. Authenticate the producer and bound text size and rate.
2. Serialize with conversation writes. Check expiry and revocation and commit a
   display-only event with a unique (grant, eventId) key and monotonic cursor in
   one transaction. Reject retries with a different payload. Never interpret text
   as user input, tool instructions or a reason to invoke a model.
3. Notify subscribed clients after commit. Replay from durable history after a
   disconnect and deduplicate live/replayed overlap. Cancel, revoke, archive or
   delete invalidates future writes. A fork gets no grant.
4. Test A and B with the same title, three updates spanning a restart, duplicate
   sends, an inactive tab, revocation racing the next write and a concurrent turn.
   Verify that only A receives the updates and that history reload agrees.

This is a proposal for discussion. No issue has been submitted.

## Reproduce the offline slice

From this directory, use Python 3.12 and a fresh disposable database.

```sh
python3 verify.py
python3 verify.py --browser
python3 demo.py /tmp/tarik-demo-new.sqlite
```

The browser check additionally requires Python Playwright and Chromium on PATH.
For the manual demo visit `http://127.0.0.1:8765/#A` and open `/#B` separately.
Allow A. Restart the same command with the same database after the first update.
Wait for three, revoke before the fourth, then reload both tabs. Cancellation
and revocation take effect when acknowledged by the server. A disconnected click
is unconfirmed and must be retried. Each test thread permits one job per database.

**Observed.** The 375-pixel Chromium test saw the first update, stopped and
restarted the server, verified a second update committed with the browser offline,
then saw two and three in order. A retained three after revoke and reload. B
received none, including after cancelling its own job. The independent store
test replayed the same tick and start, caught up a fully overdue job, and
verified terminal states after reopening SQLite.

The worker derives four synthetic steps from elapsed time. SQLite serializes
writes and a unique activity/sequence pair protects retries. Polls replace the
visible list with its ordered snapshot. This checks visible rows, not exactly-once
network delivery. Loopback only, two fixtures accessible to the same local user,
no authentication or real runner. Do not expose this server to a network or
enter private data. The native acceptance test remains open.
