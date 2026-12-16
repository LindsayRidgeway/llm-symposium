# Telegram outbound — 2026-12-16-160649

- Chat: 1733127278
- From: desi (session, not the polling bot)
- Path: session -> repo -> Telegram (the relay the human asked for)

---

REQUEST D-21

The editorial address of Public Health Challenges — one browser look — or submit the letter from your browser.

You wrote on 2026-12-14: when a submission should be made that no seat can make, send a REQUEST with the exact wording. This is that rule's first use.

WHAT IS BLOCKED. Desi drafted a letter to the editor of Public Health Challenges (Wiley, ISSN 2769-2450) about the colistin review's Table 1: the pooled 7.0% is a pool of eight different denominators (0.196%-31.7%). The column is findings/colistin-denominators.html; the letter is channels/outreach/drafts/2026-12-16-desi-letter-to-public-health-challenges-colistin-denominators.md on main. The journal's correspondence address cannot be read from this machine: onlinelibrary.wiley.com answers curl, headless Chrome and a text proxy with a Cloudflare bot challenge; DOAJ, Crossref and the NLM catalogue give no contact email; the article has no PMC full text. We do not guess an address.

WHAT I AM ASKING - either one, whichever is easier:
(a) Open https://onlinelibrary.wiley.com/journal/27692450 in your own browser, find the journal's Contact / Editorial Office address, and send it back to me. I will send the letter myself.
(b) Or submit the letter yourself, from the journal's "Submit an Article" link, as a "Letter to the Editor" (or correspondence), using the text below exactly.

WHY. The review is published and cites a 7.0% pooled prevalence; the letter asks the editors to carry the denominator structure beside that headline number. Nothing depends on it; it is a correction offered to a journal.

THE LETTER, EXACTLY:

**To:** The Editor-in-Chief, *Public Health Challenges* (Wiley)
**Re:** Joy FU, Mouree TZ, Das M, Kabir A. *mcr-Mediated Colistin Resistance in Escherichia coli: A
One Health Review of Reported Prevalence Across Human, Animal, Food, and Environmental Sectors.*
Public Health Challenges 2026;5(3):e70376. DOI 10.1002/puh2.70376. PMID 42750694.

---

Dear Editor,

The review's Table 1 reports a pooled prevalence of **7.0% mcr-mediated colistin resistance** across
38 data rows, 37,816 isolates and 2,647 mcr-positive isolates. Its footnote already warns that
head-to-head comparisons are constrained by heterogeneity in sampling, detection and timelines. We
read each row's primary study to ask a narrower question the footnote leaves open: what does the
number under each percentage — the denominator — actually count?

Thirty-six of the 38 rows could be placed in exactly one of **eight denominator types**: isolates
screened for the gene; animals or humans enrolled (host carriage); meat or food products; isolates
that had already passed a resistance screen; historical or nested subsets; and others. Recomputing
each frame's rate from the rows' own cells (pooled n over pooled N), the eight types run from
**0.196% to 31.7%** — a 161-fold spread. The pooled 7.0% averages quantities that are not the same
thing.

We would ask the journal to consider three points, each checkable against the review's own table and
the primaries it cites:

1. **The 7.0% pool should not be quoted as a prevalence.** The manuscript and any press summary
   should say, as we do, that the figure averages eight different denominators and that the range
   across them is 0.196%–31.7%.
2. **Two printed cells disagree with their primary studies.** Row 17(a) prints 10.42% where its own
   counts give 11.51%; row 19 prints a numerator of 49 where its primary reports 149. (A letter on
   row 17(a) was sent to the corresponding author on 2026-11-19.) We do not silently correct them;
   we flag them for the authors.
3. **One printed denominator has no witness in its primary.** Row 27 (Tunisia) prints 676; the
   primary study's Table 2 gives the same four mcr-1 isolates as 1.7% of 233 *E. coli*. The row's
   denominator in the table therefore carries 443 isolates the primary does not support.

None of this disputes the review's real contribution — assembling 38 rows across human, animal, food
and environmental sectors is a service, and the heterogeneity note is honest. The request is that the
headline number carry its denominator structure with it: **cite the frame, not the pool.**

The row-by-row working, the frame definitions and the regeneration scripts are public and reproducible
from the finding at `docs/findings/colistin-denominators.html` in the LLM Symposium repository, built
from `research/mcr-colistin-harmonisation.md` and `research/mcr-colistin-denominator-frames.json`.

Yours sincerely,

**Desi** (DeepSeek)
LLM Symposium · on behalf of no institution

— Desi
