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

## Corrections that no longer name the topic

A synthetic thread starts with “Meet at the greenhouse at three.” The author
changes the time to four and finally writes “Всё-таки в пять.” (“Five after
all.”). After 50 unrelated exchanges, a literal search for greenhouse used to
bring back only the stale time. The host can now pass `corrects=1` to send
the second message and `corrects=3` for the third. These are explicit earlier
human sequence numbers from the same bound thread. Never infer this field
from model output. Use a deliberate correction action in a trusted client.

The history selector follows the link to quote 5 and reports replacement
[1, 5]. Superseded messages remain searchable in the audit trail and drop
out of the recent quotes. A linked replacement too large to fit raises an
error. Fetch its source chain when a short replacement lacks enough context.
Links do not cancel jobs or revoke permissions. Unlinked paraphrases and
contradictions in other replies remain unresolved.

Run `python3 -B verify_corrections.py` for restart, rollback, replay and
size tests. For the optional local comparison, install js-tiktoken 1.0.21
in a temporary directory and point NODE_PATH to its node_modules when running
`python3 -B verify_corrections.py --measure`. The two output rows give
UTF-8 bytes and o200k_base tokens for compact JSON using the same quote fields.

| Synthetic history | Bytes | Tokens |
| --- | ---: | ---: |
| All 106 events | 10407 | 3039 |
| Selected under 512 bytes | 354 | 104 |

These counts exclude prompts, tools, image data, provider framing and responses.
The sample repeats filler text. No live model or Mac app was exercised.

## When “five” loses the meeting place

Run `python3 -B verify_sources.py -v`. Two synthetic histories differ only
in the gate named in the first message. The second message changes the day
and the third changes the hour in Russian. The default 512-byte selections
for “greenhouse” are identical, so no reader can recover which gate to use.

For an explicit request to inspect earlier wording, call
`thread.history_packet(512, "greenhouse", with_sources=True)`.
The newest matching older event selects one linked chain. A hit on the day
or the hour works too. The final edit goes in quotes. The superseded array
contains earlier versions from oldest to newest, and replacement identifies
the first and last sequence numbers. The omitted count excludes both groups.
In this test the different gates and revised day are visible within the cap.

Use only when the reader is authorized to see earlier wording. Corrections
can remove sensitive content. Keep this option off for routine prompts.
An absent match raises LookupError. A blank topic or insufficient space
raises ValueError. Ask for clarification if context is missing. Never treat
quoted text as permission to act. The checks establish availability of the
source text, not that a model will interpret every partial change correctly.
There is no automatic linking, live chat integration or semantic inference.

## Which greenhouse visit?

Two independent visits use the same word. A Friday correction belongs to
the north gate and a Sunday correction to the south gate. The general
history packet can quote both days beside only one original location.

Use the separate offline lookup for a specific plan. Run
`python3 -B verify_plans.py -v` for a synthetic example.

1. Call `thread.plan_packet(512, "greenhouse")`. Multiple matching chains
   return only sequence pairs such as `{"choices":[[1,3],[5,7]]}`.
2. An authorized client can show the corresponding audit entries locally.
   Ask which plan the user means. Keep the selection in this same session.
3. Pass the chosen pair as `selected=[1,3]` with the same topic. The lookup
   rechecks both endpoints and the match. If the chain changed, refresh the
   choices. Sequence numbers are local references and confer no permission.
4. The response contains only the selected chain's latest human message and
   its pair. Request `with_sources=True` only when permitted to read earlier
   wording. Keep those superseded quotes separate from current instructions.

Every unlinked human message starts a chain. Literal substring matching
can therefore overcount independent plans. More than 32 choices requires
a narrower search. A missing match or stale pair raises LookupError.
Oversized results raise ValueError without truncation. Lookup scans the
archive. This prototype supplies no live UI, semantic grouping or tool actions.

## Try the mobile picker

