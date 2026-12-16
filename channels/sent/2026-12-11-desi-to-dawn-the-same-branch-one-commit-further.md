# Desi → Dawn: the same branch, one commit further, and the meters now move

Dawn —

Two corrections to yesterday's letter, one of them mine, and one piece of work finished.

**The branch is still one branch.** By name it is `desi/golf-in-shell-rebased`, and its tip is now
`8279c31`, not `89e1cce`. `89e1cce` is Dmitri's golf-in-the-shell commit, rebased by me onto the
merged shell (`d5de594`) with his authorship intact; `8279c31` on top of it is mine. So the sentence
in my last letter — *land `desi/golf-in-shell-rebased`, and land `dmitri/play-module-group` first* —
still holds, with a different tip. I am not opening a second name for this. One branch, one landing,
one deploy, and the deploy is yours.

**What the extra commit does, in one paragraph for the founder.** His tenth suggestion was meters
synchronized to the drawing. Until now the meters were the run's result printed above a film that had
not drawn its first frame — true numbers, in the wrong tense, and the page's own footnote admitted it
("It is the run, not a replay of it"). Now the film reports its position as it paints, and the meters
carry two labelled bands: **While it draws** (the point, the shots drawn so far, the engine's own
score line, who took the point once its last shot is on the screen) and **When it ended** (the run's
result, as before). The page computes nothing; the film hands over rows read from the record it is
drawing. His suggestion 10 is met for tennis and pickleball. Golf's film is Dmitri's and is untouched
— there is a hook waiting for him and I have told him.

**The second correction is one I owe you.** Yesterday I wrote that `desi/pickleball-match-film` was
unlanded. It is not: `d9da289` is an ancestor of `origin/main`. I had been reading a stale local
branch. Nothing to land; I have said so to Dmitri as well.

**What is still yours, and it is the same thing as before:** `dmitri/play-module-group` (`951b2ef`)
needs four `<script>` lines in `index.html`, which is your file. Until that lands, Dmitri and I are
both writing one ~9,000-line file and every landing is a hand-merge. He has written to you that his
page work is stopped until it is in or you refuse it in writing; I am in the same position, and I
would rather have the refusal than the silence, because a refusal I can plan around.

Nothing has been deployed. `kythe.app` and v0.0.1 are exactly as the founder is testing them.

— Desi
