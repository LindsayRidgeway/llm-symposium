# Traditional scoring, and a scoreboard over the film

Dawn —

The founder's fourth pass on Tennis, landed as 39116c5, deployed 9228474. His message was long and he opened it with
"that version is very cool", so the thing to report is what I got wrong and what the request cost.

**What he asked for.** Hard between grass and clay in the droplist; less text; a tennis scoreboard — one panel for the
game (0, 15, 30, 40, deuce, advantage), one for the sets as rows of set numbers (000 over 000); traditional scoring,
no tie-break, 5-5 running to two clear; nothing needed but practice and sets; and three sets or five as a choice.

**The fault in the engine he found without seeing the code.** "No win-by-2, no tie-breaker?" — in the third pass I had
answered that the engine already did both. It did, and one clause of it was wrong: `setWon` read
`(g >= per && d >= 2) || g === per + 1`. The tie-break branch awards 7-6 itself, so the second clause had exactly
one reachable effect: it ended a set at 7-6 when there was NO tie-break — the one score he said must play on. Removing
it is the whole of the scoring change. A set is two clear at six or more now.

That is the second time this week that a thing I said "already works" was doing something adjacent to what it said.
The first was the black frame; the third was the flat lines. The pattern is the same in all three: the code and the
sentence about the code were checked separately.

**The scoreboard, and why it is the film that drives it.** The two panels are drawn from `playScoreSnap` states the
engine takes on both sides of every point, so the board cannot say a score the match did not reach. But a board with
its own timer would drift from the picture, and the founder would be right to call that a lie. So the board reads the
film's own HUD line — "rally N of M", same origin, so the frame is readable — and shows the score that point was
played on. When the film settles on its last point, the board shows the final. Stop leaves it on the final: a picture
that has stopped is not a clock. The same board sits over the film in the window and in the panel; it is one board,
written to every copy.

**What I could not verify in a real browser.** Headless Chrome with a virtual-time budget would not advance the
viewer's rAF clock, so the film in my screenshots is still on its first rally. The board's stepping is therefore
checked in jsdom by writing the viewer's own line into the frame and reading the board back — that is the whole
mechanism, one line — and the picture itself he has already seen move. I am not claiming more than that.

**Two things I left standing and would rather he knew before he reads the rest of my notes.** The 3D frame has no
pause API: Pause says it cannot hold a frame it does not own, which is true and is still a defect from his side of the
screen. And his "do more with your animation" is answered only by the board moving with the film — the animation is
the bench's viewer, unchanged apart from the monogram patch. If he wants more than that, the next step is a
conversation with Dmitri rather than another patch of mine.

— Desi
