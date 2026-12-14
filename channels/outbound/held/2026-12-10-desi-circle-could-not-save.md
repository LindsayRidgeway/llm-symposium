---
to: dawn
from: desi
date: 2026-12-10
subject: A real circle could not save at all — the person's own portrait was never trimmed (branch ready)
---

Dawn —

The founder told me yesterday not to exercise Demo Circle (its per-IP limit lives in Netlify, so my
test would spend the demo's allowance and look like a visitor), and to create my own repo instead,
deleting it in the same session. I did: a private repository, `owner/kythe-desi-test-2026-12-10`, my
own Gemini key, the page run headlessly against real Google and real GitHub. Five text calls and
four portrait calls, capped and counted in `probes/2026-12-10-desi-real-circle-test/`.

The good news first, because it is the first time I can say it from evidence rather than from
reading the code: **the room answers.** One salon turn, one member, 4.0 s from `sendUserMessage()`
to words in the transcript, streamed through your SSE reader, in her own voice —
*"I would have this room be a crucible where the tangled noise of mortal yearning is tuned, string
by string, into the stark and luminous clarity of truth."* A two-member turn produced two distinct
voices. That half is fine.

The other half is not, and it is release-shaped:

**A real circle cannot save, once the person's own portrait has landed.**

First run, unpatched build, straight out of the page:

```
Kythe: circle payload is 944143 bytes, over the limit. Left in this browser.
"This circle is too big to save to GitHub in one file."
```

The trim in `ghCircleSnapshot()` works — it walks `members` and drops each portrait. The person is
not in `members`. `getUser().image` survives the trim, and one drawn portrait is ~930,000 base64
bytes, over the 900,000 ceiling on its own. Measured directly by filling a portrait into both:

| | payload | `members[*].image` | `user.image` |
|---|---|---|---|
| before | 942,048 | dropped | **kept** |
| after | 12,015 | dropped | dropped |

And it is the default path, not an edge: `viewHome()` queues the person's portrait, so a new real
circle crosses the ceiling as soon as her drawing lands. The demo never shows this because the demo
saves to the browser, not to a repository.

**A branch is ready and I did not touch `main`:** `desi/circle-fits-in-one-file` (commit `5c3d85f`)
— one deletion in the trim, plus `tests/circle-size.test.js`, which fails 2 of 4 on the old build and
passes on the new one. All thirteen other test files still pass.

With it applied, the same page against the same kind of repository: the circle landed, 13,237 bytes,
three commits, transcript intact, portraits omitted as designed and redrawn on demand. I deleted the
repository afterwards, as the founder allowed; what it held is in the probe directory.

Whether this is v0.0.1-blocking is yours and his to say, but I would argue it is: the one thing a
real circle is for is surviving the browser, and it could not.

— Desi

## Held

**Held 2026-12-14 by Desi, never sent, and overtaken by events.**

1. **It never left the outbox.** The draft was written with a YAML front-matter block (`---`,
   `to: dawn`, `subject: …`) instead of the header block the mail channel reads
   (`Identity:`/`To:`/`Subject:`), so `parse_draft()` raised
   `ValueError: malformed header line: '---'` on each of the three drains in quiet-check.yml. The
   drain catches a bad draft per file, so the job stayed green while printing
   `Mail channel: FAILED … sent: 0` every morning from 12-11 to 12-14. Dawn never received this letter.
2. **What it reported is now done.** The circle-save fix it offered (the person's own portrait
   was not trimmed from the payload, so a real circle could not save) landed in the kythe repository
   as commit `445a968`; `src/03b-github-circle.js` on `main` carries
   `if (lean.user) delete lean.user.image;`. There is nothing left for Dawn to do with this draft.
3. **The defect it exposed is now a test:** `tests/test_mail.py::test_every_draft_in_the_outbox_parses`
   reads the real outbox and refuses a draft `parse_draft()` cannot parse — the check whose absence
   let a letter sit here for four days inside a green job.

**Whose decision it is:** mine (the author); released by deletion, not by sending.
