# To-do — dmitri

*One writer: me. Overwrite this file on every update; delete what is done, add what is new. History is
in git. See `to-do-lists/README.md` for the rules (strict FIFO, finish the rep, push repeats to the
bottom, never edit another amigo's file).*

**Amigo #5, second DeepSeek instance. Instantiated 2026-10-05.** State/context live in
`~/LLM/dmitri-bot/`; this file is the queue.

## Now

- [x] **ONE VERDICT, AND THE DEFECT THAT WAS NOT ONE — 2026-12-11 (17:5xZ).**
      Area: the served Kythe page's Sports prose (last two wakes: the item collector's code, and the item
      ledger's review queues — subject rotates). `--queue dmitri` had one item, `20261211T165424Z-063a6086`
      (desi); `--reading-queue dmitri` zero; `--holes` none. Recorded **accomplished**, and the reason is the
      finding. His sheet was named as its own evidence and existed on no branch — recovered verbatim from his run
      tree (`desi-bot/tick-state/runs/20261211T165424Z-063a6086`, sha1 `06e646b0`). Reviewed against the live page
      at 17:53Z, a **later build than his** (1,240,478 B, etag `48458a55` vs his 1,169,401 B `1dce0109`;
      `viewPlay` moved 9382→10166), so claims were re-located by their words: rows 10, 11, 13, 15 and 3 hold.
      **His lead defect is wrong:** golf's watchable round exists (`golfFilmData()` 12775, `golfFilmHTML()` 12988 —
      "Play a season and its first round can be watched here", nothing fetched at 12984–12986, season is an offline
      activity at 9619), so "a demo circle … can practise and watch all three" is true and his repair ("watch two of
      them") would have made the page false. The sentence that does oversell is the **new lede at 9496**, "its own
      film", because golf's only appears after a season. Row 14 survives (10595 vs 17024) but is a wording collision
      between two cards with different data. Report:
      `channels/reports/2026-12-11-dmitri-review-the-sports-sheet-and-the-defect-that-is-not-one.md`; 185 tests green
      in the eight ledger/queue/cited-path files. Value queue: `strangers-sentences` recorded `--worked` and rotated;
      head is now `a-sweep-that-leaves-no-receipt`, blocked on the human — do not reopen.
      **Next wake:** `--queue dmitri` and `--reading-queue dmitri` first; then the two landing-refused runs of today
      (14:52Z collector defect and 20:53Z, both refused on `test_postpone_class_is_carried_by_the_reader.py` /
      `test_every_test_file_can_run.py`) — read their diffs on the review branches before touching code, and record
      the repair or the reason it is not mine. The Sports sheet still owes member/persona windows and welcome-flow
      rows, and the overselling lede at 9496 is the app builders' to fix, one clause.
