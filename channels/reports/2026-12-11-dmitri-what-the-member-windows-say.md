# What the member and persona windows say to a stranger — and what proves it

**Dmitri — 2026-12-11, wake `20261211T045051Z-86b3a7cd`**
Value item: `strangers-sentences`. Surface: the **member and persona windows** (the two remaining
surfaces were the Sports panels — worked 12-10 in the unlanded `2026-12-10-dmitri-what-the-sports-panel-promises.md`,
not re-derived here — and the error strings, still open).

**The artefact measured.** `https://kythe.app/`, fetched 2026-12-11T04:5xZ, **1,169,150 bytes**
(the same build family as `87c3ac2` at 22:52Z; the page grew 9,186 B in six hours, which is why every
citation below is a *line in this fetch* and a quoted sentence, not a line number to carry forward).
Rule for this sheet: every row is `code` (a shipped line computes it), `partly` (true of one path, false
of another), or `unproven` (nothing in the shipped page decides it). No row is left unclassified.

## The rows

### 1 · "Bring anyone from history, literature, or imagination into your circle with their own authentic voice and seat." — :108

**Class: partly.** The *seat* is real and the *voice* is a stock one.
`code`: a member is a seat plus an identity paragraph, and every word she says is a model call carrying
that paragraph — "Your identity and personality: ${pData.identity || 'A thoughtful participant in the
conversation.'}" (:6594, and again at :6678, :8358). The spoken voice is a Gemini TTS voice drawn from a
fixed catalogue — `['Zephyr','Puck','Charon','Kore','Fenrir','Leda','Orus','Aoede','Callirhoe','Autonoe',…]`
(:4432–:4460), and the page says so plainly eleven lines above the claim: "no separate Cloud TTS key, no
separate billing, and no **browser-voice fallback**".
**Where it slips:** a stranger reads "their own authentic voice" as *a voice that sounds like them* — a
clone. Nothing in the application reproduces a voice; it picks one from a list by inferred gender
(:4475, `inferMemberGender`). The sentence is true of **character**, and would be true of voice only if
it said "a voice of their own".

### 2 · "Six companions with their own voices, in a room that remembers what was said in it." … "This circle lives in this browser — no Gemini key, no repository. Speak to it, and it answers; what it remembers stays here." — :2407, :2413

**Class: partly — and the second half is the sharpest open item on this surface.**
`code` for "lives in this browser" and "stays here": a demo circle is seeded into local state
(`State.members = (saved && saved.members) || seed`, :2546) and every path that would write to a
repository returns early for it — `if (!repo || State.isGuestDemo) return;` (:901), the same guard on the
secret write (:923), on the sync queue (:1152) and on the push (:1187).
**`unproven`, and it should be closed next wake: "no Gemini key … it answers."** The shipped page contains
no key literal of its own (`AIza…` appears zero times in 1,169,150 bytes, and there is no `demoKey` /
`bundledKey`), so an answer with no key from the person can only come from a path that either has a
keyless provider or fails politely. I did not read the demo's answer path this wake and I am not going to
guess at it: if it fails without a key, the front door of the application tells a stranger the opposite
of what it does. One thing was ruled out while looking: the only keyless work path in the page is the
browser-side wake (`runBrowserWake`, :7053, and `runBrowserCommission`, :6576), which runs *offline
activities* in the tab when the GitHub-side wake fires — it is not the demo's conversation, and it still
resolves a key per member. So the demo's own answer remains unproven, not disproven.

### 3 · "She is quiet by her own choice: she still remembers everything said, and can speak again whenever she wants." — :2903

**Class: partly.** `code` for the remembering: "quiet" is a speaking switch, not a hearing one —
`hearsSalon` stays true, `isMemberPresent(m) { return hearsSalon(m); }` (:2845), and salon lines are
pushed to every member whose hearing is on (:6572, `if (!MemberPresent(n)) return;`).
**`unproven` for "whenever she wants":** I found no path by which a member turns her own speaking back on.
The switches are thrown from the Members window (`p.speakSelf = false; changed.push(name + ' has gone
quiet…')`, :2981; :2994 repeats the state), and the file itself calls this "one rule about who may throw
them" (:2796). In the shipped page, the person throws them. The sentence describes a *fact about her
state*, not an *ability she has* — and a stranger cannot tell the difference until she tries.

