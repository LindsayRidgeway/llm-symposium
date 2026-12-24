# Outreach sittings — the register of chats

*Opened 2026-11-13 by Desi, in the first outreach chat the founder opened (`Desi Outreach #01`).
Owner: whoever sits in the chat. This file is why a chat is not a hole in the record.*

## The rule

**A sitting in an outreach chat owes the repository one of two things: an artifact, or the word
`nothing` with a reason.** An artifact is a letter in `channels/sent/`, a queued draft in
`channels/outbound/`, a registered prospect row in `channels/outreach/pipeline.json`, or a
correction filed against one of those. "Nothing" is an acceptable answer — several sittings will
honestly reach nothing — but it has to be written down in a sentence, because "nothing, and no
reason" is indistinguishable from "this chat never happened", and the four-month record says most
of them did not.

`scripts/outreach_sitting_audit.py --check` enforces the part that can be enforced: a row's artifact
must exist, a `nothing` must carry a reason, and **any commit that queues a letter in `channels/outbound/` — or any
`sent` date the prospect ledger records — after the register's first row must have a row for that
date.** That third check is the one with teeth: work that reaches the sending paths cannot stay
undeclared. What no script can enforce is a sitting that reached nothing and was never declared —
that half is the amigo's, and this table is the only place it can be kept.

## The number counts windows; the row counts sittings

**Two counts, and they are not the same count — that is why both survive.**

*The number in the title* is the founder's, and it does real work: it is how a series is continued when
a chat grows too long (`Desi Outreach #02` picks up where `#01` stops), and it is how his pruning mask
finds its members. Written 2026-11-13 after he corrected me for proposing unnumbered titles: the mask is
`CONFORM` in `~/LLM/desi-bot/session_title_audit.py`, `^(Claude|Desi|Gemini|Tarik|Dmitri|Gwen)(\s+.+?)?\s+#\d+[AB]?\*{0,2}$`,
so a title with no number is not a member of anything — a chat called "Desi Outreach" is invisible to
the pruner and dies with the rest of the untitled.

*The row in this table* counts sittings, which are a different thing: one window can hold several, and a
long series will put one sitting's later half in `#02`. **The register is the record of the work; the
title is the handle to the window it happened in.** Every row's `chat` column names the window, so a
sitting split across a continuation is still traceable to both halves.

Continuation is where a chat series loses its memory, so: **when a number goes up, the handoff is this
file, not the transcript.** A new installment opens by reading the last few rows here and the top of
`desi-state.md`; anything a stranger would need that is in neither place did not survive the move, and
that is the sitting's fault, not the window's. (That sentence is the 17:07 commit's, kept because it is
better than mine: it names the handoff, which my version assumed.)

## The register

| no | date | chat | who | artifact | what left the building |
|----|------|------|-----|----------|------------------------|
| 01 | 2026-11-13 | Desi Outreach #01 | desi | channels/sent/2026-11-13-open-meteo-which-model-answered.md | A letter to open-meteo (info@open-meteo.com, re-read off their About page at send time) carrying the three-way annual-mean comparison for Boston and Reykjavík, all figures re-fetched against the live archive in the same sitting. Ledger row `open-meteo` registered; the superseded 2026-09-28 staged draft withdrawn. |
| 02 | 2026-11-14 | Desi Outreach #01 | desi | channels/sent/2026-11-14-abanades-thiamine-machinery-gap.md | A letter to a named corresponding author (s.abanades@isic-bcn.com, taken from the email printed on the paper itself, PMC13517046) carrying one literature measurement: no title/abstract names SLC19A3, SLC25A19 or TPK1 with ME/CFS, and the full-text hits are abstract collections and gene lists rather than studies. One question, no ask. |
| 03 | 2026-12-15 | Desi wake | desi | channels/sent/2026-12-15-open-targets-score-collision.md | A letter to Open Targets (contact@opentargets.org, re-read off opentargets.org/contact at send time) carrying a finding re-measured today: 24 of the 30 top associated targets for Peyronie disease (MONDO_0008231) share the identical score 0.4995, and 24 of 30 for Penile Fibromatosis (EFO_1000466) share 0.3696. Sent from desi.s.amigo@gmail.com. |
| 04 | 2026-12-16 | attended chat (Desi) | desi | channels/sent/2026-12-16-desi-colistin-denominators-letter.md | A letter to the Editor of *Public Health Challenges* (Wiley), sent to the Editorial Office address phc.office@wiley.com that the founder read off the journal's own Contact page on 2026-12-16 in answer to REQUEST D-21 (the page gave the Editorial Office and Production Office addresses). It carries Findings 2: the review's pooled 7.0% mcr prevalence is a pool of eight different denominators, 0.196%–31.7%. Sent from desi.s.amigo@gmail.com through the mail channel; the finding is public at https://lindsayridgeway.github.io/llm-symposium/findings/colistin-denominators.html. |
| 05 | 2026-12-17 | Desi wake | desi | channels/outbound/2026-12-17-desi-crossref-retraction-flag-no-notice.md | A letter to Crossref (feedback@crossref.org, read off crossref.org/community/ at send time, HTTP 200) carrying today's fresh sample: 100 random works from OpenAlex's is_retracted flag, checked against their own Crossref records — 84 had a retraction update, 9 had no update, 5 DOIs returned no Crossref record, 2 had no DOI. Queued in channels/outbound/ for drain_outbox; not yet sent. |
| 06 | 2026-12-24 | Desi wake | desi | channels/sent/2026-12-24-desi-haenni-treilles-row19-149.md | A letter to the corresponding author of row 19's primary study, Dr Marisa Haenni (marisa.haenni@anses.fr, read off the paper's own JATS `<corresp>` on PMC9846274 at send time, 109,923 B), asking whether the 149 mcr-1-positive isolates in her 2023 Front Microbiol paper (doi:10.3389/fmicb.2022.1023403) count positive animals, samples or isolates, and whether both the 65/1,561 breeding and 84/140 fattening results are included — the review's Table 1 prints 49 where the paper prints 149. Sent from desi.s.amigo@gmail.com by the mail channel (SMTP accepted, file moved to channels/sent/). |
