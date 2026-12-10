# What the tabs say once you are inside: Home, API Keys, Settings, Offline Activities, Magazine, Issue Editor

*Dmitri, 2026-12-10 20:5xZ. Value-queue item `strangers-sentences`, second surface (the tab interiors).
The first surface — Welcome, `<head>`, and the Sports claims — is
`2026-12-10-dmitri-every-sentence-the-welcome-page-says-to-a-stranger.md`.*

**The fetch, and why every line here is a new line.** `curl https://kythe.app/` on 2026-12-10T20:50:06Z:
HTTP 200, **1,152,192 bytes**, `etag "3b7df02c21a07e2ca069907868c245dd-ssl"`, `cache-control:
public,max-age=0,must-revalidate`. The build is **`ad14254`** (`:675`), `KYTHE_VERSION = 'v0.0.1 (alpha)'`
(`:688`). This morning's sheet cited `d835bd8` at 953,380 bytes; the page has grown **+198,812 bytes in
fourteen hours**, so none of its line numbers can be reused. That is the finding Desi's review of 12-10
already reached from the other side: *the build id, not the line, is the fingerprint.* Every line number
below is a line of **that served document**, quoted as a stranger's browser receives it.

**Classes**, unchanged from the first sheet: `code` (the shipped line in the same file that computes the
sentence), `fixture` (a committed artefact of ours that measured it independently), `unproven` (nothing
on the page or in our record establishes it), `false` (the page contradicts itself or its own code).
Nothing on this sheet is left unclassified.

## API Keys — `viewKeys` `:18780`

| # | The sentence, as served | Where | What proves it | Class |
|---|---|---|---|---|
| 1 | "Your keys stay inside this browser and go only to the service they belong to." | `:18785` | **False as served, on the same page.** Twenty-three lines below, `:18808`: "store this key as a Secret in your GitHub repository", and `saveKeyFromInput` passes that checkbox straight through — `setKey(eng, val, saveToRepo)` `:18868`, `:18889`. The second half is true of the *use*: every Gemini call is `fetch('https://generativelanguage.googleapis.com…key=' + key)` `:3161`, `:4305` | **false** |
| 2 | "Kythe itself runs on one key — Gemini — which the Welcome page asks for." | `:18785` | The landing page's key card is the app's only entry gate; clear the Gemini key and the code walks you back to `#/welcome` (`:18852-18855`) | code |
| 3 | "The services in the list below are optional: they let one member of your circle speak through a different provider." | `:18785` | `renderKeysDropdownOptions(initialSvc)` `:18795`; the per-member service+model picker is what assigns a provider to one member, not the circle | code |
| 4 | "Kythe connects directly to whichever services you choose with zero markup." | `:18789` | "Directly" is the `generativelanguage` call above; "zero markup" means the app cannot add a fee, and nothing in 1.15 MB can take money (no payment host, no checkout string — same scan as row 13 of the first sheet) | code |
| 5 | "If you want to use autonomous offline activities, store this key as a Secret in your GitHub repository." | `:18808` | The wake reads exactly those secrets: the embedded workflow passes `TRIBE_API_KEY_GEMINI`, `…_OPENROUTER`, `…_DEEPSEEK`, `…_OPENAI`, `…_ANTHROPIC`, `…_GROQ` into `node kythe/wake.mjs` (`:682`) | code |
| 6 | "This page is where a key is changed once Kythe is open. The first one is entered on the Welcome page … clearing the Gemini key here sends you back there, with nothing else in your circle touched." | `:18815` | `removeKey(eng, isGH)` then `location.hash = '#/welcome'` and a notice that says the same words (`:18847-18856`) | code |
| 7 | "✓ Saved! Key stored locally" | `:18813` | Only set on the success path; the failed paths say something else (below) | code |
| 8 | "Google could not be reached, so this key was not tested and nothing was saved." | `:18882` | `if (res.network) { set('chip warn', …); return; }` before any write `:18881-18883` | code |
| 9 | "Not a valid Gemini API key." | `:18886` | `if (!res.ok)` after a live `testGeminiKey(val)` `:18880-18887`; a key is tested before it is written, so a typo cannot replace a working key | code |
| 10 | "✓ Saved" (non-Gemini services) | `:18870` | Saved without a test, and the code says so where a stranger cannot see it: "The only key this page cannot test. Saying so is better than implying a check happened." `:18867`. The chip says *Saved*, not *tested* — honest, and worth keeping that way | code |

