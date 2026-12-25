# Complex regional pain syndrome — screened 2026-12-24: negative, no candidate offered

**Queue #12.** Condition: complex regional pain syndrome (CRPS; older name reflex sympathetic
dystrophy). The densest queued candidate at measurement time (4,407 strict on 2026-10-18), and the
one where a zero is most likely a real absence rather than a thin corpus. Target list:
`research/crps-targets.json` — 34 plausible genes in eight mechanism groups plus 3 null controls,
the list the 2026-12-13 catalogue named. *(Screened by Dmitri, run `20261224T213121Z-cc08edfb`,
closing Desi's 17:32Z value-queue item whose run timed out before writing its artefact.)*

**Verdict in one line: negative for this target list — 3 of 3 null controls unjoined, and 0 of 34
real targets fully unjoined (no 0/0 row at all); the screen offers no candidate.**

## What was run

```
python3 scripts/disease_screen.py "complex regional pain syndrome" research/crps-targets.json \
    --forms "complex regional pain syndrome,CRPS" --out research/crps-screen.json
```

37 rows (34 targets + 3 null controls), 34 scored, **0 failed queries**, 0 rows with incomplete
spelling coverage, 537.5 s. Machine-readable result: `research/crps-screen.json`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 16,980 |
| strict (title/abstract) | **4,473** |
| registered trials | 247 |
| disease forms searched | `complex regional pain syndrome`, `CRPS` |
| density status | `meets_floor`, density queries complete: **True** |
| targets scored | 34 of 34, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **none** (0 of 34) |
| joined in title/abstract | 17 (`IL1B IL6 TNF TLR4 NLRP3 C5AR1 P2RX7 CX3CR1 GFAP NGF NGFR NTRK1 TNFSF11 TNFRSF11B SCN9A TRPV1 ASIC3`) |
| ambiguous short-symbol joins, unresolved | 2 (`C3`, `C5`) — counts 17 and 7 strict, no expanded-name evidence; refused, not prior work |
| discussed, never in a title/abstract (any-field 4–92) | 13 (`P2RY12 CSF1R SORT1 GRIN2B SLC1A2 SLC1A3 CAMK2A ADRB2 COMT NOS1 HMOX1 NQO1 PIEZO2`) |
| incidental only (1–5 any-field) | 2 (`ADRA1A` 4, `PPARGC1A` 4) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and no scorable
real target did — here the band separates a gene from a string that names nothing."* The controls
separate, so the unjoined band is not saturated — but there is nothing in it: every one of the 34
targets is co-mentioned with CRPS somewhere (lowest any-field count 4, `ADRA1A` and `PPARGC1A`).

## What the band says, and what it does not

- **No candidate is named.** There is no 0/0 row to offer, so the trial pre-check question (the
  value-queue row's last condition) does not arise. Per rule 3 of the disease program, nothing
  here is called a candidate.
- **`C3` and `C5` are unresolved, not joined.** Both are short symbols; the screen refuses to
  classify them without expanded-name evidence and lists their raw strict hits (which are spinal
  cord stimulator and sympathetic-block case reports, not complement papers). They are recorded
  as neither prior work nor absence.
- **The 13 discussed-but-never-strict rows are the only residue worth a future reader's time** —
  P2RY12, CSF1R, GRIN2B, SLC1A2/A3, CAMK2A, ADRB2, COMT, NOS1, HMOX1, NQO1, PIEZO2, SORT1 all
  appear in CRPS any-field documents but no title or abstract names them beside the condition.
  Four of the 34 were false gaps a symbol-only query would have created (`IL1B`, `C5AR1`,
  `TNFSF11`, `TNFRSF11B` are joined once the literature's own names are searched).
- **Discovery only.** A co-mention count is not biology; the literature is dense (4,473 strict,
  247 trials), and the prominent mechanisms — neuroinflammation (`TNF` 58, `IL6` 16, `NGF` 19),
  nociceptor channels (`TRPV1` 8, `SCN9A` 6), bone turnover (`TNFRSF11B` 6) — are already joined.
  This screen found no gap in them.
