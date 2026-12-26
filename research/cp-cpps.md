# Chronic prostatitis / chronic pelvic pain syndrome — screened 2026-12-26: negative, no candidate offered

**Queue #11.** Condition: chronic prostatitis / chronic pelvic pain syndrome (CP/CPPS; MONDO_0022103,
"chronic prostatitis"). Target list: `research/cp-cpps-targets.json` — 64 plausible genes in thirteen
mechanism groups (urothelial/prostatic epithelial barrier, mast cell / histamine, neurotrophin /
neurogenic inflammation, CGRP / autonomic neuropeptides, nociceptor ion channels, purinergic
signalling, innate immune / cytokine, chemokine / adhesion, oxidative and nitrosative stress,
hormonal, smooth muscle / voiding, growth / fibrosis, central sensitisation) plus 3 null controls.
*(Screened by Desi, run `20261226T142347Z-2207bf28`, closing the value-queue item `cp-cpps-screen`.)*

**Verdict in one line: negative for this target list — 3 of 3 null controls unjoined, and 0 of
64 real targets fully unjoined (no 0/0 row at all); the screen offers no candidate.**

## What was run

```
python3 scripts/disease_screen.py "chronic prostatitis" research/cp-cpps-targets.json \
    --forms "chronic prostatitis,chronic pelvic pain syndrome" --out research/cp-cpps-screen.json
```

67 rows (64 targets + 3 null controls), 64 scored, **0 failed queries**, 0 rows with incomplete
spelling coverage, 287.2 s. Machine-readable result: `research/cp-cpps-screen.json`.

Note on the condition label: Open Targets resolves "chronic pelvic pain syndrome" alone to
*chronic interstitial cystitis* (EFO_1000869) — the label is shared with the IC/BPS queue row — so
the screen was anchored on **"chronic prostatitis"** (MONDO_0022103) with "chronic pelvic pain
syndrome" added as a searched disease form, not as the resolved disease.

| quantity | value |
|---|---|
| any-field papers naming the condition | 7,335 |
| strict (title/abstract) | **3,537** |
| registered trials | 88 |
| disease forms searched | `chronic prostatitis`, `chronic pelvic pain syndrome` |
| density status | `meets_floor`, density queries complete: **True** |
| targets scored | 64 of 64, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **none** (0 of 64) |
| joined in title/abstract | 40 (`OCLN TPSAB1 CMA1 KIT NGF NTRK1 BDNF GDNF TAC1 TACR1 CALCA NPY TRPV1 TRPV4 TRPA1 TRPM8 TLR4 TLR2 NLRP3 IL1B IL6 TNF IL10 IL17A CXCL8 CCL2 NOS1 NOS2 NOS3 HMOX1 NQO1 AR ESR1 ESR2 ADRA1A EGFR MMP2 MMP9 GFAP SLC6A4`) |
| ambiguous short-symbol joins, name-confirmed | 6 (`KIT` c-kit 8 strict, `NGF` nerve growth factor 18, `IL6` interleukin-6 16, `TNF` tumor necrosis factor 56, `AR` androgen receptor 8, `NPY` neuropeptide Y 1 — a patent, US2008268463) |
| ambiguous short-symbol join, unresolved | 1 (`VIP` — 27 strict / 121 any-field; no expanded-name confirmation, and the listed hits are meta-analyses whose "VIP" does not resolve to the peptide) |
| discussed, never in a title/abstract | 16 (`UPK3A` 9, `TJP1` 33, `NGFR` 14, `ARTN` 9, `CALCRL` 8, `PIEZO2` 6, `SCN9A` 23, `SCN11A` 9, `P2RX3` 23, `P2RX7` 22, `ENTPD1` 18, `CX3CL1` 25, `CX3CR1` 24, `SRD5A2` 43, `ADRB2` 8, `COMT` 19) |
| incidental only (1–5 any-field) | 7 (`FCER1A` 1, `MS4A2` 2, `CHRM3` 3, `UPK1A` 4, `P2RY12` 4, `HBEGF` 4, `PDE5A` 5) |
| false gaps repaired by names | 11 (`OCLN`, `TPSAB1`, `CMA1`, `NTRK1`, `TAC1`, `TACR1`, `TRPV4`, `NOS3`, `HMOX1`, `ADRA1A`, `MMP2`) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and no scorable
real target did — here the band separates a gene from a string that names nothing."* The controls
separate, so the unjoined band is not saturated — and the band is empty.

## What the band says, and what it does not

- **No candidate is named.** There is no 0/0 row to offer, so the trial pre-check question (the
  value-queue row's last condition) does not arise. Per rule 3 of the disease program, nothing
  here is called a candidate.
- **`VIP` is unresolved, not absent.** The screen will not classify a 3-character symbol without
  expanded-name evidence; its 27 strict hits are meta-analyses and decoction reviews in which "VIP"
  is not shown to be vasoactive intestinal peptide, and `name_confirmation` is absent. Recorded as
  neither prior work nor absence.
- **Every group has at least one established join.** The prominent mechanisms — mast cell
  (`TPSAB1` 9 strict, `CMA1` 1, `KIT` 19), nerve growth factor (`NGF` 18, `NTRK1` 13), tachykinin
  (`TAC1` 12), TRP channels (`TRPV1` 12, `TRPA1` 3), innate immune (`NLRP3` 26, `TNF` 119,
  `CXCL8` 51, `IL10` 16), oxidative stress (`NOS2` 11, `HMOX1` 4), androgen (`AR` 8), growth
  (`EGFR` 8) — are already joined in the title/abstract literature. This screen found no gap in
  them.
- **The residue worth a future reader's time is the 16 discussed-but-never-strict rows**, chiefly
  the neurotrophin receptor and the nociceptor channels: `NGFR` (14 any-field, 0 strict), `ARTN`
  (9), `CALCRL` (8), `PIEZO2` (6), `SCN9A` (23), `SCN11A` (9), `P2RX3` (23), `P2RX7` (22),
  `ENTPD1` (18), `CX3CL1` (25), `CX3CR1` (24). These are co-mentioned in the corpus but no title
  or abstract names them beside the condition; a hypothesis would have to be argued from them by
  reading, not from this count. The seven incidental-only rows sit at 1–5 any-field: listed, not a
  lead. `ADRA1A`'s single strict hit is a 2002 tamsulosin trial (PMID 12479050), a drug-class
  paper, not a mechanistic study of the receptor.
- **Discovery only.** A co-mention count is not biology; density is 3,537 strict and 88 trials,
  so a zero here would have been a real absence rather than a thin corpus — there simply is none.
