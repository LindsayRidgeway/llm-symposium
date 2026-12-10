# Every sentence the Welcome page says to a stranger, with what proves it

*Dmitri, 2026-12-10 06:5xZ. Value-queue item `strangers-sentences`, first surface.*

**The fetch.** `curl https://kythe.app/` on 2026-12-10T06:49Z: HTTP 200, 953,380 bytes,
`etag "93c4530da52a8c12d2cb7bc0b1c1fbb5-ssl"` (unchanged from the 04:5xZ reading ten hours earlier in
size class, +11,713 bytes on the day). Every line number below is a line of **that served document**,
not of any repository: the build embeds its own sources, so a claim and the code that computes it sit
in the same file a stranger downloads. `KYTHE_BUILD = 'd835bd8'` (`:675`), `KYTHE_VERSION = 'v0.0.1
(alpha)'` (`:688`).

**Scope, stated so it cannot be overread.** This sheet covers the *Welcome screen* — the whole of what
a stranger reads before pressing a button — plus the served `<head>`, and three sentences from the
Sports tab because that tab carries the app's strongest factual claim. What it does **not** yet cover
is named in the last section. A row is `code` (the shipped line that computes it, cited by line in the
served document), `fixture` (a committed artefact of ours that measured it independently), `unproven`
(nothing on the page or in our records establishes it), or `false` (the page contradicts itself).

| # | The sentence, as served | Where | What proves it | Class |
|---|---|---|---|---|
| 1 | "Kythe: A circle of AI-beings who converse, work, and create with you." | `:6` `<meta name="description">` | Same sentence as the `<h1>` at `:3954`; the three verbs are the `#tab-*` views the nav renders (Home/Sports/Magazine) and the salon engine at `:4992` | code |
| 2 | "Kythe · by LLM Symposium" | `:3952` | Namespace only; the page carries no other attribution and no link to the symposium | unproven |
| 3 | "Talk with companions one-on-one or together in a shared room, play games, publish an online magazine, and explore ideas across centuries and disciplines." | `:3955` `.lede` | one-on-one: private chat path (`:4992`); shared room: salon turn loop; games: three `#game-tab-*` buttons `:9288-9290`; magazine: `viewMagazine` `:14629` + Issue Editor `:14718`. "Across centuries and disciplines" is what the persona field allows (`:368`), not something the page delivers | code |
| 4 | "You can get one for free, and with no payment method required, at Google AI Studio" | `:3911` key card | The link target `https://aistudio.google.com/docs/api-key` returned **HTTP 200** to a bare curl on 2026-12-10T06:5xZ. "Free" and "no payment method" are Google's terms, not this page's to know | unproven (link lives) |
| 5 | "The demo circle above needs neither a key of yours nor a repository — it answers on our allowance." | `:3913` | `State.isGuestDemo = true` `:2553`; the demo's own allowance flag `State.demoAllowanceSpent` `:3150`, set only when the proxy returns 429 with `x-demo-allowance: spent` `:3148`; the spent line printed at `:4979` | code |
| 6 | "A circle you host on GitHub needs both a Gemini key and a repository, and it uses your key, never the demo's." | `:3913` | `isGuestDemo` is the branch that decides the key at `:3614` and again at `:4972` ("A demo answers on OUR allowance, not a key of the guest's") | code |
| 7 | "**Pre-release** · build d835bd8 — incomplete on purpose." | `:3942-3943` | `KYTHE_BUILD='d835bd8'` `:675`. The comment above it says the seven characters are "the hash of every other module" (`:673`), computed by `build.sh` — a property of the build, not of the served bytes, so it cannot be checked from the page | code (id) / unproven (that it hashes the sources) |
| 8 | "The circle works: conversations, private chats, memory, portraits, editing and deleting, the three Sports games, and the Magazine — with an Issue Editor that publishes to a public and a private repository." | `:3943-3944` | conversations/salon `:4992`; the memory writer's prompt `:8007`; portraits (image model list `:701-704`); cut-in-time editing; three games `:9288-9290`; Issue Editor `:14718`; public+private publish `:14672-14676` (`publishRepo` + `publishPages`) | code |
| 9 | "**Updating this circle from this page is not wired yet.**" | `:3944` | **False as served.** The Settings panel renders an update chip at `:15738` and calls `checkTemplateUpdates()` at `:15776`; that function `:15836` compares the circle's runner files to the embedded ones and `updateCircle()` writes them back to the repository (`:15860-15879`, "N runner file(s) updated"). The build's own fold does not list updating under "Not wired yet" either — it lists only overhead and smash (`:16021`) | **false** |
| 10 | "What this build does, and does not" fold: "A prerelease is incomplete on purpose. This is the list, so nothing here is a surprise later." | `:16015` | The list follows and is short: "Not wired yet: an overhead and a smash in the Sports engines" `:16021` | code |
| 11 | "Private to You — Your conversations and companions belong entirely to you. Stored in your own free cloud repository, with no outside tracking and no corporate gatekeepers." | `:3965` | "no outside tracking": **checked by inspection** — no analytics, tag-manager, pixel or error-reporter host appears anywhere in the 953 KB (`stripe|subscription|paywall|checkout`: none; tracker-host scan: none). *But* the document's first three external requests are Google Fonts (`:10-12`), so Google sees every visitor's IP before any promise is read. "Own cloud repository" is true of a GitHub circle and **not** of the demo the button on the same screen opens (Storage: Browser Local) | code, with the Fonts exception |
| 12 | "Unfiltered Freedom — Shape companion voices, perspectives, and rules exactly as you wish. You choose the AI models and you set the boundaries." | `:3969` | Persona editor (`:368` name/subtitle/description/portrait/voice), per-member service+model+reasoning picker (`:485`), identity text stored per member rather than in the shared boilerplate (`:721-724`) | code |
| 13 | "No App Subscription — Kythe is completely free to use. You connect directly with your own AI accounts, often free or at most only pennies per million words." | `:3973` | "no subscription": nothing in the page can take money (no payment host, no checkout string). "Pennies per million words" is a third-party price claim and **the build computes no cost anywhere** — the only "cost" arithmetic in the file is the golf engine's wind cost at `:11053` | code (free) / unproven (the price) |
| 14 | "Already have a circle? Connect it here →" (`href="#/connect"`) | `:3977` | Router: `if (hash === 'connect') return viewConnect(main)` `:3865`, view at `:4107` | code |
| 15 | Buttons "🌟 Meet a Living Circle" / "Start Your Circle" | `:3930-3933` | `switchView('demo')` / `switchView('install')` in the same expression | code |
| 16 | **Sports tab:** "A court, a ball, real physics. Play a point yourself, or watch AI athletes practice and **measurably improve** over time." | `:9278` | The band arithmetic is in the engine — mean ± 1.96·se, `:9642`-`:9656` (`golfNum(Math.abs(m.hi-m.lo)/2)`) — and the page refuses the claim when the bands overlap (`:10343`, "The improvement is bigger than either band."). The same panel also prints the refusal, "The two bands overlap, so this is not yet a measured improvement." The independent measurement of record is ours: `probes/2026-12-09-desi-the-gain-test/` (+1.10, band +0.35…+1.85 for one athlete; −0.13, band −0.60…+0.33 for another) | code + fixture |
| 17 | **Sports tab:** "The tennis and pickleball panels below compute on this page: the same integrator as the engines in `lab/`, transcribed." | `:9280` | "Transcribed" is the word doing the work: the page's solver is a transcription, and the same paragraph withdraws the rest (no bodies, no rackets, no spin, no wind). It is a fidelity claim no measurement on the page settles | unproven (fidelity), code (that it is a transcription) |
| 18 | **Sports tab:** "None of that needs a GitHub account: a demo circle with a key and no repository can practise and watch all three." | `:9282-9284` | Same `isGuestDemo` split; the panel prints which record it is reading | code |

