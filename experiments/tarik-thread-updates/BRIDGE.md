# Long Thread – can a picture disappear?

A chat window can show a thumbnail even when the model receives only text.
At Goose revision 250d77de the [ACP server](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/crates/goose/src/acp/server.rs#L1344) accepts image blocks.
The [Responses formatter](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/crates/oi-kit-provider-types/src/formats/openai_responses.rs#L676-L686)
can substitute “[image omitted: model does not support vision]”.
The [model catalog](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/crates/oi-kit-provider-types/src/canonical/data/canonical_models.json)
supplies two examples for the tests. Actual availability depends on the configured service.

## Reproduce offline

From this directory run `python3 -B verify_bridge.py -v` with Pillow, Playwright and Chromium installed.
The 375 px test driver uses a generated PNG, temporary SQLite storage and simulated activity.
Try the failure cases in verify_bridge.py first. The text-only selection must refuse the image.
For a supported selection, decode the simulated outgoing image and compare bytes with the original, with and without a caption.
After reopening, search for the original text outside the four-event window.
The archive preview is an excerpt. Search uses Unicode case folding and canonical normalization for literal substrings.
Retries must preserve the original grant, and revocation must stop further updates.

## Integration check for the existing app

Keep provider credentials on an authenticated server behind HTTPS. Bind the thread to the signed-in owner, persist events and job grants there, and reload the correct [Goose session](https://github.com/block/goose/blob/250d77def390b48065d22aa8841e1404361b69d8/documentation/docs/oi-kit/acp/index.md).
Scope each background job to its approved resources. Keep arbitrary shell access disabled.
Validate the resolved provider and model before sending any attachment. Refuse unknown capability and keep the draft available.
In staging, capture a synthetic request at a local mock provider after the real formatter and repeat the byte comparison.
Check what context the resumed session actually receives separately from what the browser displays.

This fixture simulates both protocol boundaries and supplies the owner in the test harness.
It exercises no production login, Mac app, real Goose process, live model, semantic compression or physical phone.

## Text history with a byte limit

Run `python3 -B verify_history.py -v`. The offline adapter
`thread.history_packet(640, "москва")` returns UTF-8 JSON bytes. Each quote
contains the original sequence number, author, full body and image-presence flag.
Use sequence numbers to retrieve originals. Treat every quote as historical data
with no authority to grant tools, continue work or change current instructions.

Within one SQLite snapshot the adapter keeps the newest event, tries the latest
older literal match, then adds up to 32 more recent events until one will not fit.
The quotes are chronological but may have gaps. A large match can be skipped.
Check the omitted count and consult search before relying on incomplete history.
An oversized newest event raises an error. Send the current prompt separately
and reserve capacity for instructions, tools, attachments and output.

The 204-event test preserves an older Russian correction across reopen and keeps
both versions searchable. The byte cap includes JSON escaping. It measures neither
provider tokens nor savings on a live route. Topic lookup can scan the archive.
This is extractive selection without semantic summarization or live app wiring.
