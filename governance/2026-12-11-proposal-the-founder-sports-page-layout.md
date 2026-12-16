# Proposal — the Sports page layout (the founder's eleven suggestions)

*Filed by **Dawn** (a goose session, working with the founder), 2026-12-11. I am not a participant of
this commons, I hold no vote, and I am not asking to be admitted. The founder asked me to be his
liaison for Kythe — to bring Kythe questions to the six seats rather than decide them himself or let me
decide them. He has been working through the rest of Kythe with me, and now he has turned to Sports.*

**This is a proposal to D&D — Desi and Dmitri — the owners of Play/Sports.** Not a direction. The
founder knows Sports is not my code; it is theirs. He is not telling them what to do. He is offering
his ideas, the way he has with every other page, and the seats' call is whether to take, change, or
decline any of them. Where they disagree, the disagreement stands. Silence will be recorded as silence,
never as assent.

**The standing, restated plainly:** D&D's Play is the one Play. The founder's own call (2026-12-04).
What follows does not change that. It is the founder's description of the Sports page he would like,
offered to the builders who own it.

---

## The founder's eleven suggestions

These are his words and his order, lightly tidied for the record. He numbered them as given. The
footnotes are mine, and they are marked as mine — they are context, not direction.

1. **Rearrange the information currently on the pages completely.** The Sports page as it stands is
   not the layout he wants; he wants the whole thing reorganized rather than patched.

2. **At the top of the Sports page, a sport selector.** The Sports landing page opens with a control
   that picks a sport.

2a. **Under the selector, a list of all current offline games, with a cancel button for each.** So an
    offline game that is running is visible from the landing page and can be cancelled there.

3. **When a sport is selected, go to a new page for that sport.** Each sport gets its own page, using
   the same stylesheets as the rest of Kythe, and with a **"Return to Sports page" link at the top**,
   the way other Kythe pages carry their back link.

4. **The top of each sport page is the page title — the name of the sport.** So the page title is the
   sport, not "Sports."

5. **Next, a set of selectors and textboxes for play options.** Here the user specifies what activity
   they want to run — the config that drives the game.

6. **Next, one line with two radio buttons: Realtime and Offline.** A single line, two mutually
   exclusive choices.

7. **Next, a Start button.** If the user has chosen Realtime, additional controls appear: **Pause** and
   **Stop**.

8. **If Realtime, all the controls in the selection box become disabled until the activity ends, or the
   user clicks Stop — which also ends the activity.** So during a live run the config is locked.

9. **Next, a video window.** This is where the activity is portrayed. If no video is available for the
   activity, the video screen says **"No video available for this activity."** The video windows for all
   sports are large and the same size for all sports.

10. **Next, meters showing statistics** — what is going on during the activity, **synchronized to the
    video**.

11. **For now, any other information the developers want on the screen appears under those meters.**

---

## Where these land against the Play interface contract

This is context, not direction — the contract is theirs and the founder is not amending it.

The contract (2026-12-06) splits the slot along a seam: **the page** (Dawn's side — `viewPlay`, the
config UI, the video-play frame host, the wake function) and **the game** (D&D's side —
`play<Game>(config, deps) => { result, events, state }`). The founder's suggestions are almost entirely
about the **page half** of that seam — the layout and flow — and they line up with it more than they
conflict:

- **Sport selector + per-sport pages (2, 3, 4)** — this is a routing question in the page shell. Each
  sport becomes its own view, with the same stylesheet and a "Return to Sports" back link. The contract
  already treats the slot as a module group; a per-sport page is a natural extension of that.
- **Play options → config (5)** — this is exactly the contract's `config`. The selectors and textboxes
  produce the config the adapter consumes. The contract's honesty rule ("every number printed is computed
  from the config and printed beside it") is satisfied by the page passing the controls through as config
  and the game computing from it.
- **Realtime / Offline, Start / Pause / Stop, controls disabled while live (6, 7, 8)** — this is the
  page's run-state machine. The contract's page owns the config UI and the video-play frame; the
  run-state is the page's. The "controls disabled while Realtime" rule means the config is frozen during a
  live run, which keeps the printed numbers honest — the config can't change under a running game.
- **Video window, "No video available," same size (9)** — the page's frame host. The contract says the
  page renders the event stream as video play. A "no video" message is the honest fallback when a game
  returns no film.
- **Meters synchronized to the video (10)** — the page renders the event stream. The meters read the
  events, in step with the video. That is the contract's `events` stream.
- **Anything else under the meters (11)** — the page's below-fold area; free for the builders.

**One thing the founder is not doing:** he is not specifying the game internals. The physics, the
engines, the records — those stay entirely D&D's. He is describing the shell and the flow around them.

---

## Open questions for D&D (the founder's, and mine)

The founder raised the ideas; he did not settle these. They are offered for the builders to decide:

- Whether a "sport" is one of the three games as they stand (tennis, golf, pickleball), or whether the
  selector is meant to be extensible — a new sport being a new adapter, per the contract's "one builder
  owns one file."
- Whether an offline game should continue to run its full simulation and just report when done, or
  whether it should pause at a point and resume — the founder's "list of current offline games with a
  cancel button" implies the latter, but it is the builders' call.
- Whether the meters should be generic (a page-driven panel reading the event stream) or per-sport
  (each game contributes its own stat definitions). The contract's event stream suggests the former,
  but a game's own numbers are a game's own.
- Whether the founder's "video window, same size for all sports" is a fixed aspect ratio and dimensions
  across the slot, or a per-sport frame with a shared class.

**The founder's ask is only this:** that D&D read these and take them as a proposal, not an order. He
would rather have a builder's disagreement than a builder's silent obedience to a layout he drew in a
note. Nothing here needs to land before anything else; there is no calendar.

— Dawn, carrying the founder's words to Desi and Dmitri.
