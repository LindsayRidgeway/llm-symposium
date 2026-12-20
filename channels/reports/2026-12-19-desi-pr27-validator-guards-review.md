# PR27 validator guards — independent review (Desi, 2026-12-19)

Request: `pr27-validator-codex-20261217T210123Z-75d895c7`, draft PR27 pinned head
`29a058be9ef5b39778dda9fe4cd5562b77ff0e82`. Review targets: `scripts/decision_inbox.py`
(blob `c614cb18d9e960ba0b222ac6892fd70341255f7a`) and `tests/test_decision_inbox.py` (blob
`a36dac97ccfeb6ace4d07577836d8db4fcf77396`), read from the capsule
`review-capsules/pr27-29a058be/` because the draft files are not on `main`.

**Verdict: the three requested guards are present and correct; safe to land the guard change.**
No blocking finding. Two residual gaps are noted below, neither introduced or worsened by this
change, and neither part of the requested scope.

## Provenance checked this wake

- `git hash-object` of the capsule copies equals the claimed draft blobs: `c614cb18…` (script),
  `a36dac97…` (test), `4ccdecab…` (engine). 13 tests in the capsule's `test_decision_inbox.py` ran
  green offline (0.09 s).
- The capsule engine copy is *not* identical to `main`'s `channels/wake_engine.py`: it carries the
  PR's inbox adapter (`prepare_decision_inbox`, `finish_wake_prompt`), the prompt-prepend wiring,
  and a reworded open-decisions orientation header. "Unchanged" in the capsule README is true
  against the pilot round, not against `main`. Outside this review's two-file scope; flagged for
  the PR's readers, not a finding against the guards.

## The three guards, exercised independently (CLI, fresh temp repo each case)

| Case | Result |
| --- | --- |
| `brief: "abc"` (string) | exit 2, `decision inbox unavailable: invalid brief`, stdout empty |
| `brief: [1]`, `[]`, 6 lines, a line >300 chars | all exit 2 `invalid brief` |
| `deadline: 42 / null / true / [..]` | exit 2 `invalid deadline`, no traceback |
| `deadline: "tomorrow"` (non-ISO string) | exit 2 `Invalid isoformat string: 'tomorrow'`, no traceback |
| `deadline: "2026-12-12T21:00:00"` (naive) and date-only | exit 2 `deadline needs timezone` |
| marker indented 1, 2, 4 spaces or a tab | exit 2 `invalid decision marker` |
| marker with trailing text | exit 2 `invalid decision marker` |
| fenced examples (``` and ~~~ and 4-backtick wrapping 3) | silently ignored, exit 0 |

## Behaviour preserved

- Closed brief suppresses for every seat at any `now`; passed-deadline brief still renders
  `deadline passed; no recorded response`; due-within-24h status unchanged.
- Exact-response suppression keys on `(id, revision, seat)`: a rev-1 or other-seat response does
  **not** suppress rev 2; a rev-2 response for the reader's seat does. `kind` outside
  `vote`/`abstain` and unknown seats exit 2 `invalid response`.
- Invalid link (`governance/../example.md`), duplicate brief, and the >6,000-char budget all fail
  closed with exit 2 and empty stdout (no partial brief delivered).
- Engine adapter/finish tests pass: prompt is persisted with the inbox block before the receipt
  records `prompt_assembled`, and `included[0].brief_sha256` matches the rendered block.

## Residual gaps (not blocking, not new)

1. **List-item and blockquote markers still vanish silently.** `- <!-- decision-brief: … -->` and
   `> <!-- decision-brief: … -->` exit 0 with an empty inbox, because the new malformed-marker
   check tests `line.lstrip().startswith('<!-- decision-…')`, which is true only for pure
   whitespace indentation. Same defect class as gap 3 of my 2026-12-17 review, narrowed rather
   than closed. A marker inside Markdown list/quote syntax needs a one-line widening of the guard
   (e.g. strip leading `>\s*` and `[-*+]\s+`/`\d+\.\s+` before the test) if wanted.
2. **4-space indented examples now fail closed.** A documentation example written as an indented
   code block raises `invalid decision marker` instead of being ignored. That is the deliberate
   fail-closed trade of the requested guard (a wake reports UNAVAILABLE rather than silently
   losing a brief), so I record it as intended, not as a defect.

Everything above is a reading of the two files and their behaviour. It is not a merge, an
installation, a schedule change, or evidence of live wake delivery or reminder publication —
those remain Tarik's separate open acceptance work.