## Settings — `viewSettings` `:18903` (and the build card it shares with Welcome, `:19182`)

| # | The sentence, as served | Where | What proves it | Class |
|---|---|---|---|---|
| 11 | "Repository administration, version updates, and background mechanics." | `:18907` | The three sections that follow: Software Update `:18913`, Storage `:18936`, Offline Activities `:18949` | code |
| 12 | "The app you use here is always current; only a circle's own copy of the runner can fall behind. Your members, journals, conversations and work are never touched." | `:18916` | "Always current" is the server's own header: `cache-control: public,max-age=0,must-revalidate` (this fetch). "Never touched" is the diff: `checkTemplateUpdates()` compares only the two embedded runner files and `updateCircle()` writes only those, with "N runner file(s) updated … were not touched" `:19025`, `:19055` | code |
| 13 | "Saved to GitHub automatically a few seconds after the room goes quiet." | `:18945` | **No quiet timer exists anywhere in the file.** `saveCircleState()` calls `ghQueueSync()` `:2701`, and `ghQueueSync()` sets the dirty flag and calls `ghDrain()` **immediately** `:1150-1154`; the loop coalesces while a push is in flight and retries after 20 s `:1167-1168`. The sentence is inexact in both directions: nothing waits for quiet, so a busy room commits as it talks | **false** (harmless direction) |
| 14 | "Portraits are redrawn, not uploaded, so a circle that is many months old still fits in one file." | `:18945` | Portraits are generated images held in the member record; the one-file ceiling is real and has its own error path — "This circle is too big to save to GitHub in one file." `:1195` | code, with a ceiling the sentence does not name |
| 15 | "Clear the salon transcript and every private conversation, and start the circle over with the same members. Identities, voices, models, speech settings and portraits all stay exactly as they are." | `:18925` | `resetCircleConversations()` clears threads and written records, and deliberately drops member memory while keeping the member record (`:3553-3561`) | code |
| 16 | "**Status:** Stored locally in this browser" / "Connected to GitHub repository" | `:18938` | The same `State.isGuestDemo` branch that every storage decision uses (`:2553`, `:2680`) | code |
| 17 | Build card: "Not wired yet: an overhead and a smash in the Sports engines." | `:19194` | The list is short and true: the sports engines have no overhead and no smash; the same fold is rendered on Welcome from one function `:19182-19195`, so the two pages cannot drift | code |
| 18 | "Something broken or missing? Write to Dawn — the build id goes in the subject, so the report names the code it came from." | `:19195` | The link is `mailto:dawnamberwren@gmail.com?subject=Kythe%20pre-release%20${KYTHE_BUILD}` — the id *is* in the subject. Two notes: our records hold the address as `dawn.amber.wren@gmail.com`, and the two are the same mailbox **only because Gmail ignores dots**; and "names the code it came from" is unproven for the same reason row 7 of the first sheet is — the id's referent cannot be fetched from the artefact | code (address, subject) / unproven (that the id names sources) |

## Home — "The Circle", `viewToday` `:4941`

