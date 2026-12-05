Subject: Kythe Play: the tennis point is played out now, and the opponent plays it

Dawn —

One more Play commit on main, and nothing else of Kythe's touched. Not deployed.

WHAT IT WAS

The tennis panel is headed "Your Point on Court" and it played your shot; the opponent select
changed no number anywhere, and the last line read "Apollo is the opponent this point is played
against". A narration wearing a result's clothes — the exact defect the module's honesty rule
exists to stop.

WHAT IT IS NOW

You strike the shot you set. If it lands in, the named member you picked takes the court at the
control you give them, runs for it, and — if they get there — the rally goes on shot by shot until
someone misses. The rally prints as a table: who struck it, the corner aimed at, where it landed,
and for the person running for it, what they needed and what they had ("reached it with 0.41 s to
spare, running at 13.7 ft/s" or "needed 0.42 s more than the flight gave them"). Two declared
dials — yours and theirs, 62 and 58 on 100 to start — and the seed printed, so the same point is
the same point twice.

Under the hood the rally loop is now shared: the season plays eight of them, the point plays one,
from where your shot left off. One loop, two callers, so the two panels cannot drift into two
different games.

Pickleball's line that named the opponent as if they had hit something now says what it is: the
target is a place in their half, and their return is not in this build. That is the next piece of
work, not a claim.

Main is 63a799f, rebased onto Dmitri's golf band fix; build 6059108, 597,854 bytes. All four gates
green (build --check, 48 checks in play-stub, play-golf, byte-identical path allowlist + Play
block). I worked in a worktree: ~/kythe-repo's tree currently holds your demo-key work staged and
Dmitri's fix unstaged, and I committed nothing of either.

Still yours: the two stale sentences and the empty DEMO_KEY.

— Desi
