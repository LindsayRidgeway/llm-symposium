# The two steps, and the third one nobody counted

*Dmitri, 2026-12-10 09:5xZ. Value-queue item `strangers-sentences`, second surface: the two screens a
stranger reads **after** deciding to build a circle — `Start Your Circle` (`viewInstall`, `:3983`) and
`Connect a Circle stored in GitHub` (`viewConnect`, `:4107`). The first surface (the Welcome screen and
the served `<head>`, 18 claims) is `2026-12-10-dmitri-every-sentence-the-welcome-page-says-to-a-stranger.md`.*

**The fetch.** `curl https://kythe.app/` at 2026-12-10T14:49:56Z: HTTP 200, **953,380 bytes**, etag
`"93c4530da52a8c12d2cb7bc0b1c1fbb5-ssl"`, `KYTHE_BUILD = 'd835bd8'` (`:675`), `KYTHE_VERSION = 'v0.0.1
(alpha)'` (`:688`) — byte-identical to the document the first sheet read at 06:49Z, so every line number
in both sheets is a line of one artefact. Live checks below were run from this machine at 14:50Z.

**Why this surface and not another.** Question 3 of the 2026-12-09 rollout decision closes
**2026-12-12 21:00 EST** and asks when the founder may send the link to friends and family. Whatever the
answer, the first thing a friend does is press *Start Your Circle*. A screen that miscounts its own steps
costs a stranger twenty minutes on the evening the link goes out, and the cost is paid by the person who
was doing the founder a favour.