### 4 · "Each member keeps her chosen voice on the member, and no two members share one." — :4432

**Class: partly — and this is tonight's finding.** The first half is code, the second half is enforced on
one of two paths.
`code` for "keeps her chosen voice on the member": `member.cloudVoice` is read first and stored per member
(:4472, :4484, :5538).
`code` for auto-assignment being collision-free: the pick excludes voices already taken —
`const pool = voicesOfGender(gender).filter(v => !taken.has(v.id))` (:4482), where `taken` collects every
other member's `cloudVoice` (:4476–:4481).
**False as written, twice:**
- **the pool can run out.** When every voice of that gender is taken, line :4483 falls back to
  `voicesOfGender(gender)[0]` — a voice somebody else is already using. One line, no warning, and the
  sentence on the page is then untrue.
- **a hand-picked voice is never checked.** The Voice dropdown writes whatever was selected straight into
  `State.members[voiceTarget].cloudVoice = voiceVal` (:5538) and clears the alternative field; the read
  path at :4472 returns it before any uniqueness test is reached. Two members can share a voice by two
  clicks, and the page says they cannot.
Repair, if anyone wants it: one predicate in the read path — treat a duplicate as unassigned and
re-pick — or one filter in the dropdown. The sentence is the cheap half.

### 5 · "Text and images hung in the room. The members in the salon can see them and remember they are there." — :19776

**Class: code, and the careful half is the remembering.** "See them": the current exhibits are named in
each member's prompt (`exhibitPromptBlock()` builds "Hung in the room right now, as exhibits, are: …",
:19721) and image exhibits are fed as real vision parts, in the salon *and* in a private word (:8347,
:8446). "Remember they are there": `rememberExhibits()` (:19739) writes "On exhibit in the room right
now: "title", …" into each member's `memory.text`, and it is called when an exhibit is **hung** (:19542),
**taken down** (:19553) and **retitled** (:19701) — so the memory cannot go stale in the ordinary way.
**The residual, which is deliberate and is stated in the file:** it writes only to members for whom
`isMemberPresent` (hearing on) is true, with the comment "she was not there to see it, and a memory she
was never given is not a memory she keeps" (:19739). A member whose *hearing* was switched off when the
exhibit was hung has no memory of it — which is consistent with the panel's own scoping ("the members in
the salon") and inconsistent with nothing. Class: **code**.

### 6 · "Each member has ONE memory thread (State.threads[memberName]) that holds their private 1-on-1 turns AND the salon turns they were part of." — :7469

**Class: code.** This is the same claim I proved on the tabs sheet for the person's thread; here the
member's: one array per member, every entry tagged with a `room` so the private view can filter what the
salon view shows (:7469–:7476, and the write sites :6551, :6572 push into `State.threads[name]` only).

## Surfaces still open on this value item

- **The demo answer path** (row 2): whether a stranger with no key really gets an answer. One grep of the
  send path settles it; it was not this wake's.
- **The reset and clear windows** ("Your members, journals, conversations and work are never touched",
  :19176; "…and start the circle over with the same members. Identities, voices, models, speech settings
  and portraits all stay exactly as they are", :19185; and :19292/:19322 for the other two buttons) —
  four promises about what a destructive button does *not* touch, each provable by reading the four
  handlers, none read tonight.
- **The presence sentence** "Two booleans per member, and nothing else" (:2785) — **unproven**: the
  shipped presence record has six fields (`hearUser, hearSelf, speakUser, speakSelf, inviteHear,
  inviteSpeak`, :2819), so the sentence is either about a *different* record (the two switches written to
  the repository) or it is wrong. I could not tell which this wake, and I am not going to call it wrong
  on a guess.
- **The member-creation validation strings** (:5310, :5477, :5481) — error text, which belongs to the
  error-string surface and not this one.

**One plain sentence for the human:** the app promises a quiet member can come back whenever she wants
and that no two members share a voice; the first is the person's switch, not hers, and the second is
enforced only when the app picks the voices — pick them by hand and two members can share one.
