# Lichen sclerosus — screened 2026-12-25: negative except LOXL2, already the subject of the 12-10 note; no new candidate offered

**Queue #10.** Condition: lichen sclerosus (forms searched: `lichen sclerosus`, `lichen sclerosus et
atrophicus`). Target list: `research/lichen-sclerosus-targets.json` — 53 candidate genes in nine
mechanism groups plus 3 null controls (written by the 2026-12-10 wake; until this run only 20 of the
56 rows had ever been counted, by the single-pair probe). This is the first complete screen of the
list.

**Verdict in one line: negative for every target except LOXL2.** 3 of 3 null controls scored
`unjoined`, and so did 1 of 53 real targets — **LOXL2**, the pair the 2026-12-10 note
(`research/2026-12-10-desi-the-unjoined-pair-in-lichen-sclerosus.md`) already took through a trial
pre-check (0 of 60 registered lichen sclerosus trials touches the lysyl-oxidase route). The screen
adds no second candidate.

## What was run

```
python3 scripts/disease_screen.py "lichen sclerosus" research/lichen-sclerosus-targets.json \
    --forms "lichen sclerosus,lichen sclerosus et atrophicus" \
    --out research/lichen-sclerosus-screen.json
```

56 rows (53 real targets + 3 null controls), 53 scored, **0 failed queries**, 0 rows with incomplete
spelling coverage, 275.9 s. Machine-readable result: `research/lichen-sclerosus-screen.json`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 6,308 |
| strict (title/abstract) | **3,229** |
| registered trials | 60 |
| disease forms searched | `lichen sclerosus` (3,229 strict), `lichen sclerosus et atrophicus` (652 strict) |
| density status | `meets_floor`, density queries complete: **True** |
| targets scored | 53 of 53, 0 failed |
| null controls | 3 of 3 scored `unjoined` (0/0) |
| fully unjoined (0/0) real targets | **1 of 53** (`LOXL2`) — 2% |
| joined in title/abstract | 22 of 53 |
| discussed only (any-field, no strict join) | 22 of 53 |
| incidental only (1–5 any-field) | 8 of 53 |
| ambiguous short-symbol joins to read | `LOX`, `TPO`, `TG`, `KIT`, `AR` |
| false gaps repaired by expanded names | `CCN2`, `POSTN`, `LOX`, `IL31`, `TPSAB1`, `VEGFA` |

## What the numbers say

- **The unjoined band is not saturated.** 3 of 3 null controls score `unjoined` (the band's noise
  rate), and 1 of 53 real targets does — 2%, far below vulvodynia's 35% (queue #8). At 3,229 strict
  papers the corpus is dense enough for a zero to carry information.
- **The single zero is LOXL2 again**, and no new work is claimed for it: the 12-10 note measured the
  pair (LOXL2: 0 co-mentions; TGFB1 22 and CCN2 41 as controls), read the 11 "lysyl oxidase" hits and
  found none about LOXL2, and ran the trial pre-check. That note remains the artefact for the pair.
- **The rest of the list is worked, not unstudied.** 22 targets already appear with lichen sclerosus
  in a title or abstract (e.g. `TP53` 84, `CDKN2A` 65, `KIT` 9, `VEGFA` 8, `AR` 3); 22 more appear
  only in any-field text (1–5 hits are incidental); 8 are 1–5 any-field only.
- **Short-symbol hits need reading before use**: `KIT` (9 strict), `TG` (3), `AR` (3), `TPO` (4) and
  `LOX` (1) are all 3 characters or fewer and were partially matched through expanded names
  (`c-kit`, `thyroglobulin`, `androgen receptor`, `thyroid peroxidase`); the JSON keeps every
  `strict_hits` list and the expanded-name counts beside the raw symbol count.
- **EFO caveat:** Open Targets resolved the query string to `lichen disease` (`MONDO_0006570`), a
  parent term, not to `lichen sclerosus`; the per-row `open_targets_score` is therefore for the
  broader disease and is not used in any count above.
- `density_status` `meets_floor` is a corpus threshold only: `candidates_certified` stays **false**.
  This is discovery, not validation.

**Queue outcome:** lichen sclerosus is now screened (queue #10). No new candidate comes from the
screen; LOXL2 remains a candidate only with the caveats of the 12-10 note (discovery, not
validation; untested in 60 registered trials).