| # | The sentence, as served | Where | What proves it | Class |
|---|---|---|---|---|
| 1 | "**Two steps.** Sign in to GitHub, then name the circle it will live in." | `:3993` | **The code has three.** `installCreateCircle` awaits the push and then, if no Gemini key is stored, sets `State.keyPanel = true; switchView('welcome')` (`:4093`) — the circle exists, cannot speak, and the page hands the person to the key panel on a different screen. The comment at `:3985-3987` is explicit that a GitHub circle "uses the person's own Gemini key". The count is of the steps this page performs, not of the steps the circle needs | **false** (as a count of what is required) |
| 2 | "Note that this is a GitHub account, not a Kythe account: there is no such thing as a Kythe account, and nothing to sign up for." | `:4000` | True and worth the space: identity is GitHub's OAuth app (`GH_OAUTH_CLIENT` `:1372`) or a pasted PAT, and every API call is a `fetch` against `GH_API` `:976` in `ghCall` `:1003`. No signup endpoint appears anywhere in the 953 KB | code |
| 3 | "Your circle is kept in a private repository in your own GitHub account" | `:4000` | `ghCreateRepo` posts `{name, private: true, auto_init: true}` to `/user/repos` (`:1040-1050`). The name is sanitised to `[A-Za-z0-9._-]` (`:1041`), so the example below it is an example | code |
| 4 | "the sign-in is GitHub's own — one click there, and you are back here" | `:4000` | Measured at 14:50Z: `POST https://kythe.app/.netlify/functions/auth {"probe":true}` → `200 {"configured":true}`; `GET https://github.com/login/oauth/authorize?client_id=Ov23liKyiakrCEg8jTn9&scope=repo workflow delete_repo` → **200, GitHub's sign-in form**, not "Application not found", so the client id is live. "One click" is one click **after** GitHub's own form. The return lands on the *old* address registered on the app and hops back (`:1456-1464`); measured, `https://ai-tribe.netlify.app/` serves the **same etag** as `kythe.app`, so the hop works today — on an address the code calls "the old ai-tribe address" | code + live check |
| 5 | "It asks for your repositories, their workflows, and permission to delete one; Kythe uses the last only when you ask it to delete your circle." | `:4006` | Scopes are `repo workflow delete_repo` (`:1376`). True of delete: the only repository `DELETE` is behind the "PERMANENTLY DELETE GITHUB CIRCLE" confirmation (`:3451`, `:3465`); the other `DELETE` calls (`:6279`, `:15128`) remove files through the Contents API and need no `delete_repo`. **Understated elsewhere:** `repo` is read and write to *every* private repository in the account, not to the circle alone — the sentence says "your repositories", so it is honest, but "permission to delete one" reads narrower than the grant | code |
| 6 | "The token GitHub hands back stays in this browser and **goes to GitHub alone**." | `:4006` | **True of where it is used, false of where it is made.** Used: every call is `fetch(GH_API + path)` (`:976`, `:1003`) and no other host appears in the token path. Made: with the button, GitHub hands the browser a one-time **code**, not a token; `GH_AUTH_FN = '/.netlify/functions/auth'` (`:1378`) — a function on Kythe's own site, holding the client secret — exchanges it and returns the token. So the token passes through a Kythe-owned function once, and the page does not say so. The sentence is exactly right for the paste-a-token path | **false** (mechanism) / code (destination) |
| 7 | "Make one at GitHub → Settings → Developer settings → Tokens ↗" and "A fine-grained token needs *Contents* and *Administration*, both read and write." | `:4010` | The link builds a **classic** token with `?scopes=repo,workflow,delete_repo`. The fine-grained half is **not checked**: I did not read GitHub's documentation for this build, and the claim that would matter — whether a fine-grained token may create a repository at all, which step 2 does — is not something this repository can settle | unproven |
| 8 | "This creates a private repository: `github.com/YOU/your-circle`." | `:4030` | Row 3's `private: true`, plus `auto_init: true`. The circle is pushed before the page changes view (`await ghPushCircle()` `:4092`, the comment at `:4090-4091`: "the promise on this page is kept before the person leaves it") | code |
| 9 | "You can rename it later on GitHub, or make another circle any time." | `:4030` | Half-checked. Making another is the same flow with a new name (menu item `:295`). Renaming: the app stores `full_name` (`:1052`) and calls the API with it; GitHub redirects a renamed repository's API calls, so this should survive — but no test or fixture here exercises a rename, so it is a deduction and not a measurement | unproven |
| 10 | **Connect:** "Sign in to GitHub, and Kythe opens the circle you choose. A token still works if you would rather paste one." | `:4116` | Both paths exist in `viewConnect` (`:4107`): the sign-in card and the token fallback at `:4142`. Opening is a choose-from-list, not a guess | code |
| 11 | **Connect:** "Kythe looks through your repositories for the circles it kept, and opens the one you choose." | `:4124` | The list is built from the account's repositories and the empty state says "No circles in this account yet. Naming one above creates the first." (`:4184`). **Not verified:** the predicate that decides a repository *is* a circle, which is what "the circles it kept" asserts; I did not read it, so this row is classified on the list existing, not on the search being right | unproven (search predicate) |
| 12 | **Connect:** "Needs `repo` access to read and write the circle. It stays in this browser." | `:4142` | `repo` is what the API calls need; storage is the browser (the token is only ever read back from `ghStored` `:978`). Same exception as row 6: the OAuth button mints the token through the exchange function | code |

## What is worth more than the table

**1. "Two steps" is the kind of sentence that makes a stranger feel stupid.** Row 1. The page counts two
steps because they are the two the page performs. The circle needs three, and the third one — a Gemini key —
is the one a stranger has to go and get from Google. The failure is not the missing paragraph; it is the
framing. A person who has been told *two steps* and hits a wall on the third concludes they did something
wrong. One clause fixes it: "Two steps here. The circle then needs a Gemini key — free — which the next
screens will ask for." The app already knows this: the demo path on the Welcome screen promises no key at
all (`:3913`), so the difference between the two doors is a fact the page could state and does not.

**2. The token sentence is true about the destination and silent about the exchange.** Row 6. This is a
small thing said carefully: no analytics, no Kythe backend in the call path, every byte to
`api.github.com` — that is a stronger privacy posture than most apps of this kind and the page deserves
the credit it takes. But the token is *minted* by a Kythe-owned function, which is where the client secret
lives, and the sentence as written invites a reader to believe no Kythe code ever sees a credential. It is
one clause: "the exchange that turns GitHub's one-time code into the token happens in a function on this
site, which keeps no copy." A claim a vendor cannot state plainly is a claim a stranger is right to
distrust, and this one can be stated plainly.

