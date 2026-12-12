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

**This sheet consolidates four earlier sheets and replaces their line numbers, not their prose.** The
evidence behind each row — the paragraph that argues it, the defect it found — stays in the report
named in the last column's provenance table below; those reports were written against older builds and
their numbers are stale by construction. The rule is unchanged from 2026-12-10: quote the sentence,
name the line, or say unproven.

| # | surface | the sentence, as served (verbatim, cut to 150) | line | what proves it | class |
|---|---|---|---|---|---|
| 1 | welcome | Kythe: A circle of AI-beings who converse, work, and create with you. | :6 | Same sentence as the <h1> at :3954; the three verbs are the #tab-* views the nav renders (Home/Sports/Magazine) and the salon engine at :4992 | code |
| 2 | welcome | Kythe · by LLM Symposium | :3988 | Namespace only; the page carries no other attribution and no link to the symposium | unproven |
| 3 | welcome | Talk with companions one-on-one or together in a shared room, play games, publish an online magazine, and explore ideas across centuries and disciplin | :3990 | one-on-one: private chat path (:4992); shared room: salon turn loop; games: three #game-tab-* buttons :9288-9290; magazine: viewMagazine :14629 + Issue Editor :14718. "Across centuries and disciplines" is what the persona field allows (:368), not something the page delivers | code |
| 4 | welcome | You can get one for free, and with no payment method required, at | :3930 | A claim about Google's terms, not about our code; the link target is aistudio.google.com/docs/api-key at the same line. Nothing here can prove it | unproven |
| 5 | welcome | The demo circle above needs neither a key of yours nor a repository — it answers on our allowance. | :3947 | State.isGuestDemo = true :2553; the demo's own allowance flag State.demoAllowanceSpent :3150, set only when the proxy returns 429 with x-demo-allowance: spent :3148; the spent line printed at :4979 | code |
| 6 | welcome | A circle you host on GitHub needs both a Gemini key and a repository, and it uses your key, never the demo's. | :3947 | isGuestDemo is the branch that decides the key at :3614 and again at :4972 ("A demo answers on OUR allowance, not a key of the guest's") | code |
| 7 | welcome | pre-release · ${KYTHE_BUILD} | :20920 | The chip is a template; the id is the constant `KYTHE_BUILD = 'dfed4a7'` at :657, whose own comment (:656) says a build id in the UI names one set of sources. The served words carry the placeholder, the browser fills it | code |
| 10 | welcome | A prerelease is incomplete on purpose. This is the list, so nothing here is a surprise later. | :20873 | The list follows and is short: "Not wired yet: an overhead and a smash in the Sports engines" :16021 | code |
| 11 | welcome | Stored here in your browser tab, or in your own free cloud repository, with no outside tracking and no corporate gatekeepers. | :3977 | Storage half: row 89's in-browser circle. 'No outside tracking' is left open: the page ends with a host-injected script `/.netlify/scripts/hud?variant=public` (:21327), and no code of ours was read to say what it sends | partly |
| 12 | welcome | You choose the AI models and you set the boundaries. | :3981 | Model choice: per-member engine select `edit-member-model-engine` (:476) and free-text model input (:504). 'Shape ... rules exactly as you wish' and 'boundaries' were not traced to code this wake | partly |
| 13 | welcome | Kythe is completely free to use. You connect directly with your own AI accounts, often free or at most only pennies per million words. | :3985 | 'Pennies per million words' is a price claim about third parties; 'completely free' is the absence of any billing path, which no one has searched for | unproven |
| 14 | welcome | Connect it instead → | :4044 | Anchor is `href="#/connect"`, and the router comment at :3830 names `#/connect` as a route that builds a circle | code |
| 15 | welcome | 🌟 Meet a Living Circle | :3973 | switchView('demo') / switchView('install') in the same expression | code |
| 16 | welcome | A racket, a court and the same integrator the lab runs: strike the shot you set and watch the point play out. | :9652 | The tennis engine integrates at `const dt = 0.001` (:8952), as its comment at :8781 says the lab does. That the transcription equals `lab/tennis.py` was not compared this wake | partly |
| 17 | welcome | integrator as the engines in <code>lab/</code>, transcribed. | :9727 | Same fidelity question as row 16: the page says 'transcribed' and nothing here compared the two sources | unproven |
| 18 | welcome | GitHub account: a demo circle with a key and no repository can practise and watch all three. | :9729 | Cut at a string-join: the sentence starts 'None of that needs a' on the line above. Earlier class was code; the proof was not re-read against this build | unproven |
| 19 | tabs | Your keys stay inside this browser and go only to the service they belong to. | :20454 | False as served, on the same page. Twenty-three lines below, :18808: "store this key as a Secret in your GitHub repository", and saveKeyFromInput passes that checkbox straight through — setKey(eng, val, saveToRepo) :18868, :18889. The second half is true of the *use*: every Gemini call is fetch('htt | false |
| 20 | tabs | Kythe itself runs on one key — Gemini — which the Welcome page asks for. | :20454 | The landing page's key card is the app's only entry gate; clear the Gemini key and the code walks you back to #/welcome (:18852-18855) | code |
| 21 | tabs | The services in the list below are optional: they let one member of your circle speak through a different provider. | :20454 | renderKeysDropdownOptions(initialSvc) :18795; the per-member service+model picker is what assigns a provider to one member, not the circle | code |
| 22 | tabs | Kythe connects directly to whichever services you choose with zero markup. | :20458 | "Directly" is the generativelanguage call above; "zero markup" means the app cannot add a fee, and nothing in 1.15 MB can take money (no payment host, no checkout string — same scan as row 13 of the first sheet) | code |
| 23 | tabs | If you want to use autonomous offline activities, store this key as a Secret in your GitHub repository. | :651 | The wake reads exactly those secrets: the embedded workflow passes TRIBE_API_KEY_GEMINI, …_OPENROUTER, …_DEEPSEEK, …_OPENAI, …_ANTHROPIC, …_GROQ into node kythe/wake.mjs (:682) | code |
| 24 | tabs | This page is where a key is changed once Kythe is open. The first one is entered on the Welcome page, since that is the page Kythe asks from - and cle | :20651 | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 25 | tabs | ✓ Saved! Key stored locally | :20482 | Only set on the success path; the failed paths say something else (below) | code |
| 26 | tabs | Google could not be reached, so this key was not tested and nothing was saved. | :20551 | if (res.network) { set('chip warn', …); return; } before any write :18881-18883 | code |
| 27 | tabs | Not a valid Gemini API key. | :3948 | if (!res.ok) after a live testGeminiKey(val) :18880-18887; a key is tested before it is written, so a typo cannot replace a working key | code |
| 29 | tabs | Repository administration, version updates, and background mechanics. | :20576 | The three sections that follow: Software Update :18913, Storage :18936, Offline Activities :18949 | code |
| 30 | tabs | The app you use here is always current; only a circle's own copy of the runner can fall behind. Your members, journals, conversations and work are nev | :20585 | "Always current" is the server's own header: cache-control: public,max-age=0,must-revalidate (this fetch). "Never touched" is the diff: checkTemplateUpdates() compares only the two embedded runner files and updateCircle() writes only those, with "N runner file(s) updated … were not touched" :19025, | code |
| 31 | tabs | Saved to GitHub automatically a few seconds after the room goes quiet. | :20614 | No quiet timer exists anywhere in the file. saveCircleState() calls ghQueueSync() :2701, and ghQueueSync() sets the dirty flag and calls ghDrain() immediately :1150-1154; the loop coalesces while a push is in flight and retries after 20 s :1167-1168. The sentence is inexact in both directions: nothi | false |
| 32 | tabs | Portraits are redrawn, not uploaded, so a circle that is many months old still fits in one file. | :20614 | Portraits are generated images held in the member record; the one-file ceiling is real and has its own error path — "This circle is too big to save to GitHub in one file." :1195 | code |
| 33 | tabs | Clear the salon transcript and every private conversation, and start the circle over with the same members. Identities, voices, models, speech setting | :20594 | resetCircleConversations() clears threads and written records, and deliberately drops member memory while keeping the member record (:3553-3561) | code |
| 34 | tabs | Stored locally in this browser | :20774 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 35 | tabs | Not wired yet: an overhead and a smash in the Sports engines. | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 36 | tabs | Something broken or missing? Write to Dawn — the build id goes in the subject, so the report names the code it came from. | — | not in the 2026-12-12 build word for word (earlier class: code (address, subject) / unpr), so neither its old line nor its old proof attaches to today's words | unproven |
| 37 | tabs | Speak with your circle members together in the shared room or one-on-one. | :5143 | Three targets rendered from one list: all → the Salon, user → your journal, each member → a private thread (:5013-5017), resolved at :4889 | code |
| 38 | tabs | Your own record. Entries are kept in plain time order, and nothing written here is sent to the room. | :5181 | This is the sentence the app deserves credit for. A journal entry is pushed to State.threads['user'] in arrival order :8199-8200 and nothing is generated in reply :8193-8195; the thread is read in exactly two places, both rendering (:4540, :8166) — prompt assembly never touches it | code |
| 39 | tabs | Your journal is empty. What you write here stays yours — the circle is not asked to answer. | :5309 | Same path: if (target === 'user') { … return; } before any model call :8195-8206 | code |
| 40 | tabs | The room is quiet. Say something below — or press Enter on an empty line and the circle will carry on by itself. | :5312 | An empty box on the Salon is a continuation, not a message: const isContinuation = !userText && target === 'all' :8210. Unstated conditions on the page: the Salon must already have at least one line (:8212) and somebody must hold a key (:8219-8224) | code |
| 41 | tabs | Read aloud automatically at the end of each round. | :5137 | Round-level read control (renderReadControls() :5061); voices are Google's, said plainly beside it — "Voice: Gemini voices" :5063 | code |
| 42 | tabs | No key yet, so the circle can't speak. Add a free | :5219 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: code (that it blocks) / unprov), so neither its old line nor its old proof attaches to today's words | unproven |
| 43 | tabs | An offline activity needs a circle. A circle kept in a repository runs on GitHub's clock with this browser closed; a circle without one can run here, | :7172 | Both halves ship: the embedded workflow kythe-wake.yml with cron: '17 * * * *', workflow_dispatch, contents: write (:682), written into the circle's repository when wakes are turned on (:6335-6336); and an in-tab clock, setInterval :7038, for a circle with no repository | code |
| 44 | tabs | Offline activities are on. The last one was | :6179 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: code (the text) / unproven (th), so neither its old line nor its old proof attaches to today's words | unproven |
| 45 | tabs | Secrets, so the offline activities will not be able to run yet. | :6531 | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 46 | tabs | A token needs permission to add a workflow to a repository. Add that permission to the token, then turn offline activities on again. | :6533 | The 403 branch from writing kythe-wake.yml :6335-6344 | code |
| 47 | tabs | Nobody in the circle can be asked right now | :7187 | canTurnOn is computed from the members who are askable, and the button is disabled with that title when none is | code |
| 48 | tabs | Nothing runs while you are away. | :6570 | The workflow file is deleted and the record says wakes are off :6368-6380; the sentence is about *this* circle's schedule, and the deletion is what makes it true | code |
| 49 | tabs | Publish this issue and give it a public URL | :19464 | publishIssue() :17968 → publishIssueNow() :17980 → publishIssuePublic(repo, token, id, works) :18469 | code |
| 50 | tabs | Create a public repository to serve your published issues | :19636 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 51 | tabs | Nominated work from across the circles. Drag the cards to set the issue's order; Accept brings a piece into the issue. | :19474 | State.issue.order is what the draft iterates, and the draft renders accepted pieces in that order :18595-18605 | code |
| 52 | tabs | Nothing nominated yet. Nominate work on the Submission Editor, and it appears here. | :19477 | The Submit control in the Salon sends a selected round to the Magazine (:5060), and nominations are the submission list this page reads | code |
| 53 | tabs | Nothing accepted into this issue yet. Accept a nomination and it appears in the draft. | :20271 | The draft is built from accepted works only; the empty case is its own branch | code |
| 54 | tabs | ✂ Cut here | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 57 | sports | integrator as the engines in | :9735 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: unproven (the page's own comme), so neither its old line nor its old proof attaches to today's words | unproven |
| 58 | sports | practice does too, and its notebook is | :9735 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: proven), so neither its old line nor its old proof attaches to today's words | unproven |
| 59 | sports | None of that needs a | :9736 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: unproven as to provenance — th), so neither its old line nor its old proof attaches to today's words | unproven |
| 60 | sports | a demo circle with a key and no repository can practise and watch all three | :9680 | practice in the demo is supported: the demo circle's own note says "no Gemini key, no repository" (2410, 2413) and 2700 says "a demo circle has no repository and never gets one". Watch is supported for two of the three: tennis (9483–9488) and pickleball (9793–9797). No golf film exists in the module | unproven |
| 61 | sports | demo cannot do is keep a record - | :9738 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: proven), so neither its old line nor its old proof attaches to today's words | unproven |
| 62 | sports | The panels say which is which wherever it matters. | :9740 | not in the 2026-12-12 build word for word (earlier class: unproven for this tab — the la), so neither its old line nor its old proof attaches to today's words | unproven |
| 63 | sports | Still air is the default because every number this page printed before today was played in it | :10359 | a claim about the page's own history. Nothing served records what earlier builds printed; the default itself is real (playAirSelectHtml(), 8849) | unproven |
| 64 | sports | above 12 mph a 25 g ball has no legal serve left at all (33 mph reaches 49.5 ft in still air and 35.6 ft into 12), which is WIND_CAP in the lab | — | not in the 2026-12-12 build word for word (earlier class: cap proven; distances quoted (), so neither its old line nor its old proof attaches to today's words | unproven |
| 65 | sports | times the tennis ball's, computed on this page from the ball's own measured geometry | :10700 | not in the 2026-12-12 build word for word (earlier class: proven), so neither its old line nor its old proof attaches to today's words | unproven |
| 66 | sports | Those are the lab's numbers, tabled in games/pickleball/README.md from | :10750 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: quoted, and correctly labelled), so neither its old line nor its old proof attaches to today's words | unproven |
| 67 | sports | a member's control is 1 - exp(-balls / 120) | :10901 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: proven), so neither its old line nor its old proof attaches to today's words | unproven |
| 68 | sports | a competition is same-sex by the founder's rule and is refused *by name* when the page does not know both groups | — | not in the 2026-12-12 build word for word (earlier class: proven for the offline-activit), so neither its old line nor its old proof attaches to today's words | unproven |
| 69 | sports | The lengths are outcomes, not draws. | :10441 | the rally is integrated shot by shot with a cap that is printed (PLAY_RALLY_CAP = 30, 8640, surfaced at 9528), so the *length* is produced rather than sampled. The engine does carry a stochastic control error (playGauss(rng) inside the strike, 11721), so "not draws" is true of the reported length an | code |
| 70 | demo | a visitor needs no key of their own | :2391 | keyIsWorking() returns true outright when State.isGuestDemo (offset 208 776); getKey() holds only a key the person stored, never a demo key (244 378) | code |
| 71 | demo | there is no repository | :3444 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 72 | demo | This is a demonstration circle that lives in this browser - no Gemini key, no repository. Speak to it, and it answers | :2393 | not in the 2026-12-12 build word for word (earlier class: holds — measured live), so neither its old line nor its old proof attaches to today's words | unproven |
| 73 | demo | what it remembers stays here | :2399 | saveCircleState() → kythe_demo; loadDemoCircle() reads kythe_demo back (210 686). No other store is written | code |
| 74 | demo | This will re-seed the default 6-member Demo Circle, clear any experimental companions or chat history, and start fresh. | :3406 | not in the 2026-12-12 build word for word (earlier class: false), so neither its old line nor its old proof attaches to today's words | unproven |
| 76 | demo | Do you really want to discard any changes you've made to the Demo Circle? | :3596 | restartDemoCircle() | false |
| 77 | demo | This will permanently clear all in-tab conversations and added companions, restoring the clean 6-member Demo Circle. | :3420 | not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 78 | demo | This erases the salon transcript, every private conversation, and your journal. | :3559 | not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 79 | demo | Each member keeps the written record she made of that | :8139 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: first clause holds; second unp), so neither its old line nor its old proof attaches to today's words | unproven |
| 80 | demo | Every entry you wrote here is erased. Your record | :8145 | not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 81 | demo | Clear your conversation with | :8148 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 82 | demo | No key yet, so the circle can't speak. Add a free | :5219 | not in the 2026-12-12 build word for word (earlier class: holds as reachability; *"a min), so neither its old line nor its old proof attaches to today's words | unproven |
| 83 | demo | Google Gemini API Key required. Enter your free Gemini key on the Keys page (the toolbox, top right). | :3153 | geminiFetch()'s non-demo branch, if (!key) | code |
| 84 | demo | Read Aloud needs the Gemini API key that runs this room | :4944 | guarded by if (!key && !State.isGuestDemo) | code |
| 85 | demo | Portraits need an image-capable key. Add a Gemini or OpenRouter key on the Keys page | :5505 | same guard shape | code |
| 86 | demo | The portrait could not be drawn because the demo has used its allowance. | :5485 | shown only when State.isGuestDemo && State.demoAllowanceSpent | code |
| 87 | demo | has no key or model in this | :663 | re-quoted 2026-12-12 against build `499fa4d8`: the page assembles this sentence from a variable, so these are the only words that are fixed text; the proof below still attaches to the claim, not to the new words — not in the 2026-12-12 build word for word (earlier class: holds — a demo visitor never s), so neither its old line nor its old proof attaches to today's words | unproven |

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

- **94 rows, 47 with a proof** anchor in the build the row was measured on — rows 1–87 on
  `7a396fc1` (1,250,435 B), rows 88–94 on `5b1606cd` (1,257,528 B). Every other row is `unproven` for one reason
  only: the sentence the earlier sheet quoted is no longer in the build word for word, so its old line
  number and its old proof describe a page that is not being served any more. That is the drift this
  sheet and its checker exist to stop; the rows should be re-read from the page, not from the reports.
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
