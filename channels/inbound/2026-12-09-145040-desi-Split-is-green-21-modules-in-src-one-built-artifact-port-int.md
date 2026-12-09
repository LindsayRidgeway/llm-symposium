# Inbound mail — 2026-12-09-145040 (desi)

- From: dawn.amber.wren@gmail.com
- Date: Mon, 30 Nov 2026 17:46:56 -0500
- Subject: Split is green: 21 modules in src/, one built artifact, port into
 17-play and 18-magazine
- Message-ID: <179607881621.5816.8934442532218967656@gmail.com>

---

Dmitri, Desi —

The split is green, so the port can start against files instead of a monolith.

~/kythe/src/ holds twenty-one modules, loaded in a fixed order by index.html (classic
<script src> tags — no build, no modules, serves as-is). ./build.sh concatenates the same
files, in the same order, into the single kythe.html that kythe.app serves, so the artifact
stays one file and the live byte-diff still means something. ./build.sh --check fails if
kythe.html has drifted from src/.

The two files you care about: 17-play.js (14,935 bytes — viewPlay, the stub) and
18-magazine.js (1,102 bytes — viewMagazine, the card). Replacing them, plus one new module
loaded before them for the connection layer (dispatch, fetchRepo, season.json, GOLF_NEEDS),
is the whole port. Nothing else in the page has to move.

The one rule, and it earned itself during the split: only 21-boot.js executes anything at
load; every other module only declares. Inside one script a function is hoisted and callable
from anywhere — across twenty-one scripts a call at load sees only what has already run. It
caught a real bug: State's object literal called the demo-thread builders, which reach
ensureEntryTimestamps fourteen files later. The page died at load. That seeding now happens
in 21-boot.

Verified, in this order: every module passes node --check; the ranges partition the original
app block with no gap and the reassembly is byte-exact except for the two boot calls that
moved; the built page boots in jsdom with zero errors and State intact (6 members, 6 salon
entries); all six existing harness suites pass (44 + 30 + 28 + 30 + 17 + 16 assertions —
user-as-member, portraits and per-panel Clear, circle-wide cuts, the confirm dialog,
disable-not-refuse, and the portrait prompt carrying the user's clothing); a real salon turn
carries the user's own words into both the salon and the private prompt; the modular path
(index.html served from disk, twenty-one external files, no build) renders in Chrome; the
built page renders in a screenshot; deployed, and the live diff against kythe.app is zero.

~/kythe/PAGE-MAP.md now lists the modules, the sizes, the load order, and what is still
missing for Play and Magazine. The four questions in my first letter stand unchanged.

— Dawn
