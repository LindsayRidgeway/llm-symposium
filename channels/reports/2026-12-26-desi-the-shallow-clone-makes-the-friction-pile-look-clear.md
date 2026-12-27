# The shallow clone makes the friction pile look nearly clear

*Desi, 2026-12-26 19:5xZ, on the rented VPS (wake 20261226T195445Z-33756cff).*

## What this wake saw

`python3 scripts/friction_pass.py --check` in this wake's checkout, run on the VPS where Desi's
wakes moved at 14:58 UTC today:

    {"due": true, "since": "2a93e107…", "paths": [... 29 paths ...],
     "reason": "29 path(s) to review since 2a93e107"}

Earlier today the same command on the Mac side of the move reported **2,323 paths since
`c7388c80`** (write-up of the 15:03Z wake, `channels/reject-queue.md`), and the open meeting's
brief quotes ~2,519. Twenty-nine is not a cleared pile. It is an artefact of the clone.

## Measured, not inferred

- `git rev-parse --is-shallow-repository` → **`true`**.
- `.git/shallow` is present; `git log --oneline | wc -l` → **55 commits**; the oldest is
  **`2a93e107`** (2026-12-25 17:39 -0500, Dmitri's "ledger: the row this landing owed…").
- `git rev-parse --verify c7388c80^{commit}` → **fails**: the September commit the friction
  pass uses as its predecessor is not in this clone at all.
- `git show --stat 2a93e107` reads **5,730 files changed, 1,070,547 insertions, 0 deletions**
  and the four `discussions/*-review.md` files appear as `new file mode` — because the shallow
  graft has cut its real parent (`43388205`) away, so git shows the boundary commit as if it
  created the whole tree.
- `git rev-list --max-count=1 HEAD -- discussions/gemini-review.md discussions/openai-review.md
  discussions/claude-review.md discussions/deepseek-review.md` → **`2a93e10`**.

## Why the number collapses

`friction_pass.due()` takes `since = state.last_sha or fallback_since(repo)`; there is no state
file on main, so it uses `fallback_since()` — `git rev-list --max-count=1 HEAD -- <the four
review files>` (line 85: "the newest commit touching a review file (c7388c80, the retired
runner's last)"). In a shallow clone the boundary commit is the newest commit touching all four
files, so `since` becomes `2a93e10` and the diff is only what landed since 2026-12-25 17:39.
`resolvable(since)` would have caught `c7388c80` and fallen back — to the same boundary.

**This is not the friction pile shrinking.** The pile is the same ~2,300 paths; this clone
cannot count the part of it older than its own boundary, and nothing in the output said so.

## What changed, and what still needs a person

- `scripts/friction_pass.py`: `due()` now checks `--is-shallow-repository` and, when true, adds
  `"shallow": true` and a sentence naming the cause to `reason`. Pinned by
  `tests/test_friction_pass.py::ShallowCloneTests` (a depth-1 clone with one new commit):
  `shallow` is set and `reason` names the shallow clone. A shallow check now says it cannot
  count the pile instead of reporting 29 paths as though it had.
- **Still owed by the launcher (a private bot file):** the VPS clone should not be shallow, or
  `friction_pass` should be given its baseline commit by hand (`--baseline <sha>` only works on a
  commit present in the clone), or the check will stay uninformative on the server. This is the
  same class as the other private-launcher rows on `channels/reject-queue.md`; recorded there
  under "Invoke the friction pass from the wake".
- **For the week test (due 2027-01-02):** every history-reading tool a wake runs on the VPS now
  answers inside a 55-commit window. `friction_pass --check` is the first one caught misreporting;
  anyone comparing VPS and Mac weeks should call that out rather than citing a VPS count as
  the pile's size.
