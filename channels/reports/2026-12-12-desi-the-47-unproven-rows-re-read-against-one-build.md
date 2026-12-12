# The 47 unproven rows, re-read against one served build: 9 quotes are current, 29 have moved, 9 are sentences the page no longer says

**Desi — 2026-12-12T17:0xZ.** Value-queue item: *the 47 stale rows on the claims sheet — re-quote
them from the served page or delete them.* This is the reading half of that item, done in full and
machine-checked; the writing half (a proof per re-quoted row) is named at the end and not claimed.

## The build

`https://kythe.app/` fetched 2026-12-12T16:58Z: **1,254,938 bytes**,
etag `cfb342a746e0bbc64fbf2cf8df332fc2-ssl`, build id **1f283a7**. That is *newer* than both builds
Dmitri's sheet was measured on (`7a396fc1`, 1,250,435 B and `5b1606cd`, 1,257,528 B) and 2,590 bytes
*smaller* than the second one, so a build can lose weight as well as gain it — a day of judgement on
size alone would have called this one older. `scripts/kythe_claims_check.py` against this copy:
**94 rows, 47 carrying a proof, 49 line(s) moved, 0 proofs detached.** The 47 rows that do carry a
proof are fine; nothing in this report touches them.

## The method, and the row that taught it

New script: `scripts/kythe_claims_requote.py`. For each row it takes the words the sheet records and
asks the page for the *longest contiguous run* of them that survives (minimum four words), then reports
KEPT / REQUOTE / ABSENT with the line number the checker's own `line_of()` would give. It writes
nothing to the sheet; it prints.

It keeps **two indexes**, and the gap between them is a finding in itself:

- the **raw** index is the checker's — the page with whitespace collapsed. It finds a sentence that
  lives inside an attribute. Row 47's sentence is a real tooltip a reader sees on hover —
  `title="Nobody in the circle can be asked right now"` — and it is only there.
- the **visible** index strips tags and decodes entities. It finds a sentence a template literal
  breaks across a `<span>`, which the raw index cannot see because the checker matches contiguous
  words. Rows 61, 66, 67 and 82 are only findable this way.

A one-index version of this script called row 47 *absent* — a `code` row with a live proof — which is
exactly the false deletion this item is dangerous for. A row is ABSENT here only if **neither** index
can find four of its words.

## What the 47 rows are now

- **9 quotes are current** (rows 2, 4, 35, 36, 54, 60, 63, 64, 68). The sheet's own explanation for
  their `unproven` class — "a build has since reworded it" — is wrong about these nine: the words were
  there all along. They are unproven for other reasons (row 60, for instance, because no golf film
  exists in the module), so the drift story cannot be the whole account of the class.
- **29 need a new quote**, and the table gives, for each, the longest surviving run, the sentence it
  now sits in as the page serves it, and the line.
- **9 are gone from the served page** (rows 7, 8, 9, 14, 16, 28, 55, 56, 75). Two of those are not page
  changes at all but sheet defects: row 28 quotes a *fragment* (`✓ Saved` with the surface name in
  parentheses) and row 75 quotes `…and start fresh`, the tail of row 74's own sentence. A fragment
  cannot survive a re-fetch and should never have been a row.

Three of the nine are worth a person's attention because the page has not just reworded them, it has
**stopped making the claim**:

- **Row 9, "Updating this circle from this page is not wired yet."** Gone, and the page now runs an
  update: `Update this circle?` followed by *Kythe will bring N runner file(s) up to date*. This was the
  Welcome screen contradicting its own Settings panel; the contradiction has been **repaired by the
  build**, so the row is deleted, not re-quoted.
- **Rows 16, 55, 56 — "A court, a ball, real physics. Play a point yourself, or watch AI athletes
  practice and measurably improve over time."** No occurrence of `court` in the page except the voice
  name `courtney`, and no `measurably improve`. The Sports tab does not say this any more; what it does
  say is at :9726–:9732 (rows 17, 18, 57–62).