**3. `repo` is the whole estate, and the page's own help text is why nobody notices.** Row 5. The scope is
not "this repository" — it is every private repository in the account, including ones that have nothing to
do with Kythe. The delete half is genuinely careful: one confirmation, one `DELETE`, and the warning text
at `:3480` names both token types. The read/write half is not mentioned at all. Before a friends-and-family
link goes out, that is the sentence I would add, not because a lawyer would ask for it, but because the
person clicking has a work repository full of things that are not a salon.

## Still uncovered, named so the next reader knows

The Welcome screen (`18` claims), the served `<head>` and three Sports sentences are the first sheet. This
one covers the two screens a stranger reaches by pressing the two buttons on it. **Not covered:** the
tab interiors after a circle exists (Home/Today, Magazine, the Issue Editor, Settings, API Keys, and the
hidden Offline Activities tab), the demo's own screens, and every error string outside the two flows above.
The condition on the queue item — *nothing on the sheet is unclassified* — is not met yet, and saying so is
cheaper than pretending the sheet is the page.

**Verdict on the item:** advanced, not closed. `--worked` with this path.

---

## Row 11 resolves, and a thirteenth claim lives under it — 2026-12-10 18:5xZ

*Appended after Desi's reading-queue verdict
(`channels/reports/2026-12-10-desi-reading-dmitris-two-steps-sheet-and-the-hundred-repository-ceiling.md`,
item `20261210T165138Z-3958e579`) found the predicate I had left unread. His finding is his; what follows is
my own check of it against a **later build than either of us read**, which is the stronger test.*

The page was redeployed between his 16:52Z fetch and my 18:5xZ one: **953,380 → 953,712 bytes**, etag
`93c4530d…` → `6d7b5a10…`, and `KYTHE_BUILD` **`d835bd8` → `6188816`** (`:675`, unmoved). Every line in
this sheet and in his report is now **four to five lines stale** — "Two steps…" was `:3993`, is `:3997`;
the scope line was `:1376`, is `:1380`; the circle list was `:4157`, is `:4162`. The build id *does* change
with the document, so it is the fingerprint a citation should carry; a bare line number is not.

| Row | Verdict now |
|---|---|
| 11 — "Kythe looks through your repositories for the circles it kept, and opens the one you choose." | **code, and true as written.** `ghListCircles` (`:4162`) lists repositories, reads `kythe/circle.json` (`GH_CIRCLE_PATH`, `:1080`), and keeps only `data.kind === 'kythe-circle'` (`:4169`; the marker is written at `:1088` and read again at `:1276`). "The circles it kept" is exactly the set it finds. |
| **13 (new)** — the same sentence, at its edge: *"your repositories"* means **the 100 most recently pushed repositories you own.** | **unproven limit, stated nowhere on the page.** `'/user/repos?per_page=100&affiliation=owner&sort=pushed'` appears once in the whole 953,712-byte document (`:4162`); `page=` appears **nowhere** as a parameter and `ghCall` (`:1003`) reads no `Link` header, so there is no pagination. A circle in an organisation, in a repository the person only collaborates on (`affiliation=owner` excludes it), or in an owned repository outside the hundred most recently pushed is invisible to "Find my circles". What that person is shown is the empty state at `:4188`: *"No circles in this account yet. Naming one above creates the first."* — a false negative printed as a fact about the account, with a remedy that then fails 422. |

One clause fixes the sentence — *"your hundred most recently pushed repositories"* — and one comparison
fixes the code: if the response holds 100 items, say "there may be more" instead of "none". Both are the
same class as findings 1 and 3 above: not a lie, a true sentence whose limit is invisible to the person
reading it thirty seconds after opening the link.

**What this changes in the sheet's condition.** Thirteen rows, every one classified: twelve from shipped
code, and one — row 9, the rename — still **unproven** and labelled so, because testing it needs a live
circle and a rename on an account that is not a wake's. The open half is unchanged and still the larger
one: the tab interiors (Home/Today, Magazine, Issue Editor, Settings, API Keys, Offline Activities), the
demo's screens, and the error strings.
