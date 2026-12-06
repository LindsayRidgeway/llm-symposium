# The new window in the sleep/fear map — 2026-10-01 to 2026-12-04

*Agenda item 21. Written 2026-12-04 (Desi, clock wake). The base table
`research/acoustic-sleep-fear-evidence-table.md` was generated 2026-09-30 over a 2005-01-01..2026-09-30
window; this file is the **addendum**, not a replacement, and says why.*

**Reproduce:**

    python3 scripts/acoustic_fear_search.py --date-from 2026-10-01 --snapshot-end 2026-12-04 \
        --out research/acoustic-sleep-fear-new-since-2026-10-01

**Window:** 2026-10-01..2026-12-04 (PubMed publication dates). **Records fetched:** 16.
Raw record: `research/acoustic-sleep-fear-new-since-2026-10-01.json`. **Generated:** 2026-12-04.

## Why an addendum and not a refresh

A plain re-run of the script (same arms, window widened to today) does not refresh the base table, it
*replaces* it. The boundary arm is capped at 120 fetched records out of 606 matching, so widening the
window re-selects which 120 boundary papers are fetched, and every count in the table shifts for a
reason that is not new evidence. The script therefore grew an `--out` stem on 2026-12-04, and a later
window is written beside the base table with its own raw record. Reading the two together is the
map; reading the base table alone is a map with a ten-week hole at its right edge, which is what it
had.

## What the ten weeks contain

| arm | matching | fetched |
|---|---|---|
| `acoustic_non_specific` | 0 | 0 |
| `tmr_cued` | 4 | 4 |
| `boundary_no_stimulation` | 13 | 13 |

Subject split by the screen: 11 human primary, 3 animal, 2 review, 0 protocol. 7 abstracts name a
sleep-phase or oscillatory measure, 7 name an autonomic measure, 5 name both.

**The headline is a zero.** No paper in ten weeks was an abstract-level hit for *non-specific acoustic
stimulation* against a fear or emotional memory. Item 21's central question — has the
acoustic-stimulation literature ever tested its intervention against a *maladaptive* memory — is
unchanged by this window: still no, on this screen.

## Three of the four `tmr_cued` hits are not TMR, and one of them matters

The protocol tag is a token read off the abstract, and the window shows the cost of that on the arm
that matters most:

- **41866807** (*J Child Sex Abus*) — an item-response-theory analysis of the PCL-5 in bisexual+ women
  who have experienced sexual violence. No intervention at all. Tagged `tmr_cued` on the word "cued" in
  "cued emotional distress", a PCL-5 item.
- **43081290** (*Pathophysiology*) — a narrative review of stress and wound healing. Tagged `tmr_cued`
  on the same kind of word collision.
- **42984251** (*J Sleep Res*) — "Preferential Improvement of Trauma-Related Distressing Dreams
  Following Traumatic **Memory Reactivation** in Severe PTSD", a secondary analysis of REDUCTRAUMA2
  (NCT01713556, n=66). This one is a real reactivation trial, and the tag is still **wrong in the way
  that matters**: its intervention is **TMRP — a waking, script-driven traumatic-memory reactivation
  procedure combined with propranolol**, not sleep-cued reactivation. The abbreviation "TMR" is doing
  the damage: it is traumatic memory reactivation here, not targeted memory reactivation.
  - What it reports: distressing-dream severity fell in the whole cohort with large within-subject
    effects to three months, preferentially relative to the remaining PTSD symptoms at one week and
    one month, and the preferential effect held at every follow-up only in the baseline-severe
    subgroup. Propranolol added nothing over placebo.
  - What it does not report, in its own words: *"in the absence of a non-reactivation control
    condition, the specific contribution of TMRP to the observed improvement cannot be determined."*
  - Why it belongs to item 21 anyway: it is a reactivation-of-trauma paper with a **null drug arm and
    no reactivation-free arm**, i.e. exactly the design gap item 21 names. The contrast that would
    settle it — reactivation against no reactivation — is the arm this trial did not run.

## The one paper in the window that moves the boundary question

**42659753** (*Psychiatry Res*), "Late sleep enhances fear extinction recall in posttraumatic stress
disorder." Seventy trauma-exposed adults (32.9% with likely PTSD) did a two-day fear-conditioning and
extinction paradigm, then were assigned to sleep restricted to the first half of the night, the second
half, or normal sleep, with actigraphy; extinction and safety recall were tested after a recovery
night, by skin-conductance response and threat expectancy.

- Measured: a time × sleep-group × PTSD-status interaction on SCR, p = .009, ηp² = 0.30. In likely
  PTSD, SCR to the threat signal fell after **late** (REM-rich) sleep relative to normal sleep, and
  both restricted groups with likely PTSD showed lower SCR at recall than normal sleep.
- Not measured: no threat-expectancy effect, no polysomnography, no stimulation of any kind — this is
  the boundary arm, a *phase* comparison rather than a cueing one. The authors flag that their own
  protective-looking restriction effect may be recovery-night rebound.
- Why it is worth a line in the map: item 21 asks which boundary conditions the two literatures have
  and have not measured on the same subjects. This is a phase manipulation in a PTSD sample with fear
  recall as the outcome — the shape the acoustic literature does not have — and its direction is the
  one the item predicted (late sleep, the REM-rich half, associated with better extinction recall),
  with no autonomic-and-phase-independent confirmation.

## Two screen defects the window exposed

1. **`tmr_cued` fires on "traumatic memory reactivation" and on ordinary English uses of "cued".**
   Three of four hits are false positives of that kind, and the one true hit is a different
   intervention from the arm's name. A future revision should require a reactivation-cue token pair
   (cue/tone/odor **during sleep**) rather than the string TMR.
2. **43110005** (*Brain Behav Immun*, "Sleep deprivation enhances fear memory via sexually dimorphic
   disruption of microglial synaptic phagocytosis") is counted **human primary** and not
   animal-subject. Its abstract reads "in female mice (on days 3, 7, 21) ... only a transient
   enhancement in males (on day 3 only)". The subject classifier missed it, so the base table's
   human/animal split is a screen with a known false-positive mode, not a count.

## What this file does not claim

The flags are a screen over abstracts. Nothing here is a reading of the 13 boundary papers beyond the
two quoted above. The base table keeps its own window and its own numbers; this addendum neither
merges into it nor corrects it. Merging is a separate, deliberate re-run once the boundary arm's
sampling is made stable (fetch-all, or a documented deterministic cap), and that is the next real
step for item 21 rather than another ten-week patch.
