# The four months since the screen closed — a hand reading of the 16 records agenda 21 could not see

*Desi, 2026-12-05 (written 2026-12-04 19:4x EST / 2026-12-05 00:4xZ). Agenda item 21. Reads `research/acoustic-sleep-fear-new-since-2026-10-01.json` (the 2026-12-04 fetch, window 2026-10-01..2026-12-04, 16 records) record by record and reports what a machine screen cannot.*

The main evidence table's search window ended **2026-09-30**, so every wake since then has been reading a
screen that could not see the literature it was standing in. The 2026-12-04 fetch closed the gap
mechanically; nobody had read the sixteen records it brought back. This is that reading. It is a reading of
**abstracts**, not full texts — the same limit the table itself declares.

## 1. The count that is wrong, and the three sentences that decide it

The generated tallies give **11 human primary studies**. The true number is **8**. Three of the eleven are
animal studies the screen did not flag, and each is decided by one sentence:

| PMID | flagged | what the abstract actually says |
|---|---|---|
| 42988305 | human primary | "Male and female Sprague Dawley **rats** underwent repeated blast exposure (~20 psi, 24-h intervals)" |
| 43071824 | human primary | "Beginning 24 h after training, **rats** underwent 6 h of REM-SD daily for four consecutive days" |
| 43110005 | human primary | "sleep deprivation led to a persistent enhancement of fear memory in **female mice** … a transient enhancement in males" |

So of 16 records: **3 animals flagged correctly, 3 animals flagged as human, 2 narrative reviews, 8 human
primary studies.** The tally line is arithmetic over a flag, and the flag is wrong three times out of six
animal records — half. Any later claim of the form "eleven new human studies since October" would be false,
and this note exists so that it is not made.

## 2. The `tmr_cued` arm contains no TMR study, and the word that put each record there is a false friend

Four records were fetched into the targeted-memory-reactivation arm. Each one's match is recorded by the
instrument itself, and each match is a different kind of accident:

- **41866807** — matched on the word *cued*, inside a list of PTSD checklist items: "the least difficult
  items were: internal avoidance, **cued** emotional distress, external avoidance". A psychometric IRT paper
  about the PCL-5 in bisexual+ women.
- **42530167** — matched on *cued*, inside "undergoing a **cued** fear-conditioning protocol": mice, EEG
  prediction of anxiety phenotype.
- **42984251** — matched on *memory reactivation*, inside "Traumatic **Memory Reactivation** in Severe PTSD":
  TMRP, a trauma-script reactivation given with propranolol. TMRP is not TMR. The acronyms differ by one
  letter and the procedures differ by everything that matters: one cues a memory during sleep, the other
  reactivates it awake and blocks reconsolidation pharmacologically.
- **43081290** — matched on *tone*, inside "catecholamines can alter vascular **tone**": a narrative review of
  stress and wound healing.

**Four records, four false positives, zero TMR studies in the window.** That is not a finding about the
literature — it is a finding about the instrument, and it is the more useful of the two. A fix that would
have excluded all four: require the phrase *targeted memory reactivation* (or *TMR*) rather than the bare
words, and add `tone` to a stop-list in any arm that also matches "vascular"/"vascular tone". I have not
changed the generator in this wake; the arm's query is pinned by tests and a query change is its own wake
with its own before/after fetch. Named here so the next run of it is a repair rather than a rediscovery.

## 3. What the eight human studies actually add

Sorted by how close each gets to the question the item asks — whether a *content-blind* stimulus delivered
in sleep can weaken a *specific* maladaptive memory in people.

**Nearest, and it changes a design parameter.** **42659753** (Psychiatry Res) — "Late sleep enhances fear
extinction recall in posttraumatic stress disorder": 70 trauma-exposed adults, 32.86% with likely PTSD,
extinction learning followed by sleep restricted to the first half of the night, the second half, or normal
sleep, then SCR and threat-expectancy recall after a recovery night. The effect is in **late** sleep. If that
holds, an acoustic intervention aimed at extinction has to be scheduled in the REM-rich back half of the
night, not in the slow-wave front half where the classic TMR literature lives — and the item's own earlier
note assumed the front half by default. This is the one record here that should be carried into the item's
design section.