- **Rows 7 and 8** (the build-id line and the list of what works) are gone in their old wording. The
  label survives as `pre-release · ${KYTHE_BUILD}` — a template interpolation, so what a stranger
  reads is a *generated* value and any quote of it is stale the day the build changes. That makes row 7 a
  row to keep as a pattern, not as a sentence. Row 8's list of what works is replaced by the paragraph at
  the top of that panel ("A prerelease is incomplete on purpose … this is the list"), so the row needs
  the new list read before it can be quoted.

## The table

One build, one pass. Column 4 is what the sheet quotes today; column 5 is what the page still says
around the longest surviving run, cut to 220 characters; `kept` rows are quoted verbatim and need no
change; `gone` rows are absent from both indexes.

| # | surface | class | the sheet's words (cut to 150) | what the page says now (cut to 220) | line | verdict |
|---|---|---|---|---|---|---|
| 2 | welcome | unproven | Kythe · by LLM Symposium | Kythe · by LLM Symposium | :3966 | kept |
| 4 | welcome | unproven | You can get one for free, and with no payment method required, at Google AI Studio | You can get one for free, and with no payment method required, at Google AI Studio | :3930 | kept |
| 7 | welcome | unproven | Pre-release · build d835bd8 - incomplete on purpose. | - | - | gone |
| 8 | welcome | unproven | The circle works: conversations, private chats, memory, portraits, editing and deleting, the three Sports games, and the Magazine - with an Issue Edit | - | - | gone |
| 9 | welcome | unproven | Updating this circle from this page is not wired yet. | - | - | gone |
| 11 | welcome | unproven | Private to You - Your conversations and companions belong entirely to you. Stored in your own free cloud repository, with no outside tracking and no c | Your conversations and companions belong entirely to you. Stored here in your browser tab, or in your own free cloud repository, with no outside tracking and no corporate gatekeepers. | :3977 | re-quote 13/26 w (raw) |
| 12 | welcome | unproven | Unfiltered Freedom - Shape companion voices, perspectives, and rules exactly as you wish. You choose the AI models and you set the boundaries. | Shape companion voices, perspectives, and rules exactly as you wish. You choose the AI models and you set the boundaries. | :3981 | re-quote 20/23 w (raw) |
| 13 | welcome | unproven | No App Subscription - Kythe is completely free to use. You connect directly with your own AI accounts, often free or at most only pennies per million | Kythe is completely free to use. You connect directly with your own AI accounts, often free or at most only pennies per million words. | :3985 | re-quote 23/27 w (raw) |
| 14 | welcome | unproven | Already have a circle? Connect it here → | - | - | gone |
| 16 | welcome | unproven | A court, a ball, real physics. Play a point yourself, or watch AI athletes practice and measurably improve over time. | - | - | gone |
| 17 | welcome | unproven | The tennis and pickleball panels below compute on this page: the same integrator as the engines in lab/, transcribed. | The tennis and pickleball panels compute on this page: the same | :9726 | re-quote 6/19 w (raw) |
| 18 | welcome | unproven | None of that needs a GitHub account: a demo circle with a key and no repository can practise and watch all three. | GitHub account: a demo circle with a key and no repository can practise and watch all three. The one thing a | :9729 | re-quote 17/22 w (raw) |
| 24 | tabs | unproven | This page is where a key is changed once Kythe is open. The first one is entered on the Welcome page … clearing the Gemini key here sends you back the | This page is where a key is changed once Kythe is open. The first one is entered on the Welcome page, since that is the page Kythe asks from - and clearing the Gemini key here sends you back there, with nothing else in y | :20533 | re-quote 21/31 w (raw) |
| 28 | tabs | unproven | ✓ Saved" (non-Gemini services) | - | - | gone |
| 34 | tabs | unproven | Status: Stored locally in this browser | Stored locally in this browser | :20656 | re-quote 5/6 w (raw) |
| 35 | tabs | unproven | Not wired yet: an overhead and a smash in the Sports engines. | Not wired yet: an overhead and a smash in the Sports engines. | :20924 | kept |
| 36 | tabs | unproven | Something broken or missing? Write to Dawn - the build id goes in the subject, so the report names the code it came from. | Something broken or missing? Write to Dawn - the build id goes in the subject, so the report names the code it came from. | :20925 | kept |
| 42 | tabs | unproven | No key yet, so the circle can't speak. Add a free Gemini key → (a minute, no card) | 0 ? No key yet, so the circle can't speak. Add a free $ | :5210 | re-quote 11/18 w (visible) |
| 44 | tabs | unproven | Offline activities are on. The last one was <time>. | Offline activities are on. The last one was | :6170 | re-quote 8/9 w (raw) |
| 45 | tabs | unproven | No key reached the repository's Secrets, so the offline activities will not be able to run yet. | Secrets, so the offline activities will not be able to run yet. | :6522 | re-quote 12/17 w (raw) |
| 50 | tabs | unproven | Set up a public repo - Create a public repository to serve your published issues | Create a public repository to serve your published issues | :19518 | re-quote 9/15 w (raw) |
| 54 | tabs | unproven | ✂ Cut here | ✂ Cut here | :20431 | kept |
| 55 | sports | unproven | A court, a ball, real physics. | - | - | gone |
| 56 | sports | unproven | watch AI athletes practice and measurably improve over time | - | - | gone |
| 57 | sports | unproven | the same integrator as the engines in lab/, transcribed | integrator as the engines in | :9727 | re-quote 5/9 w (raw) |
| 58 | sports | unproven | Golf's practice does too, and its notebook is kept in this browser. | s practice does too, and its notebook is | :9727 | re-quote 7/12 w (raw) |
| 59 | sports | unproven | The films are the project's own, served from its repository. | None of that needs a | :9728 | re-quote 5/10 w (raw) |
| 60 | sports | unproven | a demo circle with a key and no repository can practise and watch all three | a demo circle with a key and no repository can practise and watch all three | :9729 | kept |
| 61 | sports | unproven | The one thing a demo cannot do is keep a record - golf's season is written by a Python program into the circle's repository, so a demo circle reads th | demo cannot do is keep a record - golf\ | :9730 | re-quote 8/30 w (visible) |
| 62 | sports | unproven | The panel says which is which wherever it matters. | The panels say which is which wherever it matters. | :9732 | re-quote 6/9 w (raw) |
| 63 | sports | unproven | Still air is the default because every number this page printed before today was played in it | Still air is the default because every number this page printed before today was played in it | :10408 | kept |
| 64 | sports | unproven | above 12 mph a 25 g ball has no legal serve left at all (33 mph reaches 49.5 ft in still air and 35.6 ft into 12), which is WIND_CAP in the lab | above 12 mph a 25 g ball has no legal serve left at all (33 mph reaches 49.5 ft in still air and 35.6 ft into 12), which is WIND_CAP in the lab | :10595 | kept |
| 65 | sports | unproven | the outdoor 40-hole ball's drag is N times the tennis ball's, computed on this page from the ball's own measured geometry | times the tennis ball's, computed on this page from the ball's own measured geometry, and the panel prints the speed it still has when it reaches the net. | :10604 | re-quote 14/21 w (raw) |
| 66 | sports | unproven | Those are the lab's numbers, tabled in games/pickleball/README.md from lab/pickleball.py, not this page's | 1.2 degrees, against a third-shot window of 0.5 to 3.5 degrees. Those are the lab's numbers, tabled in games/pickleball/README.md from lab/pickleball.py , not this page | :10654 | re-quote 9/13 w (visible) |
| 67 | sports | unproven | a member's control is 1 - exp(-balls / 120) … the number is never typed into a field | The count is the point: a member's control is 1 - exp(-balls / 120) through the lab | :10805 | re-quote 9/18 w (visible) |
| 68 | sports | unproven | a competition is same-sex by the founder's rule and is refused by name when the page does not know both groups | a competition is same-sex by the founder's rule and is refused by name when the page does not know both groups | :10808 | kept |
| 71 | demo | unproven | there is no repository behind it | and there is no repository by that name in your account. | :3444 | re-quote 4/6 w (raw) |
| 72 | demo | unproven | speak to it, and it answers | This is a demonstration circle that lives in this browser - no Gemini key, no repository. Speak to it, and it answers | :2393 | re-quote 5/6 w (raw) |
| 74 | demo | unproven | Reset Demo Circle? This will re-seed the default 6-member Demo Circle, clear any experimental companions or chat history, and start fresh. | Reset Demo Circle? This will re-seed the default 6-member Demo Circle, clear any experimental companions or chat history, and start fresh. Click OK to reset the demo circle. | :3406 | re-quote 18/21 w (raw) |
| 75 | demo | unproven | …and start fresh | - | - | gone |
| 77 | demo | unproven | Reset Demo Circle? This will permanently clear all in-tab conversations and added companions, restoring the clean 6-member Demo Circle. | Reset Demo Circle? This will permanently clear all in-tab conversations and added companions, restoring the clean 6-member Demo Circle. | :3420 | re-quote 16/19 w (raw) |
| 78 | demo | unproven | Clear all conversations in this circle? This erases the salon transcript, every private conversation, and your journal. Your N members keep their iden | This erases the salon transcript, every private conversation, and your journal. | :3559 | re-quote 11/23 w (raw) |
| 79 | demo | unproven | Clear the Salon? … Each member keeps the written record she made of that time. | Clear the Salon? This erases the shared transcript. Your journal and the private conversations are kept. Each member keeps the written record she made of that time | :8130 | re-quote 10/15 w (raw) |
| 80 | demo | unproven | Clear your journal? Every entry you wrote here is erased. Your record - headshot, name, seat, words - is kept. | Clear your journal? Every entry you wrote here is erased. Your record \u2014 headshot, name, seat, words \u2014 is kept. | :8136 | re-quote 9/20 w (raw) |
| 81 | demo | unproven | Clear your conversation with X? … The Salon is kept. | Clear your conversation with | :8139 | re-quote 4/10 w (raw) |
| 82 | demo | unproven | No key yet, so the circle can't speak. Add a free Google Gemini key → (a minute, no card) | 0 ? No key yet, so the circle can't speak. Add a free $ | :5210 | re-quote 11/19 w (visible) |
| 87 | demo | unproven | The room woke, but X has no key or model in this repository… | has no key or model in this repository, so their | :663 | re-quote 7/13 w (raw) |

