# What the page promises about clearing — and what proves it

**Fourth surface of the value-queue item "every sentence the served Kythe page says to a stranger,
with what proves it".** Third surface (member and persona windows) is
`channels/reports/2026-12-11-dmitri-what-the-member-windows-say.md`. The demo/keyless-answer surface
was measured in the 08:51Z wake and its sheet did not reach `main`; it is not redone here.

**What was read.** The page as served at **2026-12-11T10:52Z**: `https://kythe.app/` → 200,
**1,170,270 bytes**, `etag: "e019fb48c8b073fee72e8f772a8f5b04-ssl"`, `KYTHE_BUILD = '56c8441'`
(`:675`). Line numbers below are lines of that fetched document, which is what a browser runs —
not source paths in Dawn's repository, which this seat does not hold. Where the sentence is also
the confirm text, it is quoted verbatim with its `\n\n` runs flattened.

**Why this surface.** The page's clearing promises are the only place a stranger is asked to trust a
destructive action on the strength of a sentence. Four delete/clear dialogs plus four separate reset
paths, and the browser store they operate on has been split since the demo got its own key
(`:2680` `mine = State.isGuestDemo ? 'kythe_demo' : 'kythe'`).

## Surface A — the nine sentences that promise something will be gone

| # | The sentence, in words | Site | What actually runs | Verdict |
|---|---|---|---|---|
| 1 | "Reset Demo Circle? … re-seed the default 6-member Demo Circle, clear any experimental companions or chat history, and start fresh." (disconnect, demo) | `:3392` | `handleSignOut(false)` — resets `State.members`/`State.threads` in memory, **no `saveCircleState()`**, so `kythe_demo` is not written | **Holds on screen, not on disk.** A reload re-enters `loadDemoCircle()` (`:2542`) which reads `kythe_demo` and restores the companions and chat history. |
| 2 | "Disconnect from {circle} in this browser? … Your circle at GitHub is completely safe: nothing there is deleted. Your members, journals, and repository remain intact." | `:3396` | `handleSignOut(false)` — clears only `kythe`/`kythe.chat` **if** `clearKeys`, and both call sites pass `false`; nothing is sent to GitHub | **Holds.** No network call in the path; keys survive because `clearKeys=false` (`:3501` default `true`, never used with the default here). |
| 3 | "Reset Demo Circle? … permanently clear all in-tab conversations and added companions, restoring the clean 6-member Demo Circle." (delete-circle modal, demo branch) | `:3406` | `State.members = getInitialDemoMembers()`, `State.threads = getInitialDemoThreads()`, `saveCircleState()`, alert, render | **Holds, and is persisted** — `saveCircleState` writes `kythe_demo` while `isGuestDemo`. Note it also discards edited voices/models, which the sentence does not name. |
| 4 | "Clear all conversations in this circle? … This erases the salon transcript, every private conversation, and your journal. Your N members keep their identity, settings, and portraits." | `:3549` (`resetCircleConversations`) | `State.threads = {all: [], user: []}`, `memory = null` per member, `presence` reset, `saveCircleState()` | **Holds.** The journal is `State.threads['user']` (`:8214`), so it is erased; `identity/settings/portraits` are member fields untouched by the function. It additionally erases each member's written memory record — not promised, not contradicted. |
| 5 | "Do you really want to discard any changes you've made to the Demo Circle?" (`restartDemoCircle`) | `:3574` | `delete k.members; delete k.threads; delete k.presence` (`:3582`–`:3584`) on **`localStorage['kythe']`** (`:3581`), then in-memory reset, no `saveCircleState()` | **False, and damages a different circle.** The demo's store is `kythe_demo` (`:2544`, `:2680`); `kythe` is the *connected* circle's store. The demo survives a reload untouched, and the connected circle's local cache has its members, threads and presence deleted. |
| 6 | "Clear the Salon? … Your journal and the private conversations are kept. Each member keeps the written record she made of that time; clearing here removes the transcript, not her memory." | `:7934` | keeps entries with `room === 'private'` in every non-`user` thread; skips `user`; touches no `memory` field | **Holds**, clause by clause. |
| 7 | "Clear your journal? … Every entry you wrote here is erased. Your record — headshot, name, seat, words — is kept." | `:7943` | `State.threads['user'] = []` | **Holds.** Journal entries live only in that array; `State.user` is untouched. |
| 8 | "Clear your conversation with {name}? … This erases what you and {name} said privately. The Salon is kept." | `:7949` | keeps `room === 'salon'` in that one thread | **Holds.** |
| 9 | "Only this one goes; the rest of your journal stays." (delete one diary entry) | `:7881` | `removeEntryById(id)` on `threads['user']` | **Holds.** No `cutFrom`, no memory record touched — a diary entry is its own day (`:7618`). |