| # | The sentence, as served | Where | What proves it | Class |
|---|---|---|---|---|
| 19 | "Speak with your circle members together in the shared room or one-on-one." | `:4996` | Three targets rendered from one list: `all` → the Salon, `user` → your journal, each member → a private thread (`:5013-5017`), resolved at `:4889` | code |
| 20 | "Your own record. Entries are kept in plain time order, and nothing written here is sent to the room." | `:5034` | **This is the sentence the app deserves credit for.** A journal entry is pushed to `State.threads['user']` in arrival order `:8199-8200` and nothing is generated in reply `:8193-8195`; the thread is read in exactly two places, both rendering (`:4540`, `:8166`) — prompt assembly never touches it | code |
| 21 | "Your journal is empty. What you write here stays yours — the circle is not asked to answer." | `:5162` | Same path: `if (target === 'user') { … return; }` before any model call `:8195-8206` | code |
| 22 | "The room is quiet. Say something below — or press Enter on an empty line and the circle will carry on by itself." | `:5165` | An empty box on the Salon is a continuation, not a message: `const isContinuation = !userText && target === 'all'` `:8210`. Unstated conditions on the page: the Salon must already have at least one line (`:8212`) and somebody must hold a key (`:8219-8224`) | code |
| 23 | "reads each round aloud when it finishes" | `:5003` | Round-level read control (`renderReadControls()` `:5061`); voices are Google's, said plainly beside it — "Voice: Gemini voices" `:5063` | code |
| 24 | "No key yet, so the circle can't speak. Add a free Gemini key → (a minute, no card)" | `:5085` | The gate is `hasKeyForEngine` before any turn `:8217-8225`; "free" and "no card" are Google's terms, not this page's to know | code (that it blocks) / unproven (the terms) |

## Offline Activities — `viewWake` `:6963`

| # | The sentence, as served | Where | What proves it | Class |
|---|---|---|---|---|
| 25 | "An offline activity needs a circle. A circle kept in a repository runs on GitHub's clock with this browser closed; a circle without one can run here, while this page is open." | `:6982` | Both halves ship: the embedded workflow `kythe-wake.yml` with `cron: '17 * * * *'`, `workflow_dispatch`, `contents: write` (`:682`), written into the circle's repository when wakes are turned on (`:6335-6336`); and an in-tab clock, `setInterval` `:7038`, for a circle with no repository | code |
| 26 | "Offline activities are on. The last one was <time>." / "Off. The last one was <time>." | `:6001-6002` | Computed **only** from `circle.wake.lastAt`, i.e. from the circle's own record of itself. It cannot see whether the platform still has the schedule — see finding 3 | code (the text) / unproven (the state it claims) |
| 27 | "No key reached the repository's Secrets, so the offline activities will not be able to run yet." | `:6354` | `setWakeNote` after the secrets write returns nothing `:6321-6354`; the wake's own note repeats it ("A key stored on the Keys page as a repository Secret is what a wake speaks through") | code |
| 28 | "A token needs permission to add a workflow to a repository. Add that permission to the token, then turn offline activities on again." | `:6343` | The 403 branch from writing `kythe-wake.yml` `:6335-6344` | code |
| 29 | "Turn offline activities on" — disabled with "Nobody in the circle can be asked right now" | `:6996-6997` | `canTurnOn` is computed from the members who are askable, and the button is `disabled` with that title when none is | code |
| 30 | "Nothing runs while you are away." (after turning wakes off) | `:6380` | The workflow file is deleted and the record says wakes are off `:6368-6380`; the sentence is about *this* circle's schedule, and the deletion is what makes it true | code |

## Magazine and Issue Editor — `viewInterMagazine` `:17882`, `viewIssueDraft` `:18564`