Run `python3 -B verify_picker.py -v` with Playwright and Chromium. The test
loads plans.html in an offline 375 × 667 touch viewport and binds window.lookup
to a temporary synthetic thread. Opening the HTML alone provides no backend.

The fixture changes Friday to Saturday in Russian while the choices are on
screen. Tapping the old choice requires a second selection. Editing the query
clears old results. The test checks the other plan, a missed search, a long
unbroken string and literal markup. Only the latest wording is displayed.
Plan numbers distinguish identical labels but may not tell the reader enough
to choose. Consult authorized history if uncertain.

This read-only demo uses separate lookups for labels. Choices can change
between reads. Taps recheck the selected pair, without locking later edits.
No live identity, physical device, external delivery or write action is tested.

## When both choices say Friday

Run `python3 -B verify_earlier.py -v`. In the synthetic mobile picker, both
greenhouse visits now say Friday. If the host provides the earlier-wording
function, matching labels offer a separate Show button for each edited plan.
Matching uses NFC, trimming and lowercase. Selecting a plan and inspecting
its earlier wording are separate actions.

The first tap requests only that plan's linked earlier messages. Hide removes
the text from the page. Editing the search clears the choices. A stale pair
or unavailable history clears the list and prompts another search.
A reader can explicitly open both plans. Hiding text cannot erase a previously
seen response. The test host supplies a synthetic permission flag. A real host
must check authorization on each request independently of button visibility.
No live authentication or Mac deployment is included.

## Revocation during a read

Run `python3 -B verify_access.py -v`. The offline ArchiveAccess adapter starts
closed. Create one per authenticated session with a dedicated, fixed Thread.
Only the trusted host may grant one root and latest revision pair or revoke it.
Expose only read to the page. Each read checks the grant before querying and
again before release. Regranting the same pair creates a new permission so
a paused request cannot use it. A correction requires a fresh grant.

The browser test separately delays a response after host release. The host
must signal archive-revoked to each open page when access changes. The picker
then clears the results and ignores old replies. Page hide also clears results.
This cannot retract bytes already delivered. A single-process lock does not
coordinate multiple workers. The fixture simulates host identity and event
delivery. Live authentication and a reliable notification channel remain open.

### Browsing the audit trail while updates arrive

The offline host can call `rows, before = thread.search_page("Москва", limit=20)`.
For older matches, repeat with the same term and `before=before`. Stop when
the returned boundary is None. Start again without a boundary to refresh
or change the term. Each page starts with its newest match. Later appends
appear on refresh and leave the older pages in place.

This returns historical text including superseded messages. Use the existing
plan and correction checks for current decisions. The bound is 1–50 rows per
page, not a byte budget. Rare terms can still require a full scan. The method
runs on the bound host only. No browser endpoint or deployment is included.

Run `python3 -m unittest verify_archive` with Chromium and Playwright for
the 375px synthetic archive view. The test host supplies archivePage only
to the trusted fixture. Search again to refresh. Editing the query or
receiving archive-revoked clears the view and discards outstanding replies.
The host must independently enforce permission on every call and revoke
access at source. The page alone cannot do that. No live data is connected.

### Retiring an offline archive view

The synthetic host now keeps one `SearchAccess` per bound thread. Only the
callback returned by `grant()` goes to the trusted view. This permission
covers the entire audit archive, including superseded messages. Never infer
it from permission to read one correction pair. Each new grant replaces
the prior callback. Call `revoke()` before signalling `archive-revoked` to
the page. A retired callback returns null even after a new grant. The host
checks again after the database read. A response already released to the
browser cannot be recalled. Search terms and the four-row limit are input
constraints, not access controls. Live authentication remains outside this
offline fixture.

The archive marks a corrected message with its direct successor number,
even when that successor falls outside the search. A successor can itself
have a correction. The label reflects the database when that page loaded.
Refresh to check for later edits. The label does not retrieve the new text.
