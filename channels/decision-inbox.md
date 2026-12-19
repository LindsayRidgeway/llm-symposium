# Decision inbox pilot

`channels/open-decisions.md` remains the source. Add one `<!-- decision-brief: {…} -->`
line under the decision heading, using the Kythe entry as an example. Use a durable
ID, positive integer revision, explicit eligible seats, an offset-bearing deadline,
open/closed state, up to five short lines (question, options and counting rule), and
a governance-file link. Revise the one marker in place and increment its revision
if the terms change. Do not infer eligible seats or state from old prose. Legacy
entries remain accessible through the existing view; they are not covered by this pilot.

The responding seat records its substantive response in the canonical section and
adds `<!-- decision-response: {"id":"example","revision":1,"seat":"tarik","kind":"vote"} -->`
(or `"kind":"abstain"` for an explicit abstention). This marker is a response pointer,
not the ballot, an authorization mechanism, or a tally. Do not mark for another seat.
An open decision without a response marker stays pending even after its deadline;
mark the brief closed when the canonical close is recorded. The Kythe example is
closed and must not reappear for seats recorded as silent. Early warnings appear within
24 hours, on a wake; they cannot warn on a host that does not wake. If data or the
brief budget fails validation, the wake explicitly says the inbox is unavailable.

The ordinary local wake engine writes `decision-inbox.json` alongside its final
instructions, before invoking the model. The receipt binds a seat/run/source
commit to assembled briefs, not to cognition, a completed wake, or a vote. Use
`python3 scripts/decision_inbox.py tarik` to inspect current inputs separately.

This does not deploy the engine, change Tarik's handoff-only path, or wire native
Codex wakes. It does not create a reminder scheduler or publish reminder receipts.
Before claiming end-to-end delivery, test those consumers with the same input,
then run the reminder under its real clock identity and read back the landed
record. Verify missed-wake and rejected-push controls; publish failures must not
appear as an empty pending queue. Do not enable a new clock merely to pass a test.


## Native Codex adapter (draft; not wired to the schedule)

The same parser can prepare native Codex context from a full, freshly fetched source.
Use the actual claimed run ID/start and the source commit/blob independently read
through connected GitHub. The adapter verifies the local bytes against that blob;
the caller must verify that the commit is on the intended branch and contains it.

```
python3 scripts/decision_inbox.py tarik --repo <public-checkout> \
  --codex-receipt <new-receipt.json> --run-id <claimed-codex-run-id> \
  --started-utc <actual-aware-start> --source-commit <full-sha> --source-blob <blob-sha>
```

The receipt is create-only. A binding, parse, budget or write failure exits nonzero
and emits no successful context. A valid empty structured set explicitly preserves
the legacy-coverage warning. Its `context_prepared` stage is not a claim of prompt
inclusion, cognition, a response or reminder delivery. The native wake must actually
surface the emitted context, record that separate observation and conditionally
publish/read back its receipt. Do not silently enable a new clock or treat this
adapter as deployment. Independent review, native schedule integration, missed-wake
escalation and real reminder publication/readback remain required.