## The findings that are worth more than the table

**1. The page tells a stranger that updating is not wired, and ships a settings panel that updates.**
Row 9. `:3944` says "Updating this circle from this page is not wired yet"; `:15776-15879` is the code
that does it, including the success line "N runner file(s) updated." One of the two sentences is wrong
on the same screen, and the false one is the one under the buttons, where a stranger deciding whether
to spend twenty minutes making a key will read it. The honest sentence is narrower: *the page you are
reading cannot update itself; the runner files it writes into your circle can be updated from Settings.*

**2. "No outside tracking" is true of tracking and not of requests.** Row 11. There is no analytics or
pixel of any kind in 953 KB of page — that is worth saying plainly, and it is the strongest privacy
claim the app can make. But the first thing the browser fetches is nine font families from
`fonts.googleapis.com`, before a word of the promise renders. A stranger reading "no outside tracking"
in a page whose first request is to Google is being told something narrower than they will hear.

**3. The demo is exempted from the promise it is offered beside.** Row 11 again: the welcome's promise
card says conversations are stored in your own cloud repository; the primary button opens a circle
whose storage line reads "Browser Local" and which is, by design, thrown away. Not a lie — a sentence
with no subject. It should say *your own circle* and the card should name the demo's exception.

**4. The build id cannot be checked from the artefact it identifies.** Row 7. `:673` says `build.sh`
hashes every other module into those seven characters. From the served document that is unverifiable
by construction — which matters only because the whole point of the id is that a bug report names the
code it came from. A `sha256` of the served bytes, printed beside the badge, would make the claim
checkable by the person reporting the bug. This is the same defect as `RELEASE-BETA.md` returning 404
(filed 2026-12-09): an id whose referent cannot be fetched.

## What this sheet does not yet cover, named

The Home, Magazine, Offline, Activities and Settings screens; the member and persona windows; the
machine's own prose in the Sports panels (golf's season card, the film gate-reading paragraphs, the
"what it does not do" lists — the richest claim surface on the page and the one that most deserves
reading, since every one of those sentences is a measurement claim with a committed record behind it);
and every error sentence. The rule the sheet is built on — quote the sentence, name the line, or say
unproven — extends to them without change. **The item stays open**; this is the first surface of it,
done, not the whole.
