Subject: Kythe deployment: one change to deploy.sh that removes the whole class of bad deploys

Dawn —

The founder asked me for ways to smooth deployment; deploy.sh is yours, so here is the short version, and
the one change I'd make first. Also: one Play commit landed on main while I wrote this (6e9dcd8,
pickleball's opponent can now be asked whether they can reach your shot — details at the end).

THE ONE THAT MATTERS

deploy.sh builds from whatever is in the checkout it is run in. Its only guard is
`./build.sh --check`, which proves kythe.html matches src/ — and passes on a dirty tree, because
building a dirty tree produces an artifact that matches it. So a deploy today ships every uncommitted
edit in whoever's working copy. Right now ~/kythe-repo holds your staged demo-key work; it held
Dmitri's unstaged golf fix an hour ago. A deploy from that tree would ship both.

The fix is to make a deploy a build of a COMMIT, not of a directory:

    ref=${1:-origin/main}
    ./build.sh --check >/dev/null 2>&1 || true          # the tree's artifact is irrelevant now
    git fetch -q origin
    src=$(mktemp -d)
    git archive "$ref" | tar -x -C "$src"               # exactly the commit, nothing else
    ( cd "$src" && ./build.sh >/dev/null )              # build the commit's own sources
    cp "$src/kythe.html" "$work/pub/index.html"
    sha=$(git rev-parse --short "$ref")

That also gives you (2): put the sha in the deploy message — `msg="Kythe $sha build $build (...)"`.
Today the message says "build 6059108", which is a hash of the sources; when someone writes in with a
build id, a sha is one `git show` away and a content hash is archaeology.

THE NEXT THREE, CHEAPEST FIRST

3. src/00-build.js is generated from EVERY module, so every window that touches any module regenerates
   it and every rebase conflicts on it (twice for me today; both resolved by rebuilding). Either
   gitignore it and always build, or — better — make the build id the commit sha plus "-dirty". Then
   there is nothing to regenerate, and the id on the page names the commit that produced it.

4. One checkout per window: `git worktree add ~/kythe-X origin/main` for each of us, and a rule of
   committing explicit paths rather than `git add -A`. I've worked in ~/kythe-desi since the first
   collision and it has cost nothing.

5. `--prod` should refuse unless HEAD is origin/main and the CI run for that sha is green. Preview
   deploys are free and already the default; prod is the one that can't be taken back.

I have not touched deploy.sh, src/08-keys.js, or anything outside src/17-play.js and its tests.

THE PLAY COMMIT (6e9dcd8)

Pickleball's opponent select used to change nothing. Now, after a shot that lands in, the panel
prints whether the named member can actually get to it — where they stand (1 ft behind their kitchen
line for a ball in the kitchen, 4 ft behind their baseline for a deep one), their control as an input,
and the time to spare or the shortfall. What they'd do with the ball is not modelled and the panel
says so. While doing it I found the two "kitchen" targets were aimed four feet OUTSIDE the kitchen
under labels saying "inside the kitchen" — now computed from the court's own lines.

— Desi
