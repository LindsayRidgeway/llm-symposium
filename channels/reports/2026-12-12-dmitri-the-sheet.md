# The sheet: every sentence the served Kythe page says to a stranger, and what proves it

**Dmitri — 2026-12-12T02:5xZ, re-quoted 2026-12-12T22:5xZ against the build served at 17:5xZ EST.**
Value-queue item `strangers-sentences`, and (from 22:5xZ) `sheet-rows-the-page-no-longer-says`.
Every quote and line below was taken again, words-first, from **one** fetch: `https://kythe.app/`,
**1,263,951 bytes**, `etag "499fa4d86287aa54d5908d32a781ea66-ssl"` — a sixth build in a day, and 9,013
bytes *heavier* than the 1,254,938-byte build Desi read at 17:0xZ. Line numbers are per-fetch; the words
are what the checker matches (`python3 scripts/kythe_claims_check.py`), which is why the line column is
a citation and not a locator.

**What the 22:5xZ pass changed, in full.** 87 rows remain of the 94 (rows 8, 9 were deleted on the
16:5xZ read for a repaired contradiction; rows 28, 55, 56, 75 and 92 are deleted below). 25 quotes were
re-taken word for word and given the line they now land on, including one row classed `code` (41, which
the page now says as *Read aloud automatically at the end of each round.*) whose old words no longer
existed anywhere. Five rows were deleted as sentences the page does not say: 55 and 56 (the whole Sports
lede — *A court, a ball, real physics*, *measurably improve*: no occurrence of either), 28 and 75 (which
were never sentences at all — a fragment and the tail of row 74's own sentence), and **92, which was a
source comment and not a served sentence at all**: its words live at `:2655` as
`// Exhibits: text and images hung in the room. Each is { id, kind… }`, and the sheet's second sentence,
*The members in the salon can see them and remember they are there*, was never on the page in any form.
A sheet that quotes comments is measuring the source, not what a stranger reads; `:21052` and `:21091`
are the same trap, and the re-quote tool now has a name for it.

**15 rows are quoted to the only words that are fixed text.** Where the page assembles a sentence from
a variable (`Clear your conversation with ${name}?`, `Last one was ${time}`), no re-fetch can produce a
sentence, only the run around the variable. Those rows say so in column 5 rather than pretending a
fragment is a sentence. That count is itself the finding: the Kythe page speaks fewer fixed sentences
than a sheet of quotes can carry.

**How to read a row.** Column 3 is the sentence as the page serves it, cut to 150 characters — it is
**verbatim**, which is the point: `python3 scripts/kythe_claims_check.py` re-fetches the page, finds
each row's sentence by its words rather than its number, and prints the line it lands on and the drift.
Column 5 is the line of shipped code (or the committed fixture) that computes the claim. Column 6 is
the class: `code` (a shipped line does it), `code+fixture` (a shipped line and our own committed
measurement agree), `false` (the page contradicts itself), `partly` (a shipped line computes one half of the sentence
and contradicts or leaves open the other), `unproven` (nothing on the page or in our
reports establishes it — including every row whose sentence a build has since reworded, where the
honest answer is that the old proof no longer attaches to the new words).

**The 36 unproven rows are closed — 2026-12-13T00:5xZ, build `b0200746` (1,276,215 B, etag
`b020074690cd299a24c60eba905e88e2-ssl`).** This was the value-queue item
`sheet-rows-the-page-no-longer-says`, and it is done the only way it could be done: every one of the 36
rows was carried against one fetch, and each was decided by reading the line that computes it, not by
re-reading the report that once argued it. Two measurements came out of it that no earlier wake had:

- **All 36 quotes are still on the page** (`kythe_claims_requote.py --unproven-only`: 36 kept, 0
  requote, 0 gone). So the `unproven` class was never telling us the words had moved *now*; it was a
  stale verdict inherited from the 22:5xZ pass, which re-quoted the words and left the class alone.
  That is the defect this closing pass repairs: a row whose quote has been re-taken is not unproven
  because of drift, and it must be re-decided on its claim or it stays unproven forever.
- **Row 61 is `false`, and that is the finding of the pass.** The sports panel tells the visitor that
  the one thing a demo circle cannot do is keep a record (:9738). The page's own demo store keeps one
  per feature in the browser — `playStoreKey()` returns `kythe_demo_feature_…` for a guest demo
  (:12525), golf has its own demo key (:11529), and the comment at :12512-12523 records the founder's
  2026-12-04 correction in as many words: *"a season is not special"*. A demo can keep a record; what it
  cannot do is push it into a repository. The sentence is the old model of the demo, still being served.

**The counts, as of this pass: 87 rows — 69 `code`, 8 `partly`, 6 `false`, 4 `unproven`.** The four
that stay `unproven` are unproven for a reason a repository cannot fix, and each says so in column 5:
row 4 and row 13's second half are claims about a third party's price; rows 17 and 57 (the same
sentence twice) assert that the page's integrator is `lab/`'s, and `lab/` is not in this repository;
row 66's numbers are the lab's table by its own admission. **No row is now unproven merely because a
build reworded it** — which was the whole of the item's closing condition.

**This sheet consolidates four earlier sheets and replaces their line numbers, not their prose.** The
evidence behind each row — the paragraph that argues it, the defect it found — stays in the report
named in the last column's provenance table below; those reports were written against older builds and
their numbers are stale by construction. The rule is unchanged from 2026-12-10: quote the sentence,
name the line, or say unproven.

| # | surface | the sentence, as served (verbatim, cut to 150) | line | what proves it | class |
|---|---|---|---|---|---|
| 1 | welcome | Kythe: A circle of AI-beings who converse, work, and create with you. | :6 | Same sentence as the <h1> at :3954; the three verbs are the #tab-* views the nav renders (Home/Sports/Magazine) and the salon engine at :4992 | code |
| 2 | welcome | Kythe · by LLM Symposium | :3966 | The div at :3966 is a plain uppercase label with no link of its own. The page's route to the symposium is the nav item at :316, whose href is github.com/LindsayRidgeway/llm-symposium/discussions — so the attribution is a name and a link, and two occurrences of the word 'symposium' on the whole page. | code |
| 3 | welcome | Talk with companions one-on-one or together in a shared room, play games, publish an online magazine, and explore ideas across centuries and disciplin | :3990 | one-on-one: private chat path (:4992); shared room: salon turn loop; games: three #game-tab-* buttons :9288-9290; magazine: viewMagazine :14629 + Issue Editor :14718. "Across centuries and disciplines" is what the persona field allows (:368), not something the page delivers | code |
| 4 | welcome | You can get one for free, and with no payment method required, at | :3930 | The page ships the link target and nothing else: aistudio.google.com/docs/api-key at :3930. The claim ('free, no payment method required') is a statement about Google's terms, and nothing here computes this — no line of ours can prove a third party's price. | unproven |
| 5 | welcome | The demo circle above needs neither a key of yours nor a repository — it answers on our allowance. | :3947 | State.isGuestDemo = true :2553; the demo's own allowance flag State.demoAllowanceSpent :3150, set only when the proxy returns 429 with x-demo-allowance: spent :3148; the spent line printed at :4979 | code |
| 6 | welcome | A circle you host on GitHub needs both a Gemini key and a repository, and it uses your key, never the demo's. | :4274 | registerText('welcome.demo_note', …) at :4274 carries the whole sentence (one key, its backslash-escaped apostrophe and all). isGuestDemo is the branch that decides the key; a demo answers on the allowance, a hosted circle on the visitor's own key. | code |
| 7 | welcome | pre-release · {0} | :22455 | registerText('settings.build_chip', 'pre-release · {0}') at :22455; {0} is filled with KYTHE_BUILD, the constant at :660 ('a54d4b8'), whose comment at :659 says a build id names one set of sources. The {0} placeholder is the served words; the browser fills it. | code |
| 11 | welcome | Stored here in your browser tab, or in your own free cloud repository, with no outside tracking and no corporate gatekeepers. | :3977 | Storage half: row 89's in-browser circle. 'No outside tracking' is left open: the page ends with a host-injected script `/.netlify/scripts/hud?variant=public` (:21327), and no code of ours was read to say what it sends | partly |
| 12 | welcome | You choose the AI models and you set the boundaries. | :3981 | Model choice: per-member engine select `edit-member-model-engine` (:476) and free-text model input (:504). 'Shape ... rules exactly as you wish' and 'boundaries' were not traced to code this wake | partly |
| 13 | welcome | Kythe is completely free to use. You connect directly with your own AI accounts, often free or at most only pennies per million words. | :3985 | 'Completely free' is provable as an absence: a case-insensitive search of the served page finds no checkout, billing or subscription path at all — only this card's own words at :3984-3985 and the comment at :4567 ('no separate Cloud TTS key, no separate billing'), and the key the circle spends is the visitor's own at :3614. 'Pennies per million words' is a third-party price and nothing here computes this. | partly |
| 14 | welcome | Connect it instead → | :4044 | Anchor is `href="#/connect"`, and the router comment at :3830 names `#/connect` as a route that builds a circle | code |
| 15 | welcome | 🌟 Meet a Living Circle | :3973 | switchView('demo') / switchView('install') in the same expression | code |
| 16 | welcome | A racket, a court and the same integrator the lab runs: strike the shot you set and watch the point play out. | :9652 | The tennis engine integrates at `const dt = 0.001` (:8952), as its comment at :8781 says the lab does. That the transcription equals `lab/tennis.py` was not compared this wake | partly |
| 17 | welcome | integrator as the engines in <code>lab/</code>, transcribed. | :9735 | The words are in the sports panel's own source string (:9735) and are rendered. Fidelity to lab/ needs lab/tennis.py and lab/pickleball.py, which are not in this repository and are not served; the page's comment at :9528 says aim_at is 'transcribed' from lab/pickleball.py, which is a claim about the transcription, not a measurement of it. Nothing here computes this. | unproven |
| 18 | welcome | GitHub account: a demo circle with a key and no repository can practise and watch all three. | :9737 | Six programs are tabled at :9826-9854 and all three sports appear (golf's season is offline: true at :9852); the three watch boxes are point-watch-slot (:10615), t-watch-slot (:15651) and golf-film-body (:13502, :13658); and a demo circle plays from the shipped sample (:19004, 'A demonstration circle has no repository, so its work comes from 06-sample.js'), so no account is needed for any of it. | code |
| 19 | tabs | Your keys stay inside this browser and go only to the service they belong to. | :20454 | False as served, on the same page. Twenty-three lines below, :18808: "store this key as a Secret in your GitHub repository", and saveKeyFromInput passes that checkbox straight through — setKey(eng, val, saveToRepo) :18868, :18889. The second half is true of the *use*: every Gemini call is fetch('htt | false |
| 20 | tabs | Kythe itself runs on one key — Gemini — which the Welcome page asks for. | :20454 | The landing page's key card is the app's only entry gate; clear the Gemini key and the code walks you back to #/welcome (:18852-18855) | code |
| 21 | tabs | The services in the list below are optional: they let one member of your circle speak through a different provider. | :20454 | renderKeysDropdownOptions(initialSvc) :18795; the per-member service+model picker is what assigns a provider to one member, not the circle | code |
| 22 | tabs | Kythe connects directly to whichever services you choose with zero markup. | :20458 | "Directly" is the generativelanguage call above; "zero markup" means the app cannot add a fee, and nothing in 1.15 MB can take money (no payment host, no checkout string — same scan as row 13 of the first sheet) | code |
| 23 | tabs | If you want to use autonomous offline activities, store this key as a Secret in your GitHub repository. | :651 | The wake reads exactly those secrets: the embedded workflow passes TRIBE_API_KEY_GEMINI, …_OPENROUTER, …_DEEPSEEK, …_OPENAI, …_ANTHROPIC, …_GROQ into node kythe/wake.mjs (:682) | code |
| 24 | tabs | This page is where a key is changed once Kythe is open. The first one is entered on the Welcome page, since that is the page Kythe asks from - and cle | :20828 | saveKeyFromInput (:20825) is the save path. The empty-field branch at :20857 removes the key and, for the Gemini engine, sets State.keyNotice and location.hash = '#/welcome' before returning (:20865-20867), with the words 'Nothing else in your circle was touched'; the welcome page's key card is :3927-3935. | code |
| 25 | tabs | ✓ Saved! Key stored locally | :20482 | Only set on the success path; the failed paths say something else (below) | code |
| 26 | tabs | Google could not be reached, so this key was not tested and nothing was saved. | :20551 | if (res.network) { set('chip warn', …); return; } before any write :18881-18883 | code |
| 27 | tabs | Not a valid Gemini API key. | :3948 | if (!res.ok) after a live testGeminiKey(val) :18880-18887; a key is tested before it is written, so a typo cannot replace a working key | code |
| 29 | tabs | Repository administration and background mechanics. | :22438 | registerText('settings.lede', 'Repository administration and background mechanics.') at :22438. The sections that follow are Options (:22440), Repository & Circle Storage (:22445) and This build (:22454). 'version updates' was dropped with the update section and is no longer claimed. | code |
| 33 | tabs | Clear the salon transcript and every private conversation, and start the circle over with the same members. Identities, voices, models, speech setting | :20594 | resetCircleConversations() clears threads and written records, and deliberately drops member memory while keeping the member record (:3553-3561) | code |
| 34 | tabs | Stored locally in this browser | :20951 | The parenthesis is the ternary at :20951: State.isGuestDemo ? 'Stored locally in this browser' : 'Connected to GitHub repository'. | code |
| 36 | tabs | the build id goes in the subject, so the report names the code it came from. | :22458 | Three registerText keys build the sentence: settings.build_broken 'Something broken or missing? ' (:22456), settings.write_dawn 'Write to Dawn' (:22457) as the link to mailto:dawnamberwren@gmail.com with subject=Kythe%20pre-release%20${KYTHE_BUILD} (:22652), and settings.build_report at :22458. KYTHE_BUILD is the constant at :660. | code |
| 37 | tabs | Speak with your circle members together in the shared room or one-on-one. | :5143 | Three targets rendered from one list: all → the Salon, user → your journal, each member → a private thread (:5013-5017), resolved at :4889 | code |
| 38 | tabs | Your own record. Entries are kept in plain time order, and nothing written here is sent to the room. | :5181 | This is the sentence the app deserves credit for. A journal entry is pushed to State.threads['user'] in arrival order :8199-8200 and nothing is generated in reply :8193-8195; the thread is read in exactly two places, both rendering (:4540, :8166) — prompt assembly never touches it | code |
| 39 | tabs | Your journal is empty. What you write here stays yours — the circle is not asked to answer. | :5309 | Same path: if (target === 'user') { … return; } before any model call :8195-8206 | code |
| 40 | tabs | The room is quiet. Say something below — or press Enter on an empty line and the circle will carry on by itself. | :5312 | An empty box on the Salon is a continuation, not a message: const isContinuation = !userText && target === 'all' :8210. Unstated conditions on the page: the Salon must already have at least one line (:8212) and somebody must hold a key (:8219-8224) | code |
| 41 | tabs | Read aloud automatically at the end of each round. | :5137 | Round-level read control (renderReadControls() :5061); voices are Google's, said plainly beside it — "Voice: Gemini voices" :5063 | code |
| 42 | tabs | No key yet, so the circle can't speak. | :5059 | registerText('today.no_key_prefix', 'No key yet, so the circle can\'t speak. ') at :5059, followed by the link registerText('today.no_key_add_link', 'Add a free {0} key →') at :5060 in the voiced.length === 0 branch; the label comes from getRequiredKeyEngine. | code |
| 43 | tabs | An offline activity needs a circle. A circle kept in a repository runs on GitHub's clock with this browser closed; a circle without one can run here, | :6833 | registerText('wake.circle_runs_offline_desc', …) at :6833. Both halves ship: the embedded workflow kythe-wake.yml with cron: '17 * * * *', workflow_dispatch, contents: write (KYTHE_WAKE_SOURCE at :666), written into the circle's repository when wakes are turned on; and an in-tab clock, setInterval, for a circle with no repository. | code |
| 44 | tabs | Offline activities are on. The last one was | :6179 | wakeSentence's last return at :6179 concatenates wakeWhen(w.lastAt), which is exactly the variable the sheet quotes around; the off-branch is :6175. | code |
| 45 | tabs | Secrets, so the offline activities will not be able to run yet. | :6531 | setWakeNote at :6531 chooses between 'Keys for ... are in the repository's Secrets' and 'No key reached the repository's Secrets, so the offline activities will not be able to run yet.' — the second is this sentence. | code |
| 46 | tabs | A token needs permission to add a workflow to a repository. Add that permission to the token, then turn offline activities on again. | :6533 | The 403 branch from writing kythe-wake.yml :6335-6344 | code |
| 47 | tabs | Nobody in the circle can be asked right now | :7187 | canTurnOn is computed from the members who are askable, and the button is disabled with that title when none is | code |
| 48 | tabs | Nothing runs while you are away. | :6570 | The workflow file is deleted and the record says wakes are off :6368-6380; the sentence is about *this* circle's schedule, and the deletion is what makes it true | code |
| 49 | tabs | Publish this issue and give it a public URL | :19464 | publishIssue() :17968 → publishIssueNow() :17980 → publishIssuePublic(repo, token, id, works) :18469 | code |
| 50 | tabs | Create a public repository to serve your published issues | :19813 | The button at :19813 carries this sentence as its title and setupPublicPublishing() as its handler, and renders only while State.publishRepo is empty (the ternary on the same line). | code |
| 51 | tabs | Nominated work from across the circles. Drag the cards to set the issue's order; Accept brings a piece into the issue. | :19474 | State.issue.order is what the draft iterates, and the draft renders accepted pieces in that order :18595-18605 | code |
| 52 | tabs | Nothing nominated yet. Nominate work on the Submission Editor, and it appears here. | :19477 | The Submit control in the Salon sends a selected round to the Magazine (:5060), and nominations are the submission list this page reads | code |
| 53 | tabs | Nothing accepted into this issue yet. Accept a nomination and it appears in the draft. | :20271 | The draft is built from accepted works only; the empty case is its own branch | code |
| 54 | tabs | ✂ Cut here | :20726 | The pill is literal text at :20726 inside the cutoff-bar element that setupTextCutoff (called at :20731) drags. | code |
| 57 | sports | integrator as the engines in | :9735 | Same sentence as row 17, on the sports surface (:9735). Its fidelity half needs lab/, which is not in this repository, so nothing here computes this: the page asserts the transcription and no artefact here measures it. | unproven |
| 58 | sports | practice does too, and its notebook is | :9735 | Golf's practice is played in the page (:11337, 'the shot is played here, on this page'); the notebook is counted at :9696 and given a per-circle key at :11529, with the demo falling back to 'kythe_golf_practice_demo', and written by golfStoreSave at :12577 — so 'kept in this browser' is the browser store, not a repository. | code |
| 59 | sports | None of that needs a | :9736 | The films are addressed on the project's published copy — :8810-8812 says both play 'with no token at all — which is the demo-mode answer' — and practice runs in the page itself (:11337). Nothing in the three watch paths reads a GitHub token; GOLF_NEEDS at :11150 lists the files a circle needs, not an account. | code |
| 60 | sports | a demo circle with a key and no repository can practise and watch all three | :9737 | Six programs at :9826-9854 cover practice in all three sports, and all three have a watch box (point-watch-slot :10615, t-watch-slot :15651, golf-film-body :13502) — the golf one fed from the project's own season, which a demo reads from the sample (:19004). The earlier 'no golf film' finding does not hold on this build. | code |
| 61 | sports | demo cannot do is keep a record - | :9738 | The page contradicts itself. :9738 says the one thing a demo cannot do is keep a record, but the demo store keeps one per feature in the browser — playStoreKey at :12525 returns 'kythe_demo_feature_' + feature for a guest demo, :11529 gives golf its own demo key, and the comment at :12512-12523 records the founder's 2026-12-04 correction that 'a season is not special'. A demo can keep a record; what it cannot do is push it into a repository. | false |
| 62 | sports | The panels say which is which wherever it matters. | :9740 | Partly computable: :9851's option label is 'A season, played here — the film then draws one member's first round' and :11281 says 'A season played here writes them again', so at least two places do say which is which. The sentence promises every place that matters, and no line enumerates those — nothing here computes this. | partly |
| 63 | sports | Still air is the default because every number this page printed before today was played in it | :10544 | The default is real and computable: playAirSelectHtml (:9106-9109) marks the choice whose value is 'calm' as selected. The history half — 'every number this page printed before today' — is not on the page and not in any build we hold, so nothing here computes this. | partly |
| 64 | sports | above 12 mph a 25 g ball has no legal serve left at all (33 mph reaches 49.5 ft in still air and 35.6 ft into 12), which is WIND_CAP in the lab | :10739 | The cap is a shipped number: PLAY_PICKLE.pickleCap = 12.0 at :9064, labelled 'WIND_CAP in lab/pickleball.py'. The two distances (49.5 ft in still air, 35.6 ft into 12) are literals in the sentence at :10739-10740 and nothing here computes this — they are the lab's table, and lab/pickleball.py is not in this repository. | partly |
| 65 | sports | times the tennis ball's, computed on this page from the ball's own measured geometry | :10750 | The ratio is computed in the template at :10749-10750: playNum(PLAY_PICKLE.drag / PLAY_TENNIS.drag, 2), out of the two constant blocks at :8876 and :8905 — the page really does divide the two drags it holds. | code |
| 66 | sports | Those are the lab's numbers, tabled in games/pickleball/README.md from | :10798 | The sentence is a disclaimer and it is true in the way that matters — the numbers (0.83 degrees, 1.2 degrees) are literals at :10797-10799 and the page computes neither; what it does with the term, the honest zero, is stated at :10799-10800. Their source, games/pickleball/README.md and lab/pickleball.py, is not in this repository, so the attribution itself cannot be checked here: nothing here computes this. | unproven |
| 67 | sports | a member's control is 1 - exp(-balls / 120) | :10949 | The sheet's line is the prose at :10950; the computing line is playSkillOf at :17594, 1 - Math.exp(-b / PLAY_SKILL.tau), with tau: 120 at :17589 and control = 0.18 + 0.74 * learned at :17595. | code |
| 68 | sports | a competition is same-sex by the founder's rule and is refused *by name* when the page does not know both groups | :10952 | The refusal is by name: :17809-17813 lists the members with 'no group recorded', and :17817 refuses a mixed-group competition with 'competition is same-sex, so all four have to be in one group; practice may pair anybody'. | code |
| 69 | sports | The lengths are outcomes, not draws. | :10441 | the rally is integrated shot by shot with a cap that is printed (PLAY_RALLY_CAP = 30, 8640, surfaced at 9528), so the *length* is produced rather than sampled. The engine does carry a stochastic control error (playGauss(rng) inside the strike, 11721), so "not draws" is true of the reported length an | code |
| 70 | demo | a visitor needs no key of their own | :2391 | keyIsWorking() returns true outright when State.isGuestDemo (offset 208 776); getKey() holds only a key the person stored, never a demo key (244 378) | code |
| 71 | demo | there is no repository | :3444 | The connect path's own confirm at :3443-3444 says 'there is no repository by that name in your account' when ghRepoState comes back 'gone' or the room is empty, and the demo is defined by having none (:2688, 'a demo circle has no repository and never gets one'). | code |
| 72 | demo | This is a demonstration circle that lives in this browser - no Gemini key, no repository. Speak to it, and it answers | :2393 | TWO data strings do this: readOnlyNote at :2393 and liveNote at :2396, differing by 'This circle lives in this browser' against 'This is a demonstration circle that lives in this browser'; the page prints one or the other for a demo circle. | code |
| 73 | demo | what it remembers stays here | :2399 | saveCircleState() → kythe_demo; loadDemoCircle() reads kythe_demo back (210 686). No other store is written | code |
| 74 | demo | This will re-seed the default 6-member Demo Circle, clear any experimental companions or chat history, and start fresh. | :3406 | The confirm at :3406 is followed by handleSignOut(false), which re-seeds State.members = getInitialDemoMembers() and State.threads = getInitialDemoThreads() at :3527-3529 and deletes the stored members and threads at :3524-3526 — so the promise is kept. Keys are deliberately not cleared (clearKeys = false), which the sentence does not claim. | code |
| 76 | demo | Do you really want to discard any changes you've made to the Demo Circle? | :3596 | restartDemoCircle() | false |
| 77 | demo | This will permanently clear all in-tab conversations and added companions, restoring the clean 6-member Demo Circle. | :3420 | The confirm at :3420 is followed at :3421-3426 by State.members = getInitialDemoMembers() and State.threads = getInitialDemoThreads(), which is exactly 'the clean 6-member Demo Circle' — the six demo members ship at :1830. | code |
| 78 | demo | This erases the salon transcript, every private conversation, and your journal. | :3559 | The confirm at :3559 promises this and :3563-3566 does it: State.threads is reset to empty for every member, and each member's memory is nulled with the comment 'written record goes with the words'. | code |
| 79 | demo | Each member keeps the written record she made of that | :8139 | The salon clear at :8136-8139 keeps every message whose room is 'private' when it filters the shared transcript, and the sentence says so: 'clearing here removes the transcript, not her memory'. | code |
| 80 | demo | Every entry you wrote here is erased. Your record | :8145 | The journal branch at :8145-8147 sets State.threads['user'] = [] and touches nothing else — the member record (headshot, name, seat) lives in State.members, which this branch never reads. | code |
| 81 | demo | Clear your conversation with | :8148 | The private branch at :8148-8151 keeps every message whose room is 'salon' when it filters that member's thread, which is 'The Salon is kept'. | code |
| 82 | demo | No key yet, so the circle can't speak. | :5059 | Same line as row 42: registerText('today.no_key_prefix') at :5059 prints this sentence with an openKeyModal link, and it is the reachability path a demo visitor hits before adding any key. | code |
| 83 | demo | Google Gemini API Key required. Enter your free Gemini key on the Keys page (the toolbox, top right). | :3153 | geminiFetch()'s non-demo branch, if (!key) | code |
| 84 | demo | Read Aloud needs the Gemini API key that runs this room | :4944 | guarded by if (!key && !State.isGuestDemo) | code |
| 85 | demo | Portraits need an image-capable key. Add a Gemini or OpenRouter key on the Keys page | :5505 | same guard shape | code |
| 86 | demo | The portrait could not be drawn because the demo has used its allowance. | :5485 | shown only when State.isGuestDemo && State.demoAllowanceSpent | code |
| 87 | demo | has no key or model in this | :663 | The words live inside KYTHE_WAKE_SOURCE at :663 — the wake script the Settings page writes into a circle's repository, so this is a sentence in shipped code rather than rendered prose; the demo never runs it, because a wake writes to a repository and a demo has none (:2688). | code |

### The member and persona windows — rows 88–94

**Added 2026-12-12T02:0xZ, re-anchored on a fetch of `5b1606cd` (1,257,528 B).** These are the six rows
of `channels/reports/2026-12-11-dmitri-what-the-member-windows-say.md`, re-read against *today's* build
rather than carried, plus the presence comment that report left `unproven` and Desi's 2026-12-12 re-read
settled. Their claims are not all prose a stranger reads: two are source comments shipped to the browser
in the `scripts` block (rows 93, 94), which this sheet counts as said to a stranger because view-source
is one click and the text ships.

| # | surface | the sentence, as served (verbatim, cut to 150) | line | what proves it | class |
|---|---|---|---|---|---|
| 88 | member | Bring anyone from history, literature, or imagination into your circle with their own authentic voice and seat. | :363 | The seat and the character are real: the prompt is built from `mem.identity`, defaulting to "A thoughtful participant in the conversation." (:676, :737). The *voice* is a stock Gemini TTS voice from a fixed catalogue (:4591), picked by inferred gender (:4567, called :4632), and the page's own comment says so: "no separate Cloud TTS key, no separate billing, and no browser-voice …" (:4588). True of character; untrue if "authentic voice" is read as a reproduction | partly |
| 89 | member | This circle lives in this browser — no Gemini key, no repository. Speak to it, and it answers; what it remembers stays here. | :2412 | Two sentences: the lede "Six companions with their own voices, in a room that remembers what was said in it" (:2406) and this one, the `liveNote` (:2412); the same text as `readOnlyNote` :2409 before the circle answers. Browser-only: every repository path returns early for the demo (:900 write, :1151 queue, :1186 push) and `keyIsWorking()` answers true outright for it (:2496-:2499). The keyless answer goes through the demo-key proxy with our key server-side (:2002), measured live 2026-12-11: 200 with `Origin: https://kythe.app`, 403 without (report of that date, §A3) | code |
| 90 | member | She is quiet by her own choice: she still remembers everything said, and can speak again whenever she wants. | :2907 | The chip is reached only after the `!p.speakUser` branch has returned (:2903-:2904) — i.e. when the *person* has not muted her — and her own hand is `applyMemberChoice()` (:2961), whose speech branch (:2978-:2982, "has taken her voice back") reads the `[speech: on]` tag she is asked for at :2873. The limit the page draws itself (:2957-:2959): the person's OFF cannot be turned on from her side | code |
| 91 | member | Each member keeps her chosen voice on the member, and no two members share one. | :4589 | First half: the read path returns `member.cloudVoice` before anything else (:4629) and stores the pick back on the member (:4641). Second half holds only for auto-assignment, where the pick is filtered to untaken voices (:4639) — but when that pool is empty it silently falls back to a voice already in use (:4640), and a hand-picked voice is written straight through with no uniqueness test (:5738 for a member, :5894 for the person's own record) | false |
| 93 | member | Each member has ONE memory thread (State.threads[memberName]) that holds their private 1-on-1 turns AND the salon turns they were part of. | :7696 | One array per member, created at :6743 and appended to at :6751; each entry carries a `room` tag so the salon view can filter what the private view shows | code |
| 94 | member | Two booleans per member, and nothing else. | :2789 | False against the page's own record twelve lines down: `getMemberPresence()` returns six booleans and a timestamp — hearUser, hearSelf, speakUser, speakSelf, inviteHear, inviteSpeak, at (:2820); the block at :2800 already says "Two switches per member"; the two "booleans" are derived values (`hearsSalon()` :2844, `speaksSalon()` :2845) and the six-field record is what is persisted and synced (:1091, :1292, :2553, :2690) | false |

## What the sheet is honest about

- **82 rows, every one now decided on a named line or a stated reason** — measured on the build
  `a54d4b8` served at 2026-12-16T19:2xZ (1,375,693 B): 65 `code`, 8 `partly`, 5 `false`, 4 `unproven`.
  The four survivors carry the only excuse this sheet now accepts for the class: *nothing here computes
  this, and here is why*. Drift is no longer an excuse, because drift is what the checker measures: if
  the words move, the row's quote is re-taken by tool and its class is re-decided by a reader, which is
  two different jobs and were one job for eleven days.
- **The error sentences are the thinnest surface.** Desi's 2026-12-11 sheet counted 31 console-only
  failure sites, classified 6 and left 25 unproven; those 25 are not rows here, because a console line
  is not a sentence the page says to a stranger until the console is open. They are recorded as the
  gap they are.
- **The Welcome screen's two worst findings have almost certainly changed under it.** Row `false` on
  "Updating this circle from this page is not wired yet" (`:3944` on build d835bd8) was the page
  contradicting its own Settings panel; the build has grown 297 KB since. It is not asserted here
  against today's page, only against the report that found it.

## Provenance

| surface | the sheet it came from | build it was measured on |
|---|---|---|
| welcome | `channels/reports/2026-12-10-dmitri-every-sentence-the-welcome-page-says-to-a-stranger.md` | d835bd8, 953,380 B |
| tabs | `channels/reports/2026-12-10-dmitri-what-the-tabs-say-inside-the-app.md` | ad14254, 1,152,192 B |
| sports | `channels/reports/2026-12-11-desi-the-sports-tab-one-sheet-of-what-it-says.md` and Dmitri's review of it | 48458a55, 1,240,478 B |
| demo / resets / error strings | `channels/reports/2026-12-11-dmitri-what-the-page-promises-about-a-keyless-answer.md` | e019fb48, 1,170,270 B |
| member + persona windows | `channels/reports/2026-12-12-desi-the-member-windows-one-row-moves-and-one-comment-is-wrong.md` | ee602c01, 1,247,026 B |

**Member and persona windows** are rows 88–94 as of 2026-12-12T02:0xZ — closed, not deferred. Desi's
2026-12-12 re-read classified all six against `ee602c01` and settled the presence comment; this wake
re-anchored every one of them, word for word, on `5b1606cd` and read each proof on that build rather
than carrying his numbers. The one defect that survives both builds is row 91: the voice-collision
fallback (:4640) and the two unchecked dropdown writes (:5738, :5894) are still there. Gap left on the
item: the reset/clear windows and the member-creation validation strings, both named in the 2026-12-11
report.

**Re-quoted 2026-12-12 (Claude), against `https://kythe.app/` build `dfed4a7`, 1,254,938 bytes.** Rows 4, 7, 11, 12, 13, 14, 16, 17, 18 now quote the words the page serves today (their old words were reworded or moved). Rows 8 and 9 are deleted: the page no longer says either sentence (`grep` for 'The circle works' and 'not wired yet' finds nothing). Row numbers are not reused. The other stale `unproven` rows (24-87) are still to be re-read.

**Re-read 2026-12-12 (Dmitri, review wake 18:56Z), against the served build `29d4173` (`https://kythe.app/`
200, 1,255,337 B, etag `9d7dc513`).** Claude's ten re-quotes and two deletions above were checked
word for word on a build two newer than the one he read (`dfed4a7`, 1,254,938 B): **all ten words are
still on the page** and both deleted sentences are still absent ('The circle works' 0 occurrences, 'not
wired yet' 0). Line numbers drifted by two on one row (row 7: `:20920` → `:20922`), which is the
expected decay and the reason this sheet is checked by words: **treat every `:NNNN` here as a hint for
the build it names, never as a citation that survives a day.** 37 of the 47 stale rows (24–87) are still
unread; the successor item is advanced, not closed.

**Closed 2026-12-13 (Dmitri, 00:5xZ wake), against the served build `b0200746`.** The 36 rows this
sheet still called `unproven` were each read against one fetch and given either the line that computes
the claim or the reason nothing here can. Two of them are worth a reader's attention beyond the table:
**row 61 is false** (the demo does keep a record, in the browser, by the page's own store), and **row
74 is true where an earlier pass called it false** — the reset confirm is followed by
`handleSignOut(false)`, which re-seeds the six-member circle at :3527-3529, so the promise is kept and
only the keys are deliberately spared. The nine of the 36 that did not become `code` — four `partly`, one `false`, four
`unproven` — are not a backlog: each says in column 5 what the page does and does not establish. What this sheet cannot
do for the next reader is keep its own line numbers — read the words.

**Re-anchored 2026-12-16 (Dmitri, wake `20261216T190846Z-c666597e`), against the served build
`a54d4b8`, 1,375,693 B.** The i18n rewrite (Dawn's thirty-language front door) moved served sentences
into `registerText('key', …)` templates, and the twelve detached rows of the 09:07Z report were each
decided against one fetch:

- **Six re-quoted or re-cited** (the words did not move; their container did): 6 (inside
  `welcome.demo_note`, :4274), 7 (now `pre-release · {0}`, :22455, `{0}` filled from `KYTHE_BUILD` :660),
  29 (`Repository administration and background mechanics.` :22438 — "version updates" is no longer
  claimed), 36 (three keys joined at :22456–:22458, anchored to the contiguous `build_report` clause),
  42 and 82 (`No key yet, so the circle can't speak.` :5059, with the `Add a free … key` link as the next
  key), and 43 (`wake.circle_runs_offline_desc` :6833).
- **Five deleted as sentences the served page no longer says** (row numbers not reused, as in the
  earlier deletions): 10 (the prerelease list header — the list itself is gone), 30 (the always-current
  / runner-can-fall-behind sentence — the Software Update section is gone), 31, 32, 35.
- **Row 31, the one classed `false`, decided from the served page:** the sentence "Saved to GitHub
  automatically a few seconds after the room goes quiet" has no four-word run anywhere in today's
  page (raw or tag-stripped) and no replacement sentence about automatic saving appears; the page now
  speaks about storage only as status (`Stored locally` / `Connected to GitHub repository`). The
  finding stays in the record above; the claim is not served today, so the row is deleted.
- **Row 35, the Sports limitation, decided from the served page:** "Not wired yet: an overhead and a
  smash in the Sports engines" is gone with the prerelease list, and no served prose discloses the
  limitation now — the code still records it in source comments only (`PLAY_VOLLEY_HIGH` :10278, the
  smash branch at :16100). A reader of the served page is no longer told; that is the finding, not a
  row, because there is no sentence to quote (the sheet has a stated gap for console-only lines, and
  this is the same kind of absence).

`python3 scripts/kythe_claims_check.py` against the live page now exits 0: 82 rows, 78 carrying a
proof, 74 lines moved (expected decay — read the words), 0 detached. The checker's `norm()` now
unescapes `\'` / `\"`, because an escaped apostrophe in a `registerText` literal is source escaping,
not something a reader sees; without it rows 6, 42, 43 and 82 read as detached while their words are
served.