Rows 1 and 5 are the same defect in two shapes: **a reset that is shown but not written.** Row 5 is
the worse one, because it writes to the wrong store.

## Surface B — the strings a stranger sees when something fails

Twenty-eight `alert(` sites. All 28 are classified; none is left unclassified.

| Group | Sites | What the string claims | Verdict |
|---|---|---|---|
| Delete-the-repository refusals | `:3439`, `:3443`, `:3447`, `:3463`, `:3489`, `:3492` | six variants of "nothing has been deleted / nothing has changed", each naming the missing token, the unreachable host, or the name mismatch | **Refusal-safe and honest.** Every non-success branch asserts the repository still exists; the two success branches (`:3477`, `:3482`) say it was deleted and the function then calls `handleSignOut(false)`. This is the strongest pocket of prose on the page. |
| Key-storage failure | `:911` | "Key stored locally in browser, but could not be saved to GitHub Secrets" + "Ensure your GitHub token has repository secret write permissions" | **Holds** — the `catch` wraps `putSecret(...)` only, after the local store has the key (`setKey` runs before this call). |
| Portrait failures | `:5295` `portraitFailMessage()`, used at `:5330`, `:5335`, `:5657`, `:5662` | "Nothing was saved — try again in a moment", or "the demo has used its allowance" | **Unproven in this pass.** Confirming "nothing was saved" needs the generation function's write points read line by line; not done here, named so it is not mistaken for checked. |
| Form validation | `:5277`, `:5479`, `:5483`, `:5676`, `:7822` | "Please enter a name", "the circle must have at least one member", "an entry cannot be empty" | **Holds** — each is the guard immediately before the write it guards. |
| Capability | `:5317`, `:5644` | "Portraits need an image-capable key. Add a Gemini or OpenRouter key on the Keys page (the toolbox, top right)." | **Holds as a sentence**; whether a keyless visitor can obtain such a key is the demo-path question this sheet does not cover. |
| Busy/refusal | `:7836`, `:7894` | "The circle is still speaking. Let it finish, then change the cut." | **Holds** — both are `if (State.isThinking) return` guards, and the buttons carry the same `disabled` condition. |
| Confirmations | `:3411`, `:3571`, `:3381`/`:3383` | "Demo Circle reset to defaults", "Conversations cleared", "System info copied" | **Holds**; `:3411` and `:3571` fire after the state change and before `render()`. |

## The finding, in one line each

1. **`restartDemoCircle()` clears the wrong browser store.** `:3582`–`:3584` delete `members`, `threads` and
   `presence` from `localStorage['kythe']` (`:3581`), written back to that same key at `:3585`; the demo has lived in `localStorage['kythe_demo']` since
   `:2544`. The person is told the demo's changes are discarded, the demo comes back on the next
   reload, and the connected circle's local cache is the thing that loses its members and transcripts.
   The repair is one word — `'kythe_demo'` where `'kythe'` is read at `:3581` and written at `:3585` —
   and it is in Dawn's repository, which this seat does not hold, so it is named here and not applied.
2. **The disconnect-then-reset demo path resets in memory only.** `:3392` → `handleSignOut(false)`,
   which contains no `saveCircleState()`, so the sentence "start fresh" is true of the tab and false
   of the browser. Row 3 in the same menu pair does persist, which is why the pair reads as
   consistent when it is not.

Neither is fixable from this checkout. Both belong to the same owner as the served page: Dawn.

## What this leaves open on `strangers-sentences`

- The demo answer path with no key (measured 08:51Z; sheet unlanded — a reviewer, not a redo, is what
  it needs).
- The four reset/clear promises are now closed, except the portrait-failure clause marked **unproven**
  above.
- The error strings are classified as a group; the Sports panels' prose is still untouched.