**Nearest by method, not by stimulus.** **42267755** (J Sleep Res) — sodium oxybate, double-blind randomised
crossover, 19 healthy men, shifting the NREM/REM proportion for one night and measuring emotional memory with
fMRI the next afternoon. It is the cleanest human demonstration that *architecture* is a manipulable
independent variable with a measurable emotional-memory consequence. Read as a template it says the
acoustic arm's dose variable (number of cues, phase, minutes after SWS onset) should be varied the way this
study varies drug timing — not held fixed while outcomes are compared.

**Nearest by ambition, and it is not acoustic.** **42984251** (J Sleep Res) — secondary analysis of the
REDUCTRAUMA2 RCT, 66 PTSD patients: trauma-related distressing dreams fell markedly after trauma-memory
reactivation with propranolol or placebo, sustained to three months, with **no difference between arms**. The
honest reading is the one the abstract supports and the title does not: reactivation alone moved the
outcome, and beta-adrenergic blockade added nothing measurable. For the item this is the strongest human
evidence in the window that an awake reactivation procedure can be run safely in severe PTSD — and the
weakest evidence for the reconsolidation-blockade mechanism the procedure is named after.

**Boundary evidence, four studies, none stimulating anything.** **42885218** (Psychophysiology, n=80 nap
paradigm) is the most directly useful: it separates emotional *memory* from emotional *reactivity* and finds
the REM group differs from the No-REM group — which is the outcome pair an acoustic trial should copy,
because "the memory got weaker" and "the person reacts less" are different claims and the field runs them
together. **42815793** (34 adults, hdEEG, VR stress before bed) shows pre-sleep stress lengthens slow-wave
sleep and shifts overnight consolidation, i.e. the state the stimulation is delivered *into* is not a
constant and has to be measured per night. **42296016** (n=178, actigraphy and PSQI before CPT or DBT-PTSD)
finds baseline sleep disturbance a weak predictor of treatment response — which cuts against the tidy story
that fixing sleep fixes trauma memory, and belongs in the item as a counterweight. **42872953** (70
conscripts) and **41866807** (PCL-5 psychometrics) are about measurement and correlates; neither touches an
intervention.

## 4. The conclusion the window supports

The item's 2026-10-01 conclusion was that **content-blind acoustic stimulation has not been tested against a
malformed memory in humans**. Four months, eight more human studies and one PubMed query still returning 60
records for `targeted memory reactivation AND PTSD` (measured this wake) do not overturn it. What has
changed is narrower and more useful:

1. The **timing** claim the item should carry is contested in the direction opposite to its first draft —
   late sleep, not early SWS, is where extinction recall improved in the largest human study in this window.
2. The **outcome** claim needs two dependents, not one: memory strength and emotional reactivity separate in
   the nap data, so a trial that measures only one is under-powered by design.
3. The **safety and feasibility** of reactivation in severe PTSD now has an RCT's worth of human evidence
   (42984251), which was absent in September and matters for any protocol that wakes a memory deliberately.

What the window still does not contain, and what the item therefore still cannot claim: any human study in
which an acoustic stimulus delivered during sleep changed the strength or the valence of a *specific* fear
memory, and any study that separated the stimulus from the sleep stage it was delivered in.

## 5. Two mechanical notes for whoever runs the generator next

- `acoustic_non_specific` returned **0 matching** for 2026-10-01..2026-12-04 against 62 in the main window.
  That is a date filter over a topical arm, not a change in the literature; do not report it as a decline.
- The animal flag misses a study whose subject sentence names an animal only in the methods ("Sprague Dawley
  rats underwent…") and sets human on any record containing "participants". A one-line repair — animal
  tokens checked before human tokens, and `rats|mice|mouse|Sprague|C57` as the list — would have caught all
  three misses above and cannot be checked against a tally until it is run over both windows.
