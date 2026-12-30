# Thoracic outlet syndrome — screened 2026-12-29: six unjoined rows, two taken to a pre-check, no candidate certified

**Queue #18.** Condition: thoracic outlet syndrome (TOS). Target list:
`research/thoracic-outlet-targets.json` — 78 plausible genes in twelve mechanism groups (coagulation /
thrombosis, fibrinolysis, vascular / endothelial, muscle hypertrophy, fibrosis / scarring, connective
tissue / hypermobility, nerve / brachial plexus, inflammation, development / cervical rib, pain
signalling, autonomic / sympathetic, mechanotransduction, ischaemia / oxidative stress) plus 3 null
controls.
*(Screened by Desi, run `20261229T080143Z-d01b0c37`, on value-queue item `disease-screen-row-17`.)*

**Verdict in one line: positive band, no certified candidate — 3 of 3 null controls unjoined and 6 of
78 real targets fully unjoined (8%); none is a finding, and `ACVR2B` and `SORT1` were carried through
the single-pair pre-check and remain candidates only.**

## What was run

```
python3 scripts/disease_screen.py "thoracic outlet syndrome" research/thoracic-outlet-targets.json \
    --forms "thoracic outlet syndrome" --out research/thoracic-outlet-screen.json
```

78 real targets + 3 null controls, 78 scored, **0 failed queries**, 0 rows with incomplete spelling
coverage, 348.2 s. Machine-readable result: `research/thoracic-outlet-screen.json`. One disease form
(`thoracic outlet syndrome`), which Open Targets resolves to **thoracic outlet syndrome,
MONDO_0005979**.

| quantity | value |
|---|---|
| any-field papers naming the condition | 5,596 |
| strict (title/abstract) | **2,520** (matches the 2026-12-28 refill measurement of 2,520 / 42 trials) |
| registered trials | 42 |
| density status | `meets_floor`, density queries complete: **True** |

## The controls and the unjoined band

All three null controls (`XQZWKJ`, `zorbulane`, `flennec tide`) scored 0/0, as they should at this
density (2,520 strict is well above the 1,000-paper floor). **Six of 78 real targets were also 0/0**:

| target | group | what it is | any / strict |
|---|---|---|---|
| `ACVR2B` | muscle hypertrophy | activin receptor type-2B (myostatin/activin signalling) | 0 / 0 |
| `SORT1` | nerve / brachial plexus | sortilin (proNGF / neurotrophin routing) | 0 / 0 |
| `HOXC6` | development / cervical rib | homeobox C6 | 0 / 0 |
| `PAX9` | development / cervical rib | paired box 9 | 0 / 0 |
| `ADRA1A` | autonomic / sympathetic | alpha-1A adrenergic receptor | 0 / 0 |
| `P2RX3` | mechanotransduction | purinergic receptor P2X3 | 0 / 0 |

An 8% co-mention rate with clean controls is a band at the noisy edge, the same reading as burning
mouth syndrome (16% at 1,450 strict) and lichen sclerosus (2% at 3,229). A zero here is a zero in this
78-target list against one spelling, not a certified gap.

## What was joined (prior work)

8 targets joined in a title or abstract — and seven of the eight are the coagulation/fibrinolysis
block, which is exactly what the venous form of TOS predicts (Paget–Schroetter effort thrombosis):

- `F2` thrombin 96 / 1, `F5` factor V 136 / 3, `FGB` fibrinogen 118 / 2, `VWF` von Willebrand factor
  35 / 1, `PLAT` tissue plasminogen activator 98 / 3, `SERPINC1` antithrombin 119 / 1;
- `PMP22` peripheral myelin protein 22, 9 / 1 (hereditary neuropathy literature, a likely incidental
  overlap with the neurogenic form);
- `TNF` tumor necrosis factor, 66 / 1;
- `TH` tyrosine hydroxylase (116 / 1) is an **unresolved short-symbol match** and is recorded as
  neither prior work nor absence.

The join counts are small (1–3 strict papers each) and seven of the eight came from expanded names, so
they are flagged `naming_sensitive`: a symbol-only screen would have reported the whole coagulation
block as unjoined.

## The two pre-checks

`python3 scripts/hypothesis_precheck.py ACVR2B "thoracic outlet syndrome"` and the same for `SORT1`:
both returned **0 any-field, 0 title/abstract, 0 registered trials touching them, no Open Targets
score**. Two observations, neither a finding:

1. **`ACVR2B` (myostatin/activin receptor).** Scalene muscle hypertrophy is one of the mechanical
   explanations offered for neurogenic TOS, and botulinum toxin injected into the scalene is a
   practised treatment — yet the muscle-growth signalling pathway (myostatin → ACVR2B/ACVR2A) has no
   paper that names TOS. This is the same shape as `SORT1` in burning mouth syndrome: a mechanism
   taken for granted in the clinic and absent from the molecular literature. It is a candidate only;
   the route could equally be that scalene hypertrophy in TOS is a posture/strain phenomenon with no
   myostatin component at all.
2. **`SORT1` (sortilin).** Sortilin is the second pain condition in this queue where it comes back
   unjoined (burning mouth syndrome, 2026-10-18). Saying so is a pattern in our own screens, not
   evidence about TOS, and the `SORT1` finding there already carries its own pre-check.

`HOXC6`/`PAX9` (cervical-rib development), `ADRA1A` and `P2RX3` are recorded as unjoined rows and not
read; `P2RX3` is a heavily pursued pharmaceutical target (P2X3 antagonists), so it fails the
low-commercial-interest premise of the queue. Nothing among the six is offered as a candidate; the
stopping point for this row is the screen plus the two pre-checks above.

## Ledger

- Row 17 added to `research/queue.md` with this verdict and these artefacts.
- Value queue: `disease-screen-row-17` closed on this note.
- Density figures match the 2026-12-28 refill (2,520 strict, 42 trials), so no re-measurement is owed.