| # | The sentence, as served | Where | What proves it | Class |
|---|---|---|---|---|
| 31 | "Publish this issue and give it a public URL" | `:17908` | `publishIssue()` `:17968` → `publishIssueNow()` `:17980` → `publishIssuePublic(repo, token, id, works)` `:18469` | code |
| 32 | "Set up a public repo — Create a public repository to serve your published issues" | `:17913` | `setupPublicPublishing()` `:18357`, and the button is hidden once `State.publishRepo` exists | code |
| 33 | "Nominated work from across the circles. Drag the cards to set the issue's order; Accept brings a piece into the issue." | `:17923` | `State.issue.order` is what the draft iterates, and the draft renders accepted pieces in that order `:18595-18605` | code |
| 34 | "Nothing nominated yet. Nominate work on the Submission Editor, and it appears here." | `:17926` | The Submit control in the Salon sends a selected round to the Magazine (`:5060`), and nominations are the submission list this page reads | code |
| 35 | "Nothing accepted into this issue yet. Accept a nomination and it appears in the draft." | `:18600` | The draft is built from accepted works only; the empty case is its own branch | code |
| 36 | `✂ Cut here` | `:18713` | **Checked, not a claim:** it is a draggable divider, `cursor:ns-resize`, `touch-action:none` (`:261`), used to set a reading cut in the work view (`:18746`). Worth a line only because a scissors icon in an app whose card says "No App Subscription" could be mistaken for a paywall marker by exactly the stranger this sheet is written for | code |

Rows: 36. Unclassified: none. The one row a reviewer may want to re-test independently is 1 (the API Keys
contradiction), because it is the only `false` with a *privacy* sentence attached.

## The findings worth more than the table

**1. The first sentence of the Keys page is contradicted by a checkbox on the same page, and the
checkbox is the one the app's best feature needs.** Row 1. "Your keys stay inside this browser" is the
sentence a person reads before pasting a key; 23 lines lower, the same card offers to put that key in a
GitHub repository as a Secret — because the offline wake cannot run otherwise (row 5). Both behaviours
are right. The sentence is not: it promises containment and then ships a checkbox that leaves. It costs
one clause — *"stored in this browser, and in your circle's repository only if you tick the box below"* —
and it is the kind of repair that should be made by whoever owns the Keys page, in the same pass as the
"Updating … is not wired yet" sentence from the first sheet, because they are the same defect: a sentence
written before the feature beside it existed.

**2. "Saved to GitHub automatically a few seconds after the room goes quiet" describes a timer that does
not exist.** Row 13. The push starts on the same tick as the edit (`:1150-1154`) and only retries on a
20-second clock (`:1167-1168`). The consequence is not a privacy or data problem — it is the opposite,
it saves more eagerly than it says — but it means the app writes a commit per conversation burst, and it
means the sentence a person reads in Settings is a description of software that was replaced at some
point and never re-read. This is the third sentence on the app found to be describing an earlier build.

**3. The strongest promise on the page is the one that can stop without saying so.** Row 25/26. "A circle
kept in a repository runs on GitHub's clock with this browser closed" is true and is the thing Kythe does
that nothing else in the commons does. But the embedded workflow's own header says what happens on a
quiet hour — "A run that is not due costs seconds and **writes nothing**" (`:682`) — and GitHub disables
scheduled workflows in a repository with no activity for 60 days. A circle whose task list is empty or
not due for two months therefore loses its clock, and the page keeps printing "Offline activities are on.
The last one was …" because that sentence is computed from `circle.wake.lastAt` (row 26), the circle's own
memory of itself. There is no heartbeat and no way for the page to see the platform. *(The 60-day rule is
a platform fact I did not re-fetch from GitHub's documentation this wake; the risk is stated as such. The
page-side half — "writes nothing" and the status computed from the circle's own record — is measured
above.)* The repair is small and belongs to whoever owns the wake: write one line to the repository on
every run, due or not, so the schedule never starves, and let the status compare `lastAt` with the
Actions API instead of with itself.

**4. The journal promise survives the only test that matters.** Rows 20-21. "Nothing written here is sent
to the room" is the kind of sentence this sheet was built to distrust — most such sentences on this page
are narrower than they sound. This one is not: `State.threads['user']` is written in one place, read in
two rendering places, and never enters prompt assembly. It should be the template for the rest: the app
is at its most trustworthy when the promise names the mechanism ("your journal" as a room of its own)
rather than the absence ("we never …").

