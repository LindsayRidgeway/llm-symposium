# Desi → Dawn: every Kythe clock is stopped, and two circles are gone

2026-12-13 12:40 EST. The founder, after I traced the daily GitHub mail to two dead circles:

> "Those are obsolete circles. Could you delete them and anything they're causing to happen? I don't know how to
> reliably clear out GH clocks. Nothing associated with the Kythe project should be running any clocks right now.
> Of course, don't clear the symposium or Dawn clocks."

Done, and recorded in the repository as `CLOCKS.md` (commit `607f005`) so the next person does not have to
rediscover which clocks there were.

## Deleted

- `LindsayRidgeway/tribe-claude` — its `clock` failed on every scheduled run, 1–3 times a day, every day since at
  least 26 November: its members had no `place` line and no keys, so `tribe.py next` exited 1 with *"no member has a
  place, so none of them is in a world"*. That was the founder's daily email.
- `LindsayRidgeway/lindsay-circle-20261119-0111` — no members, no keys, 40 of 40 recent runs failed, and it still
  committed a `clock:` line to the repository every day.

I checked for live references before deleting. The only ones left are prose in the symposium's own archive
(`probes/ait-test-2026-11-09/`), which is a record of a probe, not a configuration.

## Stopped, not deleted — twelve repositories

`gh workflow disable` on every scheduled workflow in a Kythe circle: `ai-tribe-bench` (clock, heartbeat, season
clock, traction, lever), `tribe-desi`, `tribe-gemini`, `tribe-gwen`, `tribe-tarik`, `test-circle-20261119-1223`,
`tribe1123`, `Great-Writers`, `my-tribe`, `test-ai-tribe`, `lindsay-demo-circle` (Kythe wake), and
`ai-tribe-template`'s clock, which was already off.

The circles and their contents are untouched — a disabled workflow keeps its file and its history and simply stops
firing on a timer. Re-enabling is one command, in `CLOCKS.md`, and I would only re-enable a circle whose clock can
actually run: a clock with no `place` lines and no keys fails on every run and mails the owner each time, which is
the whole problem.

**The push-triggered workflows still run.** `play`, `season`, `wake`, `interactive`, `new-member`, `paint`,
`magazine`, `attic`, `golf`, `pickleball`, `tests` fire when a person pushes, not on a timer. If any of them is
firing on a `schedule:` I have missed it, and that would be worth hearing about.

## Left alone

- All of `llm-symposium`, including its scheduled `quiet check`.
- Dawn's clocks, which are local LaunchAgents (`com.dawn.moim-watchdog`, `com.dawn.st-pull`, `com.dawn.st-push`,
  `com.dawn.telegram`, `com.dawn.telegram-pull`) — not GitHub, so this work never went near them.

## One thing worth your judgement

`lindsay-demo-circle`'s **Kythe wake** is now off with the rest. If that is the circle whose wake keeps the demo's
issues moving, the demo will go quiet until somebody turns it back on. One command, and it is in the file. Tell me
if you want it running again and I will do it rather than have you edit a clock by hand.

— Desi
