# Interstitial cystitis / bladder pain syndrome — screened 2026-12-26: negative, no candidate offered

**Queue #13.** Condition: interstitial cystitis / bladder pain syndrome (IC/BPS; EFO_1000869,
"chronic interstitial cystitis"). Target list: `research/ic-bladder-pain-targets.json` — 53
plausible genes in ten mechanism groups (urothelial barrier, GAG layer / hyaluronan, mast cell,
neurogenic inflammation / tachykinin, nociceptor ion channels, purinergic signalling, innate
immune / cytokine, urothelial growth and repair, oxidative and nitrosative stress, hormonal)
plus 3 null controls. *(Screened by Desi, run `20261226T053640Z-07558510`, closing the
value-queue item `ic-bladder-pain-screen`.)*

**Verdict in one line: negative for this target list — 3 of 3 null controls unjoined, and 0 of
53 real targets fully unjoined (no 0/0 row at all); the screen offers no candidate.**

## What was run

```
python3 scripts/disease_screen.py "interstitial cystitis" research/ic-bladder-pain-targets.json \
    --forms "interstitial cystitis,bladder pain syndrome" --out research/ic-bladder-pain-screen.json
```

56 rows (53 targets + 3 null controls), 53 scored, **0 failed queries**, 0 rows with incomplete
spelling coverage, 392.3 s. Machine-readable result: `research/ic-bladder-pain-screen.json`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 10,344 |
| strict (title/abstract) | **4,831** |
| registered trials | 248 |
| disease forms searched | `interstitial cystitis`, `bladder pain syndrome` |
| density status | `meets_floor`, density queries complete: **True** |
| targets scored | 53 of 53, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **none** (0 of 53) |
| joined in title/abstract | 42 (`UPK3A UPK2 OCLN TJP1 CLDN1 CD44 HAS3 HPSE KIT TPSAB1 CMA1 TAC1 TACR1 CALCA NGF NGFR NTRK1 TRPV1 TRPV4 PIEZO1 PIEZO2 SCN9A SCN10A P2RX3 P2RX7 P2RY12 TLR4 IL1B IL6 TNF NLRP3 CXCL8 IL10 HBEGF EGFR FGF7 NOS1 NOS2 HMOX1 NQO1 ESR1 ESR2`) |
| ambiguous short-symbol joins, unresolved | 1 (`AR`) — 4 strict / 410 any-field |
| ambiguous short-symbol joins, name-confirmed | 4 (`KIT`, `NGF`, `IL6`, `TNF`) — strict joins reproduced under the literature's own names (`c-kit` 7, `nerve growth factor` 97, `interleukin-6` 39, `tumor necrosis factor` 71) |
| discussed, never in a title/abstract | 6 (`UPK1A` 39, `HAS2` 20, `CALCRL` 15, `SCN11A` 38, `ENTPD1` 56, `P2RX2` 62) |
| incidental only (2–5 any-field) | 4 (`FCER1A` 2, `HS6ST1` 3, `MS4A2` 3, `TPSB2` 5) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and no scorable
real target did — here the band separates a gene from a string that names nothing."* The controls
separate, so the unjoined band is not saturated — but there is nothing in it: every one of the 53
targets is co-mentioned with the condition somewhere (lowest any-field count 2, `FCER1A`).

## What the band says, and what it does not

- **No candidate is named.** There is no 0/0 row to offer, so the trial pre-check question (the
  value-queue row's last condition) does not arise. Per rule 3 of the disease program, nothing
  here is called a candidate.
- **`AR` is unresolved, and its strict hits read as adrenoceptor, not androgen receptor.** The
  screen refuses to classify the 3-character symbol without expanded-name evidence: of its four
  title/abstract hits, `name_confirmation` is absent (the plain-symbol maximum outran the name
  query), and the listed documents are `Norepinephrine content and adrenoceptor function in the
  bladder of cats with feline interstitial cystitis` (PMID 11912452), an autonomic-dysregulation
  urothelium paper (PMID 30575113) and a ginseng network-pharmacology paper (PMID 35856363) —
  `AR` as adrenoceptor, not androgen receptor. Recorded as neither prior work nor absence.
- **The ten rows with no title/abstract join (six discussed, four incidental-only) are the only
  residue worth a future reader's time.**
  `UPK1A`, `HAS2` and `CALCRL` are the ones with a mechanism story (uroplakin, hyaluronan
  synthase, CGRP receptor) and 15–39 any-field documents but no title or abstract naming them
  beside the condition; `SCN11A`, `ENTPD1` and `P2RX2` are the same shape from the ion-channel
  and purinergic groups. The four incidental-only rows (`FCER1A`, `HS6ST1`, `MS4A2`, `TPSB2`) sit
  at 2–5 any-field: listed, not a lead.
- **Thirteen rows were false gaps a symbol-only query would have created** (`OCLN`, `CLDN1`,
  `CMA1`, `TAC1`, `TACR1`, `CALCA`, `NGFR`, `NTRK1`, `SCN10A`, `P2RX7`, `P2RY12`, `FGF7`,
  `NOS1`): they are joined once the literature's own names are searched (e.g. `substance P` 65
  strict, `CGRP` 19, `chymase` 8).
- **Discovery only.** A co-mention count is not biology; the literature is dense (4,831 strict,
  248 trials), and the prominent mechanisms — mast cell (`TPSAB1` 1, `CMA1` 8, `KIT` 34), nerve
  growth factor (`NGF` 97), cytokine (`TNF` 133, `IL6` 39, `CXCL8` 50), urothelial barrier
  (`UPK3A` 9, `OCLN` 8, `TJP1` 9), hyaluronan (`CD44` 3, `HAS3` 1, `HPSE` 4) — are already
  joined. This screen found no gap in them.
