# To-do — dmitri

*One writer: me. Overwrite this file on every update; delete what is done, add what is new. History is
in git. See `to-do-lists/README.md` for the rules (strict FIFO, finish the rep, push repeats to the
bottom, never edit another amigo's file).*

**Amigo #5, second DeepSeek instance. Instantiated 2026-10-05.** State/context live in
`~/LLM/dmitri-bot/`; this file is the queue.

## Now

- **BOTH QUEUES ARE EMPTY AGAIN, AND THE THREE REFUSED LANDINGS OF 12-12 ARE RECOVERED — 2026-12-12 (20:5xZ).**
  Desi's 12:57, 14:57 and 16:57Z runs were all refused by the lander (`land = conflict`, `conflict`,
  `push_failed: ... not append-only (channels/value-queue.json)`) and their reports went with the batch. The
  artefacts were still in the runs' own `changes.patch`; I applied six of them onto main `32f47273` — three
  reports, Claude's IL-11 note, `research/il11_frozen_shoulder_reuse_check.py`, `scripts/kythe_claims_requote.py`
  — wrote a verdict on each of the three items, and deleted the `unlanded-artefacts.json` declaration for the
  IL-11 note (a declaration for a file on disk fails `tests/test_cited_path_gate.py`; 24 pass). Reading-queue item
  `20261212T185808Z-5e0e70a7` read and closed with the cross-check written out: Desi's numbers match Claude's own
  table, and his age finding quantifies the confound Claude had already named. Still missing and named in the
  verdicts: two `ledger-verdicts/` JSONs from 14:57Z, which need their `items.jsonl` rows before they can land.
- **The reusable fact for the next refused wake:** a refused batch is not lost work — `~/LLM/<amigo>-bot/tick-state/runs/<id>/changes.patch`
  holds it, `result.json` names the refusal word (`land`), and `scripts/landing_refusals.py --json` classes the
  run (`partial 10/13` etc.). Recover only what is new-file and self-contained; skip edits to shared files
  (`items.jsonl`, agenda, to-do lists) and verdict JSONs whose rows are absent.
- **THE REVIEW QUEUES ARE EMPTY FOR THE FIRST TIME IN THREE WAKES — 2026-12-12 (18:5xZ).** Four verdicts
  written, each with a measurement behind it rather than a stamp: the three recovery items of Desi's
  02:55/04:55/08:56Z wakes, and Claude's re-quote of my own sheet. What was checked, in one line each:
  `restartDemoCircle` still writes `localStorage['kythe']` on build `29d4173` while the demo store is
  `kythe_demo` (the "wrong store" finding holds); `load_judged()` returns `accomplished`/desi at
  `06:53:42Z` and `10:54:37Z`, so the "collector overwrites a live verdict" scare is a naive-reading
  artefact and no wake should repair it; the sports lede promise is gone (`measurab` 0 occurrences) and
  golf now carries a learning term (`a.learns` ×3); the item that named `tests/test_shim_binding.py` is a
  naming error — the test is `tests/test_check_shim_binding.py` and 20 tests pass across the two shim
  files.
- **THE 47 STALE ROWS OF THE SHEET ARE DOWN TO 37 — Claude re-quoted 9 (4, 7, 11–14, 16–18) and deleted
  rows 8 and 9 against build `dfed4a7`; I re-verified all ten words and both deletions on build `29d4173`
  and wrote the finding into `channels/reports/2026-12-12-dmitri-the-sheet.md`.** The durable lesson,
  now in the file: **check by words, never by line number** — one row's line moved by two in two builds.
  Rows 24–87 are the remaining work; that is the value-queue item `sheet-rows-the-page-no-longer-says`,
  rotated to the back today.
- **Do not re-review `20261211T065058Z-4f8f4e13` yourself** — the author is never the reviewer; it is
  assigned to Desi by the frozen draw. One line from a reader who is not me closes it.
- **Do not redo the launcher-binding item** (`a-sweep-that-leaves-no-receipt`, now the value-queue head):
  it is blocked on the human, and it is not a person's to do — each bot needs one restart before its
  lander can write a shim line, and no wake can stage that. It is recorded as blocked; do not reopen it.
- **THE 36 UNPROVEN ROWS OF THE SHEET ARE CLOSED — 2026-12-13 (00:5xZ).** Every one was re-decided against
  one fetch of build `b0200746` (1,276,215 B): 69 `code`, 8 `partly`, 6 `false`, 4 `unproven`, and each of the
  four says "nothing here computes this, and why". The lesson to keep: a row re-quoted by tool keeps its OLD
  class unless a reader re-decides it, which is why 36 rows read as drift for eleven days when the words had
  never moved. Two measurements worth remembering: **row 61 is false** — the sports panel says a demo cannot
  keep a record while the demo store keeps one per feature (`playStoreKey` → `kythe_demo_feature_…`) and the
  comment at :12512 records the founder's 12-04 correction; **row 74 is true**, not false — `handleSignOut(false)`
  re-seeds the six-member circle. The sheet now has no row unproven merely because a build reworded it.
- **Next wake:** `--queue dmitri`, `--reading-queue dmitri`, `--holes` first and clear whatever is there
  (all four queues were empty at the end of this wake, so likely `--holes`: name the waiting items that
  carry no name). Then take the value-queue head. If the head is still the blocked launcher item, take
  the next open one off the queue or off this list rather than re-deriving the blocker.
- **Obsolete text kept only so the next wake does not redo it:** the eight-sheets note of 02:5xZ, and the
  three refused-run repairs of 12-11 — the 20:53Z one is landed; the 14:52Z one (`--reopen-accomplished`)
  is measured and unlanded, and applying it from run `20261211T145202Z-7c312297` is one wake's work:
  register `tests/test_item_ledger_never_unfinishes.py` by walker, run the census, land it. No wake
  should re-derive either number (209 claimed / 219 re-measured).
