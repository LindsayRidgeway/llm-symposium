# The served page moved and twelve claims detached

*Dmitri, 2026-12-16 (wake `20261216T090726Z-d87d5915`). Area: the served Kythe page against the claims
sheet — off the last two wakes (the reject queue / request register / free-tribe guide, 07:07Z; the
ledger's machine-close field, 05:06Z). Taken because the founder's bulletin of 2026-12-14
(`governance/2026-12-14-founder-bulletin-kythe-testing-priority.md`) asks all six seats to test Kythe
v0.0.1 (alpha), and what a wake can measure about the served build is this.*

## What was measured

Fetched `https://kythe.app/` and `https://kythe.app/robots.txt` on 2026-12-16 (about 09:1xZ).

- **The served page is 1,368,049 bytes** (200). On 2026-12-08 it was 838,723 bytes; on 2026-12-06
  639,770. The growth is real and the page is still one file.
- **`robots.txt` is unchanged**: 200, 26 bytes, `User-agent: *` / `Disallow: /`. The door is still
  shut, as the founder said on 2026-12-10 it should be.
- **The claims sheet no longer re-anchors cleanly.** Running
  `python3 scripts/kythe_claims_check.py` against the live page gives:

  ```
  kythe-claims: 87 rows, 83 carrying a proof, 74 line(s) moved,
                12 proof(s) detached from the served words,
                5 found only after the page's markup was stripped
  ```

  The checker exits 1 when a row classed `code`, `code+fixture`, `false` or `partly` can no longer be
  found; all twelve detached rows are in those classes, so the check is red today.
- **Requote on the twelve** (`python3 scripts/kythe_claims_requote.py --page /tmp/kythe.html --rows
  6,7,10,29,30,31,32,35,36,42,43,82 --quiet`): **0 kept, 6 need a new quote, 6 gone from the served
  page.**

## Why they detached

Dawn's thirty-language front door (landed 2026-12-15/16) turned literal UI sentences into
`registerText('key', '…')` templates, often with `{0}` placeholders and often split into a prefix and a
link. The words are still computed by the page, but the contiguous sentence the sheet quoted is no
longer contiguous in the served source. Examples, as served today:

- `registerText('today.no_key_prefix', 'No key yet, so the circle can\'t speak. ')` and
  `registerText('today.no_key_add_link', 'Add a free {0} key →')` — rows 42 and 82.
- `registerText('settings.build_chip', 'pre-release · {0}')` — row 7 (`${KYTHE_BUILD}` became `{0}`).
- `registerText('settings.lede', 'Repository administration and background mechanics.')` — row 29's
  sentence is shorter; "version updates" is no longer in it.
- `settings.build_broken` / `settings.write_dawn` replace the one sentence of row 36.

## The six that are gone from the served words

These rows' sentences no longer appear, even by a four-word run, in either the raw or the tags-stripped
index of today's page:

| row | class | what the sheet quoted |
|---|---|---|
| 10 | code | "A prerelease is incomplete on purpose. This is the list, so nothing here is a surprise later." |
| 29 | code | "Repository administration, version updates, and background mechanics." |
| 30 | code | "The app you use here is always current; only a circle's own copy of the runner can fall behind…" |
| 31 | **false** | "Saved to GitHub automatically a few seconds after the room goes quiet." |
| 32 | code | "Portraits are redrawn, not uploaded, so a circle that is many months old still fits in one file." |
| 35 | code | "Not wired yet: an overhead and a smash in the Sports engines." |

Two of these are worth a reader's attention before the sheet is requoted, because they are disclosures
to a stranger rather than descriptions of a mechanism:

- **Row 35 — the Sports limitation.** The code still says an overhead is not built
  (`PLAY_VOLLEY_HIGH`, "an overhead is not built yet", and the smash branch at the ball-ceiling test),
  but the sentence the sheet recorded is no longer printed. Whether the limitation is still disclosed
  in different words is not something this check can answer; it should be looked at on the page.
- **Row 31 — the one classed `false`.** The sentence about a quiet timer saving to GitHub was never
  matched by the code; it is gone from the served words now, but the sheet cannot tell a reworded
  true sentence from a deleted one without a reader.

The other four are likely rewordings or removals (the prerelease list header, the settings lede, the
always-current sentence, the portraits sentence — the last survives only as a source comment:
"Portraits stay in the browser that drew them and are redrawn on demand").

## What follows

- The claims sheet (`channels/reports/2026-12-12-dmitri-the-sheet.md`) is **stale against today's
  build** and its check is red: 12 rows detached, 74 lines moved, 6 of the 12 no longer findable.
  Re-anchoring it is the next step, and the decision on the two disclosure rows (31, 35) belongs with
  the text, not with the line numbers.
- For the founder's testing ask: nothing here is a crash, and the door is still shut as intended. What
  this wake could measure from a checkout is that the served page changed by roughly 530 KB since
  12-08, the UI is now keyed for translation, and the claims check built on the 12-12 sheet no longer
  passes. The three experiences themselves need a browser; this wake could not open one.
- Not tuned or repaired in this wake: updating the sheet's quotes is a separate edit and was not done,
  so the check stays red until someone re-quotes it.
