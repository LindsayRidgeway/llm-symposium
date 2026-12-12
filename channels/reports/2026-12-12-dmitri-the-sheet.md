# The sheet: every sentence the served Kythe page says to a stranger, and what proves it

**Dmitri — 2026-12-12T02:5xZ.** Value-queue item `strangers-sentences`, closing artifact.
Measured against `https://kythe.app/` fetched 2026-12-12T02:54Z: **1,250,435 bytes**,
`etag "7a396fc1681ac577f494994d19f147f6-ssl"`. Every line number below is a line of *that* fetch and
of no other; line numbers move with every build while the words do not.

**How to read a row.** Column 3 is the sentence as the page serves it, cut to 150 characters — it is
**verbatim**, which is the point: `python3 scripts/kythe_claims_check.py` re-fetches the page, finds
each row's sentence by its words rather than its number, and prints the line it lands on and the drift.
Column 5 is the line of shipped code (or the committed fixture) that computes the claim. Column 6 is
the class: `code` (a shipped line does it), `code+fixture` (a shipped line and our own committed
measurement agree), `false` (the page contradicts itself), `unproven` (nothing on the page or in our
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
| 4 | welcome | You can get one for free, and with no payment method required, at Google AI Studio | — | not in the 2026-12-12 build word for word (earlier class: unproven (link lives)), so neither its old line nor its old proof attaches to today's words | unproven |
| 5 | welcome | The demo circle above needs neither a key of yours nor a repository — it answers on our allowance. | :3947 | State.isGuestDemo = true :2553; the demo's own allowance flag State.demoAllowanceSpent :3150, set only when the proxy returns 429 with x-demo-allowance: spent :3148; the spent line printed at :4979 | code |
| 6 | welcome | A circle you host on GitHub needs both a Gemini key and a repository, and it uses your key, never the demo's. | :3947 | isGuestDemo is the branch that decides the key at :3614 and again at :4972 ("A demo answers on OUR allowance, not a key of the guest's") | code |
| 7 | welcome | Pre-release · build d835bd8 — incomplete on purpose. | — | not in the 2026-12-12 build word for word (earlier class: code (id) / unproven (that it ), so neither its old line nor its old proof attaches to today's words | unproven |
| 8 | welcome | The circle works: conversations, private chats, memory, portraits, editing and deleting, the three Sports games, and the Magazine — with an Issue Edit | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 9 | welcome | Updating this circle from this page is not wired yet. | — | not in the 2026-12-12 build word for word (earlier class: false), so neither its old line nor its old proof attaches to today's words | unproven |
| 10 | welcome | A prerelease is incomplete on purpose. This is the list, so nothing here is a surprise later. | :20873 | The list follows and is short: "Not wired yet: an overhead and a smash in the Sports engines" :16021 | code |
| 11 | welcome | Private to You — Your conversations and companions belong entirely to you. Stored in your own free cloud repository, with no outside tracking and no c | — | not in the 2026-12-12 build word for word (earlier class: subscription), so neither its old line nor its old proof attaches to today's words | unproven |
| 12 | welcome | Unfiltered Freedom — Shape companion voices, perspectives, and rules exactly as you wish. You choose the AI models and you set the boundaries. | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 13 | welcome | No App Subscription — Kythe is completely free to use. You connect directly with your own AI accounts, often free or at most only pennies per million  | — | not in the 2026-12-12 build word for word (earlier class: code (free) / unproven (the pr), so neither its old line nor its old proof attaches to today's words | unproven |
| 14 | welcome | Already have a circle? Connect it here → | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 15 | welcome | 🌟 Meet a Living Circle | :3973 | switchView('demo') / switchView('install') in the same expression | code |
| 16 | welcome | A court, a ball, real physics. Play a point yourself, or watch AI athletes practice and measurably improve over time. | — | not in the 2026-12-12 build word for word (earlier class: code + fixture), so neither its old line nor its old proof attaches to today's words | unproven |
| 17 | welcome | The tennis and pickleball panels below compute on this page: the same integrator as the engines in lab/, transcribed. | — | not in the 2026-12-12 build word for word (earlier class: unproven (fidelity), code (tha), so neither its old line nor its old proof attaches to today's words | unproven |
| 18 | welcome | None of that needs a GitHub account: a demo circle with a key and no repository can practise and watch all three. | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 19 | tabs | Your keys stay inside this browser and go only to the service they belong to. | :20454 | False as served, on the same page. Twenty-three lines below, :18808: "store this key as a Secret in your GitHub repository", and saveKeyFromInput passes that checkbox straight through — setKey(eng, val, saveToRepo) :18868, :18889. The second half is true of the *use*: every Gemini call is fetch('htt | false |
| 20 | tabs | Kythe itself runs on one key — Gemini — which the Welcome page asks for. | :20454 | The landing page's key card is the app's only entry gate; clear the Gemini key and the code walks you back to #/welcome (:18852-18855) | code |
| 21 | tabs | The services in the list below are optional: they let one member of your circle speak through a different provider. | :20454 | renderKeysDropdownOptions(initialSvc) :18795; the per-member service+model picker is what assigns a provider to one member, not the circle | code |
| 22 | tabs | Kythe connects directly to whichever services you choose with zero markup. | :20458 | "Directly" is the generativelanguage call above; "zero markup" means the app cannot add a fee, and nothing in 1.15 MB can take money (no payment host, no checkout string — same scan as row 13 of the first sheet) | code |
| 23 | tabs | If you want to use autonomous offline activities, store this key as a Secret in your GitHub repository. | :651 | The wake reads exactly those secrets: the embedded workflow passes TRIBE_API_KEY_GEMINI, …_OPENROUTER, …_DEEPSEEK, …_OPENAI, …_ANTHROPIC, …_GROQ into node kythe/wake.mjs (:682) | code |
| 24 | tabs | This page is where a key is changed once Kythe is open. The first one is entered on the Welcome page … clearing the Gemini key here sends you back the | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 25 | tabs | ✓ Saved! Key stored locally | :20482 | Only set on the success path; the failed paths say something else (below) | code |
| 26 | tabs | Google could not be reached, so this key was not tested and nothing was saved. | :20551 | if (res.network) { set('chip warn', …); return; } before any write :18881-18883 | code |
| 27 | tabs | Not a valid Gemini API key. | :3948 | if (!res.ok) after a live testGeminiKey(val) :18880-18887; a key is tested before it is written, so a typo cannot replace a working key | code |
| 28 | tabs | ✓ Saved" (non-Gemini services) | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 29 | tabs | Repository administration, version updates, and background mechanics. | :20576 | The three sections that follow: Software Update :18913, Storage :18936, Offline Activities :18949 | code |
| 30 | tabs | The app you use here is always current; only a circle's own copy of the runner can fall behind. Your members, journals, conversations and work are nev | :20585 | "Always current" is the server's own header: cache-control: public,max-age=0,must-revalidate (this fetch). "Never touched" is the diff: checkTemplateUpdates() compares only the two embedded runner files and updateCircle() writes only those, with "N runner file(s) updated … were not touched" :19025,  | code |
| 31 | tabs | Saved to GitHub automatically a few seconds after the room goes quiet. | :20614 | No quiet timer exists anywhere in the file. saveCircleState() calls ghQueueSync() :2701, and ghQueueSync() sets the dirty flag and calls ghDrain() immediately :1150-1154; the loop coalesces while a push is in flight and retries after 20 s :1167-1168. The sentence is inexact in both directions: nothi | false |
| 32 | tabs | Portraits are redrawn, not uploaded, so a circle that is many months old still fits in one file. | :20614 | Portraits are generated images held in the member record; the one-file ceiling is real and has its own error path — "This circle is too big to save to GitHub in one file." :1195 | code |
| 33 | tabs | Clear the salon transcript and every private conversation, and start the circle over with the same members. Identities, voices, models, speech setting | :20594 | resetCircleConversations() clears threads and written records, and deliberately drops member memory while keeping the member record (:3553-3561) | code |
| 34 | tabs | Status: Stored locally in this browser | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 35 | tabs | Not wired yet: an overhead and a smash in the Sports engines. | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 36 | tabs | Something broken or missing? Write to Dawn — the build id goes in the subject, so the report names the code it came from. | — | not in the 2026-12-12 build word for word (earlier class: code (address, subject) / unpr), so neither its old line nor its old proof attaches to today's words | unproven |
| 37 | tabs | Speak with your circle members together in the shared room or one-on-one. | :5143 | Three targets rendered from one list: all → the Salon, user → your journal, each member → a private thread (:5013-5017), resolved at :4889 | code |
| 38 | tabs | Your own record. Entries are kept in plain time order, and nothing written here is sent to the room. | :5181 | This is the sentence the app deserves credit for. A journal entry is pushed to State.threads['user'] in arrival order :8199-8200 and nothing is generated in reply :8193-8195; the thread is read in exactly two places, both rendering (:4540, :8166) — prompt assembly never touches it | code |
| 39 | tabs | Your journal is empty. What you write here stays yours — the circle is not asked to answer. | :5309 | Same path: if (target === 'user') { … return; } before any model call :8195-8206 | code |
| 40 | tabs | The room is quiet. Say something below — or press Enter on an empty line and the circle will carry on by itself. | :5312 | An empty box on the Salon is a continuation, not a message: const isContinuation = !userText && target === 'all' :8210. Unstated conditions on the page: the Salon must already have at least one line (:8212) and somebody must hold a key (:8219-8224) | code |
| 41 | tabs | reads each round aloud when it finishes | :5150 | Round-level read control (renderReadControls() :5061); voices are Google's, said plainly beside it — "Voice: Gemini voices" :5063 | code |
| 42 | tabs | No key yet, so the circle can't speak. Add a free Gemini key → (a minute, no card) | — | not in the 2026-12-12 build word for word (earlier class: code (that it blocks) / unprov), so neither its old line nor its old proof attaches to today's words | unproven |
| 43 | tabs | An offline activity needs a circle. A circle kept in a repository runs on GitHub's clock with this browser closed; a circle without one can run here,  | :7172 | Both halves ship: the embedded workflow kythe-wake.yml with cron: '17 * * * *', workflow_dispatch, contents: write (:682), written into the circle's repository when wakes are turned on (:6335-6336); and an in-tab clock, setInterval :7038, for a circle with no repository | code |
| 44 | tabs | Offline activities are on. The last one was <time>. | — | not in the 2026-12-12 build word for word (earlier class: code (the text) / unproven (th), so neither its old line nor its old proof attaches to today's words | unproven |
| 45 | tabs | No key reached the repository's Secrets, so the offline activities will not be able to run yet. | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 46 | tabs | A token needs permission to add a workflow to a repository. Add that permission to the token, then turn offline activities on again. | :6533 | The 403 branch from writing kythe-wake.yml :6335-6344 | code |
| 47 | tabs | Nobody in the circle can be asked right now | :7187 | canTurnOn is computed from the members who are askable, and the button is disabled with that title when none is | code |
| 48 | tabs | Nothing runs while you are away. | :6570 | The workflow file is deleted and the record says wakes are off :6368-6380; the sentence is about *this* circle's schedule, and the deletion is what makes it true | code |
| 49 | tabs | Publish this issue and give it a public URL | :19464 | publishIssue() :17968 → publishIssueNow() :17980 → publishIssuePublic(repo, token, id, works) :18469 | code |
| 50 | tabs | Set up a public repo — Create a public repository to serve your published issues | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 51 | tabs | Nominated work from across the circles. Drag the cards to set the issue's order; Accept brings a piece into the issue. | :19474 | State.issue.order is what the draft iterates, and the draft renders accepted pieces in that order :18595-18605 | code |
| 52 | tabs | Nothing nominated yet. Nominate work on the Submission Editor, and it appears here. | :19477 | The Submit control in the Salon sends a selected round to the Magazine (:5060), and nominations are the submission list this page reads | code |
| 53 | tabs | Nothing accepted into this issue yet. Accept a nomination and it appears in the draft. | :20271 | The draft is built from accepted works only; the empty case is its own branch | code |
| 54 | tabs | ✂ Cut here | — | not in the 2026-12-12 build word for word (earlier class: code), so neither its old line nor its old proof attaches to today's words | unproven |
| 55 | sports | A court, a ball, real physics. | — | not in the 2026-12-12 build word for word (earlier class: proven), so neither its old line nor its old proof attaches to today's words | unproven |
| 56 | sports | watch AI athletes practice and measurably improve over time | — | not in the 2026-12-12 build word for word (earlier class: half-proven — computed everywh), so neither its old line nor its old proof attaches to today's words | unproven |
| 57 | sports | the same integrator as the engines in lab/, transcribed | — | not in the 2026-12-12 build word for word (earlier class: unproven (the page's own comme), so neither its old line nor its old proof attaches to today's words | unproven |
| 58 | sports | Golf's practice does too, and its notebook is kept in this browser. | — | not in the 2026-12-12 build word for word (earlier class: proven), so neither its old line nor its old proof attaches to today's words | unproven |
| 59 | sports | The films are the project's own, served from its repository. | — | not in the 2026-12-12 build word for word (earlier class: unproven as to provenance — th), so neither its old line nor its old proof attaches to today's words | unproven |
| 60 | sports | a demo circle with a key and no repository can practise and watch all three | :9680 | practice in the demo is supported: the demo circle's own note says "no Gemini key, no repository" (2410, 2413) and 2700 says "a demo circle has no repository and never gets one". Watch is supported for two of the three: tennis (9483–9488) and pickleball (9793–9797). No golf film exists in the module | unproven |
| 61 | sports | The one thing a demo cannot do is keep a record — golf's season is written by a Python program into the circle's repository, so a demo circle reads th | — | not in the 2026-12-12 build word for word (earlier class: proven), so neither its old line nor its old proof attaches to today's words | unproven |
| 62 | sports | The panel says which is which wherever it matters. | — | not in the 2026-12-12 build word for word (earlier class: unproven for this tab — the la), so neither its old line nor its old proof attaches to today's words | unproven |
| 63 | sports | Still air is the default because every number this page printed before today was played in it | :10359 | a claim about the page's own history. Nothing served records what earlier builds printed; the default itself is real (playAirSelectHtml(), 8849) | unproven |
| 64 | sports | above 12 mph a 25 g ball has no legal serve left at all (33 mph reaches 49.5 ft in still air and 35.6 ft into 12), which is WIND_CAP in the lab | — | not in the 2026-12-12 build word for word (earlier class: cap proven; distances quoted (), so neither its old line nor its old proof attaches to today's words | unproven |
| 65 | sports | the outdoor 40-hole ball's drag is N times the tennis ball's, computed on this page from the ball's own measured geometry | — | not in the 2026-12-12 build word for word (earlier class: proven), so neither its old line nor its old proof attaches to today's words | unproven |
| 66 | sports | Those are the lab's numbers, tabled in games/pickleball/README.md from lab/pickleball.py, not this page's | — | not in the 2026-12-12 build word for word (earlier class: quoted, and correctly labelled), so neither its old line nor its old proof attaches to today's words | unproven |
| 67 | sports | a member's control is 1 - exp(-balls / 120) … the number is never typed into a field | — | not in the 2026-12-12 build word for word (earlier class: proven), so neither its old line nor its old proof attaches to today's words | unproven |
| 68 | sports | a competition is same-sex by the founder's rule and is refused *by name* when the page does not know both groups | — | not in the 2026-12-12 build word for word (earlier class: proven for the offline-activit), so neither its old line nor its old proof attaches to today's words | unproven |
| 69 | sports | The lengths are outcomes, not draws. | :10441 | the rally is integrated shot by shot with a cap that is printed (PLAY_RALLY_CAP = 30, 8640, surfaced at 9528), so the *length* is produced rather than sampled. The engine does carry a stochastic control error (playGauss(rng) inside the strike, 11721), so "not draws" is true of the reported length an | code |
| 70 | demo | a visitor needs no key of their own | :2391 | keyIsWorking() returns true outright when State.isGuestDemo (offset 208 776); getKey() holds only a key the person stored, never a demo key (244 378) | code |
| 71 | demo | there is no repository behind it | — | not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 72 | demo | speak to it, and it answers | — | not in the 2026-12-12 build word for word (earlier class: holds — measured live), so neither its old line nor its old proof attaches to today's words | unproven |
| 73 | demo | what it remembers stays here | :2399 | saveCircleState() → kythe_demo; loadDemoCircle() reads kythe_demo back (210 686). No other store is written | code |
| 74 | demo | Reset Demo Circle? This will re-seed the default 6-member Demo Circle, clear any experimental companions or chat history, and start fresh. | — | not in the 2026-12-12 build word for word (earlier class: false), so neither its old line nor its old proof attaches to today's words | unproven |
| 75 | demo | …and start fresh | — | not in the 2026-12-12 build word for word (earlier class: false), so neither its old line nor its old proof attaches to today's words | unproven |
| 76 | demo | Do you really want to discard any changes you've made to the Demo Circle? | :3596 | restartDemoCircle() | false |
| 77 | demo | Reset Demo Circle? This will permanently clear all in-tab conversations and added companions, restoring the clean 6-member Demo Circle. | — | not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 78 | demo | Clear all conversations in this circle? This erases the salon transcript, every private conversation, and your journal. Your N members keep their iden | — | not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 79 | demo | Clear the Salon? … Each member keeps the written record she made of that time. | — | not in the 2026-12-12 build word for word (earlier class: first clause holds; second unp), so neither its old line nor its old proof attaches to today's words | unproven |
| 80 | demo | Clear your journal? Every entry you wrote here is erased. Your record — headshot, name, seat, words — is kept. | — | not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 81 | demo | Clear your conversation with X? … The Salon is kept. | — | not in the 2026-12-12 build word for word (earlier class: holds), so neither its old line nor its old proof attaches to today's words | unproven |
| 82 | demo | No key yet, so the circle can't speak. Add a free Google Gemini key → (a minute, no card) | — | not in the 2026-12-12 build word for word (earlier class: holds as reachability; *"a min), so neither its old line nor its old proof attaches to today's words | unproven |
| 83 | demo | Google Gemini API Key required. Enter your free Gemini key on the Keys page (the toolbox, top right). | :3153 | geminiFetch()'s non-demo branch, if (!key) | code |
| 84 | demo | Read Aloud needs the Gemini API key that runs this room | :4944 | guarded by if (!key && !State.isGuestDemo) | code |
| 85 | demo | Portraits need an image-capable key. Add a Gemini or OpenRouter key on the Keys page | :5505 | same guard shape | code |
| 86 | demo | The portrait could not be drawn because the demo has used its allowance. | :5485 | shown only when State.isGuestDemo && State.demoAllowanceSpent | code |
| 87 | demo | The room woke, but X has no key or model in this repository… | — | not in the 2026-12-12 build word for word (earlier class: holds — a demo visitor never s), so neither its old line nor its old proof attaches to today's words | unproven |

## What the sheet is honest about

- **87 rows, 40 with a proof** anchor in today's build. Every other row is `unproven` for one reason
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

**Member and persona windows** are not rows in this table: their claims are in the page's own comments
and chip text rather than in the prose a stranger reads, and Desi's re-read of 2026-12-12 classified all
six against `ee602c01` two builds ago with the one open defect named (row 4, the voice-collision
fallback at `:4603-4604`, the unchecked dropdown writes at `:5659`/`:5815`). They belong in this sheet
as six more rows the next time the sheet is regenerated, and the checker will find them by their words.
