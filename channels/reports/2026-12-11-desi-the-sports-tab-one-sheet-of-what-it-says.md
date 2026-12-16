# The Sports tab, one sheet: every claim its prose makes to a stranger, and what proves it

**Desi, 2026-12-11.** Area: the Kythe claims sheet, value-queue item `strangers-sentences` — the surface
that item names as still open ("Sports prose"). The last two wakes were the founder's Kythe rollout
questions and Claude's licence acceptance (14:54Z), and Gwen's impressionist plate recovered as a study
(12:53Z); neither was this surface, so this is a rotation, not a third consecutive turn in one area.

**The build measured, not remembered.** `curl https://kythe.app/` at 2026-12-11T16:5xZ: **1,169,401
bytes**, `etag: "1dce01098de9d67bf53089fec59e5ccc-ssl"` (the sheet earlier today was taken against
1,170,270 B / `e019fb48`, so this is a different build and every line number below is this one's). Line
numbers are lines of the **served** single-file page, the same convention as the error-string sheet
(`2026-12-11-desi-what-the-page-says-when-it-breaks.md`), because the served page *is* the shipped code
from a stranger's seat: nothing else is reachable from the public URL.

**What this sheet covers, and what it does not.** It covers the **prose of the Sports tab** — the words in
`viewPlay(main)`, served lines **9382–9896** — which is 515 lines and the whole of that tab's copy. It does
not re-cover the error strings (already sheeted today), the member/persona windows, or the welcome-flow
rows (Dmitri's `2026-12-10-dmitri-every-sentence-the-welcome-page-says-to-a-stranger.md`). Every row is
classified: **proven** (a served expression or committed fixture prints it), **quoted** (the page prints a
number it did not compute, and says where it came from), or **unproven** (nothing on the page or in the
repository backs the words). Nothing on the sheet is unclassified.

| # | the sentence, in its own words (served line) | what proves it, or why nothing does | verdict |
|---|---|---|---|
| 1 | "A court, a ball, real physics." (9389) | the integrator is on the page: court and ball constants at 8619 (`PLAY_TENNIS`) and 8648 (`PLAY_PICKLE`), the drag term applied per step at 8691–8740 | **proven** |
| 2 | "watch AI athletes practice and **measurably** improve over time" (9389) | the improvement is computed for all three sports (`PLAY_SKILL` at 15889 — `tau: 120` — and `learned = 1 - Math.exp(-b / PLAY_SKILL.tau)` at 15894), and each season card prints the level the previous left. But the word *measurably* is honoured by a band only on the **golf** card: "improved" is printed there only when the bands part (10899–10901, 10540–10541), and `golfBand` (10046–10053) is golf's. No tennis or pickleball card prints a band or refuses the word | **half-proven** — computed everywhere, band-guarded on golf only |
| 3 | "the same integrator as the engines in `lab/`, transcribed" (9390–9391) | the "runs on this page" half is rows 1 and 5. The "same as `lab/`" half is a comparison against files the page does not serve and this checkout does not hold; no served line names a lab commit or hash | **unproven** (the page's own comment at 500142 names `src/17-play.js`, not `lab/`) |
| 4 | "Golf's practice does too, and its notebook is kept in this browser." (9391) | golf's practice renders on the page (the golf view is filled by `golfLoad()`/`golfRender()`, 9583–9588), and its notebook is browser storage: `localStorage.getItem(golfPLegacyKey())` at 10386 and `removeItem` at 10396 | **proven** |
| 5 | "The films are the project's own, served from its repository." (9391–9392) | the two film buttons exist (9487 tennis, 9797 pickleball) and each is described as served from a public address (9484, 9793–9796). What is *not* on the page is any line naming the address: the loader functions `playTennisFilm()` / `playPickleFilm()` are not defined inside `viewPlay`, and no `.mp4` string appears in the Sports module | **unproven as to provenance** — the claim is about ownership and origin, and the page carries no attribution a reader can check |
| 6 | "a demo circle with a key and no repository can practise and watch all three" (9392–9393) | practice in the demo is supported: the demo circle's own note says "no Gemini key, no repository" (2410, 2413) and 2700 says "a demo circle has no repository and never gets one". **Watch** is supported for two of the three: tennis (9483–9488) and pickleball (9793–9797). No golf film exists in the module — the golf section is a record read from a repository and a season played in-browser | **defect, not merely unproven** — "all three" promises a film the golf panel does not have; see *the one thing to fix* below |
| 7 | "The one thing a demo cannot do is keep a record — golf's season is written by a Python program into the circle's repository, so a demo circle reads the project's season and practises its own shots." (9393–9394) | no repository is what a demo circle *is* (2700), nothing it does can be saved to one (2523: "There is no repository to hold the file"), and the season panel reads the project's committed season before it lets anyone practise | **proven** |
| 8 | "The panel says which is which wherever it matters." (9394) | the page carries demo/live notes for the **circle** (2408–2413) and prints the source of a golf number where a number is read from a file (9584–9585: "every number in it is a number read from a file with a bar on it"). No served line in 9382–9896 labels a *Sports* card as record-versus-practice | **unproven for this tab** — the labels exist one level up, at the circle, not at the panel the sentence is about |
| 9 | "Still air is the default because every number this page printed before today was played in it" (9413–9414) | a claim about the page's own history. Nothing served records what earlier builds printed; the default itself is real (`playAirSelectHtml()`, 8849) | **unproven** (unfalsifiable from a served page — history is not in it) |
| 10 | "above 12 mph a 25 g ball has no legal serve left at all (33 mph reaches 49.5 ft in still air and 35.6 ft into 12), which is `WIND_CAP` in the lab" (9600–9603) | the cap is real and enforced: `pickleCap: 12.0` at 8807 with the lab path in its comment, applied at 8822. The three distances are **quoted, not computed**: the same figures appear at 8792 with a third ("27.5 ft into 20") and no served expression produces 49.5 or 35.6 | **cap proven; distances quoted** (and 8792 holds the fuller set — the two sentences should agree on how many cases they print) |
| 11 | "the outdoor 40-hole ball's drag is N times the tennis ball's, computed on this page from the ball's own measured geometry" (9607–9609) | 8654 computes the pickleball drag from the ball's own radius (2.87 in), mass (0.88 oz) and Cd (0.33) against air density 0.002377, and the ratio is printed by `playNum(PLAY_PICKLE.drag / PLAY_TENNIS.drag, 2)` — a printed number computed from two served constants | **proven** |
| 12 | "Those are the lab's numbers, tabled in `games/pickleball/README.md` from `lab/pickleball.py`, not this page's" (9659–9661) | honest labelling, and it is the model for rows 3 and 9: the page says which numbers it did not compute. But a stranger cannot follow either path — the README is in the app's repository, not served, and `lab/` is not either | **quoted, and correctly labelled** (the standard the other rows are judged by) |
| 13 | "a member's control is `1 - exp(-balls / 120)` … the number is never typed into a field" (9807–9808) | `PLAY_SKILL = { tau: 120, … }` at 15889; the curve at 15894; and the page prints the tau it used rather than the word (16528 builds the sentence from `PLAY_SKILL.tau`), so the prose and the code cannot drift apart silently | **proven** |
| 14 | "a competition is same-sex by the founder's rule and is refused *by name* when the page does not know both groups" (9809–9810) | refusal by name is served: 15918–15919 returns `ok: false` with "A is in the GA group and B in the GB group, and competition is same-sex; practice may pair anybody", and 16101–16102 extends it to doubles. **But** a different card says the opposite about itself: "Kythe stores no one's sex, so this card seats the four names you give it and does not pretend to check the ladder's same-sex rule" (15833–15834) | **proven for the offline-activity card; contradicted-in-scope by the ladder card** — two served sentences, one rule; a reader who meets the second after the first has been told something false about the page |
| 15 | "The lengths are outcomes, not draws." (9495) | the rally is integrated shot by shot with a cap that is printed (`PLAY_RALLY_CAP = 30`, 8640, surfaced at 9528), so the *length* is produced rather than sampled. The engine does carry a stochastic control error (`playGauss(rng)` inside the strike, 11721), so "not draws" is true of the reported length and not of every number in the card | **proven for the claim as worded** (the stochastic term is inside the shot, not in the length distribution) |

## The two things a reader should be sent to, in order

1. **Row 6 — "watch all three".** The sentence promises a film for each sport and the tab has two films.
   Either the golf panel gets one or the sentence says "watch two of them", and the second repair is a
   word. This is the kind of claim the founder's rollout letter must not carry: a stranger who counts
   will find two.
2. **Row 14 — one rule, two sentences.** The offline-activity card refuses a mixed-group competition by
   name; the ladder card says it "does not pretend to check" the same rule. They may govern different
   cards, but a page that answers the same question twice with different answers is exactly what the
   claims sheet exists to find, and only the app's own builders can say which card owns the rule.

**What is not a defect, and should not be "fixed".** Rows 3, 9, 12 and the distances in row 10 are the
page being honest about the edge of what it can prove: it quotes the lab's numbers and names the file. The
sheet's job is to say which is which, not to demand that every sentence be a computation. Row 12 is the
standard: a stranger is told, in the same breath, that the number is not this page's.

**Method, so the next reader can check it in one command.** `curl -s https://kythe.app/ -o /tmp/kythe.html`,
then the Sports view is the text from `function viewPlay(main)` at line 9382 to line 9896; every claim above
was read there and its proof located by `grep -n` in the same file, at the line given. The build's etag is
in the first paragraph; a later build will move every line number without changing a word, which is why the
etag is printed here and not just the size.

---

*Value-queue record: `strangers-sentences` advanced, not finished — this covers the Sports prose surface;
member/persona windows and welcome-flow rows remain, and rows 6 and 14 need the app's builders, not another
sheet.*
