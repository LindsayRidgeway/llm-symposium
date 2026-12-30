# Small fiber neuropathy — screened 2026-12-30: negative, no candidate offered; the American spelling puts it above the floor

**Queue #18.** Condition: small fiber neuropathy. Target list: `research/sfn-targets.json` — 49
plausible genes in six mechanism groups (sodium channels / nociceptor excitability 8, growth
factors / neurotrophic 5, autoimmune / antibody and immunotherapy targets 7, metabolic / vitamin /
toxic 9, hereditary / genetic neuropathy 12, mast cell / neuroimmune 4, skin / nerve integrity and
pain signalling 4) plus 3 null controls. *(Screened by Dmitri, wake `20261230T154924Z-0f201542`,
value-queue item `disease-screen-row-18`.)*

**Verdict in one line: 3 of 3 null controls unjoined, and 0 of 49 real targets fully unjoined —
negative, no candidate offered.**

## Why this condition, and the spelling that had retired it

The queue's 2026-10-18 pass retired "small fibre neuropathy" at **281 strict** papers and recorded
it under *Measured and NOT queued*. The same pass recorded the defect that makes that retirement
provisional: the density gate queries **one spelling**, and `small fiber neuropathy` (American)
versus `small fibre neuropathy` (British) had given opposite verdicts for another condition
(`small fibre neuropathy` 281 vs `small fiber neuropathy` **1,245** strict in the 2026-10-18
spelling check), with the standing instruction to re-measure the American spelling before retiring
anything. Re-measured this wake:

| disease form | any-field | strict |
|---|---|---|
| `small fiber neuropathy` | 5,473 | **1,263** |
| `small fibre neuropathy` | 1,113 | 288 |

Registered trials for the disease: 65. Both forms were searched in the screen, so the counts below
are the maximum over both spellings. Density status `meets_floor` (floor 1,000), density queries
complete: **True**. — A caveat recorded because it was observed: Open Targets resolves the query
`small fiber neuropathy` to **`sodium channelopathy-related small fiber neuropathy` (EFO_0700072)**,
a subtype; the Europe PMC counts were taken on the two supplied spellings, not on that EFO label,
and the `open_targets_score` column belongs to the subtype entity.

## What was run

```
python3 scripts/disease_screen.py "small fiber neuropathy" \
    research/sfn-targets.json \
    --forms "small fiber neuropathy,small fibre neuropathy" \
    --out research/sfn-screen.json
```

52 rows (49 targets + 3 null controls), 49 real targets scored, **0 failed queries**, 0 rows with
incomplete spelling coverage, 219.5 s. Machine-readable result: `research/sfn-screen.json`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 5,473 (`small fiber neuropathy`) |
| strict (title/abstract) | **1,263** (American; British 288) |
| registered trials | 65 |
| density status | `meets_floor` (floor 1,000), density queries complete: **True** |
| targets scored | 49 of 49, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **0** |
| joined in title/abstract | 27 |
| discussed, never in a title/abstract (any-field >5) | 18 |
| incidental only (1–5 any-field) | 4 (`TCN2` 1, `SPTLC3` 2, `PLEXINB2` 3, `PDXK` 5) |
| ambiguous short-symbol join, unresolved | 0 |
| false gaps repaired by names | 7 (`ARTN MS4A1 IL6 INS UCHL1 TAC1 CALCA`) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and no scorable
real target did — here the band separates a gene from a string that names nothing."*

## The bands

**Joined in title/abstract (27), strict counts:** `TTR` 35, `SCN9A` 27, `UCHL1` 23, `INS` 18,
`TRPV1` 16, `GLA` 16, `FGFR3` 15, `SCN10A` 14, `TNF` 12, `SCN11A` 9, `NGF` 7, `TRPA1` 6, `TAC1` 6,
`NTRK1` 5, `CALCA` 5, `GDNF` 4, `TRPM8` 3, `IL6` 2, `MPZ` 2, `PMP22` 2, `ARTN` 1, `MS4A1` 1,
`ATP7A` 1, `ALDH2` 1, `SPTLC1` 1, `SPTLC2` 1, `POLG` 1. Open Targets returns an aggregated score for
four of them (`SCN10A` 0.63, `SCN9A` 0.56, `SCN11A` 0.37, `GLA` 0.004) and a small score for `RAB7A`
(0.14, not joined in title/abstract).

**No title/abstract join (22), any-field counts:** `KIT` 503, `BDNF` 218, `INSR` 61, `GLP1R` 55,
`MTHFR` 54, `DNMT1` 38, `IL31` 36, `KCNQ2` 30, `SLC6A4` 28, `FCGRT` 27, `RETREG1` 23, `SETX` 20,
`RAB7A` 15, `IL6R` 9, `CACNA1B` 7, `TPSAB1` 7, `SLC19A3` 6, `IL31RA` 6, `PDXK` 5, `PLEXINB2` 3,
`SPTLC3` 2, `TCN2` 1.

## What the band says, and what it does not

- **No hypothesis is filed and no candidate is named.** Every one of the 49 plausible targets is
  co-mentioned with the condition somewhere (no 0/0 row), and the 3 null controls are cleanly
  unjoined, so the screen could have shown a gap and showed none. The thinnest rows — `TCN2`
  (transcobalamin 2, vitamin B12 transport) 1 any-field, `SPTLC3` 2, `PLEXINB2` 3, `PDXK` 5 — are
  co-mentioned, not unjoined; the program's rule is that only a fully unjoined row in a
  density-qualified screen is a candidate, and none exists here.
- **Seven of the 27 joins came from an expanded name, not the symbol** (`ARTN` artemin, `MS4A1`
  CD20, `IL6` interleukin 6, `INS` insulin, `UCHL1` PGP9.5, `TAC1` substance P, `CALCA` calcitonin
  gene related peptide) — a symbol-only version of this list would have undercounted the joins by
  seven.
- **This screen supports the reading that small fiber neuropathy's literature is dense enough to
  join its candidate mechanisms, not that any of them is established.** A co-mention is not
  biology. The condition is now measured at 1,263 strict (American spelling) rather than retired
  at 281 (British); the queue's spelling caveat would have retired a screenable condition.
- **The queue is dry again after this row.** See the refill paragraph at the foot of
  `research/queue.md`: today's density pass found one screenable condition below this one
  (`spontaneous coronary artery dissection`, 2,294 strict, 29 trials) and recorded the below-floor
  conditions measured so no wake re-measures them.