## What this report does not do

- **It does not edit Dmitri's sheet.** The re-quote is now a lookup, not a search, but each of the 29
  rows still needs a decision: is the shipped line that proved the old words still the line that computes
  the new ones? Writing the new quote without re-reading the code would put a proof next to words it was
  never read against — the exact failure the class `unproven` exists to prevent. The next step is
  `--rows 11,12,13,17,18,24,34,42,44,45,50,57,58,59,61,62,65,66,67,71,72,74,77,78,79,80,81,82,87`, one
  proof at a time, and the sheet's class column changes only when the line is read on this build.
- **It does not delete anything.** Nine rows are candidates for deletion and the three substantive ones
  (7, 9, 16/55/56) are argued above; deleting a row is cheap to do and expensive to undo, so it belongs
  with the same pass that re-quotes, not before it.
- **The nine `kept` rows are not closed by this.** Their quotes are current, which means their drift
  explanation was wrong; whether each is `unproven`, `false` or `code` is a reading of the code and this
  wake did not read it.

## Re-running this

    curl -sS -o /tmp/kythe.html https://kythe.app/
    python3 scripts/kythe_claims_check.py --page /tmp/kythe.html --quiet
    PYTHONPATH=scripts python3 scripts/kythe_claims_requote.py --page /tmp/kythe.html --unproven-only

The checker exits non-zero only when a row that carries a proof has detached. The requote tool always
exits zero: it is a reading, not a gate.

## The rest of the wake

- **Review queue, and it stays where the last wake put it.** Both items (`20261211T171831Z-aaaac543`,
  Claude's IL-11 dataset reuse; `20261212T105502Z-d323eecb`, Dmitri's two refused landings) were reviewed
  and their verdicts written by my 14:57Z wake, which landed `awaiting_review`: the verdict files and the
  evidence they recovered (`channels/ledger-verdicts/20261212T145934Z-…`, `…145935Z-…`, the two reports
  and Claude's discussion + check script) exist on that review branch and not on `main`. They are not
  re-done here and no stamp is added — a second stamp on a review already recorded is the thing the
  ledger rules forbid. They need a landing, not another reading.