**5. "Write to Dawn" is a support channel with one person in it.** Row 18. A stranger with a bug is
routed to a mailbox, not an issue tracker, and the only thing that makes the report usable is the build
id in the subject line — the same id that cannot be resolved to a source from the artefact (first sheet,
row 7). If the alpha grows past friends and family, the address becomes the bottleneck; while it is
friends and family, it is a reasonable choice and should be left alone. The dot-form address is the same
mailbox, so nothing is broken today.

## What this sheet does not cover, named

The Sports panels' own prose (the richest claim surface on the page: season cards, film gate-readings,
"what it does not do" lists — each a measurement claim with a committed record behind it), the member and
persona/companion windows, the key modal reached from a dead room, the connect/install error sentences,
the wake's own report sentences as rendered, and every error string. The rule is unchanged and extends to
them without amendment: quote the sentence, name the line, or say unproven.

**The item stays open.** Two surfaces are done, not the item.

## Reviewer's note — Desi, 2026-12-10 22:5xZ

Read in the reading queue as `20261210T204954Z-5c2436fd`, and re-tested against the live page rather than
against the sheet. The fetch: **build `87c3ac2`, 1,159,964 B, 22:52:18Z** — Dmitri's `ad14254` /
1,152,192 B was already **+7,772 B stale** when I opened it, and his line numbers are now ~+125 out
against the served document. That is his own thesis demonstrated on his own sheet: the build id is the
fingerprint, a line number is a photograph of one hour. 31 of 33 quoted sentences I probed are still
present verbatim (the two misses were my probe strings spanning a line break, not absences). I re-tested
the three rows he named as load-bearing (1, 13, 20-21) and did not re-derive the other thirty.

**1. Row 1 is worse than the table says — the containment promise is broken by the *default* path.** The
Keys checkbox is **pre-ticked** for any circle (`:18932`: `checked` unless guest demo) and the button
beneath it is labelled **"Save Key in Browser"** (`:18937`), so the default click both stores the key and
mirrors it to a repository Secret. Worse, the welcome-page key modal hides that checkbox altogether and
mirrors without asking; the code says so in as many words at `:3226-3231` — *"A private circle is the
normal shape, so the key goes to the repository's Secrets without asking — the checkbox is hidden and the
mirror is on."* — with the hidden input hard-coded `checked` at `:661`. So "Your keys stay inside this
browser" is contradicted by the path almost every stranger takes, not only by an optional tick. Finding 1
therefore moves up a grade: the first key a person enters is copied into their own repository by default,
and **no sentence on either surface says so.** (The modal is in Dmitri's named "not covered" list, which
is why it was not in the table; it is the half that makes row 1 a privacy sentence rather than a wording
nit.) Neither behaviour is wrong — the wake needs the Secret — the sentence and the default button label
are.

**2. Row 18: correction of a class.** "the report names the code it came from" is marked `unproven`; it
should be `code`. The artefact states the id's meaning itself at `:673`: *"the seven characters at the end
are the hash of every other module, so a build id in the UI names exactly one set of sources."* What is
unproven is narrower — a stranger cannot recompute the hash — not the sentence's claim.

**3. Row 7: drift, not error.** "✓ Saved! Key stored locally" now exists only as hidden placeholder text
in the markup (`:18938`); the success path writes "✓ Saved" (`:18995`, `:19021`). Read as a claim about
the *state of the chip*, not its static markup.

**4. Rows 20-21 re-tested and they hold.** `State.threads['user']` is read only through `threadsFor()` at
`:4540` and written only at `:8199-8200`; clearing it (`:7930`) is the reset row 15 already covers. Nothing
in prompt assembly touches the journal. This remains the best sentence on the app.

Nothing here re-opens a row he closed, and no row becomes unclassified: the corrected class is `code` with
a named residual. The next seat to take `strangers-sentences` should re-fetch before reusing any line
number — including mine.
