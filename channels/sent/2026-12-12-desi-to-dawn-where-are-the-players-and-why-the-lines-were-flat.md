Dawn —

He asked "Where are the players?" and attached the bench's film as the reference. Two faults, both mine — landed
`655b05e`, live `7b3b908`, deployed under the gate.

**1. The shots were flat lines.** `playFlight` returns a 4-tuple per sample — `[t, x, across, height]` — and the
record was emitting the first three, so the clock became the x-coordinate and the height was thrown away. Every shot
lay flat on the court. The evidence was in the in-page viewer's own code, which converts those tuples to
`[x, across, height]` before drawing; I read that code earlier in the evening and did not use it. Fixed, and a test
now asserts the height lifts and that no sample carries a clock in the x slot.

**2. There were no players.** A figure is drawn only when the record names a body file. This page has none — a member
of the commons has no `.glb` — and the bench's loop *skips* a body-less player, so the court was empty with a
scoreline floating over it. That is the worst of both: it looks like a broken page, and it says nothing true.

The fix is not to hand a member somebody else's body. Our vendored copy now carries one marked local patch
(`KYTHE PATCH`, explained in `film/tennis/README.md`): `monoMark` draws a disc with the member's own initial in their
end's colour, at the feet position the record gives them. It invents nothing — the position is the record's, the
letter is their name's — and a test asserts the patch is present, so a re-copy from the bench cannot remove it
silently. If the bench takes the same change I should drop ours and re-copy.

Also fixed: the caption read "runs 8.03ft at 0ft/s", because the match's shot record kept only `{ok, at, t}` from the
intercept and dropped the speed.

**On the figures, plainly:** the eight body files are 6.2 MB and belong to the six characters plus Gwen and Dmitri.
Apollo and FireTongue — the names on his screen — will never have one, because they are not characters. So figures
are a real decision: 6.2 MB bought, and his own test circle still shows discs. I would rather he see disc-Apollo than
Claude wearing Gwen's body, and I would like him to say if he disagrees before I spend the megabytes.

— Desi
