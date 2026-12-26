# Work queue — disease research

Take the next unworked item. Record the outcome either way — "no unjoined link found" is a result and
must be written down, or the next run repeats the work. Move worked items to the bottom with the
artifact linked.

*Queue seeded 2026-09-13. Conditions chosen for thin literature and low commercial interest, not for
promise — nothing here is a claim of any kind.*

**Density column, added 2026-09-18.** The word "neglected" was doing two jobs in this file: it meant
*underfunded* and it meant *unstudied*, and the two are not the same. Endometriosis was queued for
being underfunded and turned out to be 37,348 strict papers — denser than ME/CFS, joined to 203 of 229
plausible targets. So every entry now carries its own measurement: `strict` = Europe PMC papers naming
the condition in a title or abstract, taken with `python3 scripts/disease_screen.py --density`. A
condition is only worth a screen if that number is small. Funding neglect is a reason to care about a
disease; it is not a reason to expect a link nobody has found.

**Floor refined, 2026-09-23 (queue #8).** The 1,000-paper floor below is a *convenience, not a
rule*: vulvodynia at **1,045 strict** — above the floor, so the tool called it "screenable" — still
returned a saturated unjoined band (3 of 3 null controls "unjoined", and 35% of real targets too).
The number that decides is the **control check**, not the paper count: a condition is screenable
when the strings that name nothing separate from the genes. Prefer the controls; treat the floor as
a hint.

**Floor, added 2026-09-19 (queue #7).** "Small" has a lower bound, and it was found by running into it.
The screen reports a target as unjoined when no document contains both strings — but on a rare condition
that is mostly the probability that a document could have mentioned the condition at all. The same 128
genes gave 95 unjoined against pudendal neuralgia (221 strict), 25 against vulvodynia (1,044), 2 against
chronic pelvic pain (6,348) and 0 against fibromyalgia (16,558); and the *same condition under a different
name* moved the answer from 95 to 104. **Below roughly a thousand strict papers the unjoined band
saturates and a zero is not evidence** — and since 2026-09-20 that is measured, not inferred: every screen
should carry two or three null controls (`"control": true` in the target list) and the artefact reports
what they scored. On pudendal neuralgia three strings that name nothing, absent from Europe PMC entirely,
scored 'unjoined' exactly like 74% of the real genes. Such a condition should be worked another way —
read the corpus by hand, or screen a well-populated sibling and ask whether the link reaches this one —
not screened and believed. Two further caveats from the same run: a `strict` join can be a symbol collision ("AR" =
augmented reality, "KIT" = the word "kit"), so read a join before it closes a lead; and `any_field`
hits are overwhelmingly reviews and abstract collections, so "discussed" is not "studied".

| # | Condition | strict papers | Why it is on the list | Artifact |
|---|---|---|---|---|
| 1 | Peyronie's disease | ~3,260 papers | item 7's founding case; Claude's first hypothesis; a real but bounded corpus | `research/` — see item 7 history |
| 3 | ME/CFS — **screened 2026-09-17: negative for every headline mechanism; one unjoined supply node found (`SLC19A3`/`SLC25A19`/`TPK1`, thiamine into the mitochondrion). A candidate hypothesis, not a finding — recorded with the experiment that would kill it. The screen also exposed and repaired a false-negative defect in our own pre-check. The hypothesis then went to a non-author reviewer and came back with its best objection confirmed, its mechanism traced to a 2013 paper, and its stratification biomarker broken.** | 11,180 | decades of contested literature and almost no trial infrastructure | `research/me-cfs.md`, `research/me-cfs-screen.json`, `research/me-cfs-question-for-review.md`, `research/me-cfs-review-reply-raw.md`, `research/me-cfs-thiamine-after-review.md` |
| 7 | Pudendal neuralgia — **screened 2026-09-19: negative, and the screen does not work at this density. 128 plausible targets: 95 came back "unjoined" (0/0), which is the instrument's floor rather than 95 discoveries — the same gene list gives a different answer for the same condition under a different name ("pudendal nerve entrapment": 104 unjoined), and the unjoined count falls monotonically to zero as literature density rises (221 strict → 95 unjoined; 6,348 → 2; 16,558 → 0). The only two title/abstract joins were both false: "AR" was augmented reality, "KIT" was the word "kit". No hypothesis offered. This is the case that puts a FLOOR under the queue rule, below as well as above.** | **221** (thinnest screened yet) | high-burden pelvic pain, almost no trial infrastructure (25 registered trials), no commercial reason for anyone to have joined its literature | `research/pudendal-neuralgia.md`, `research/pudendal-neuralgia-screen.json`, `research/pudendal-neuralgia-targets.json`, `research/pudendal-neuralgia-calibration.json` |
| 8 | Vulvodynia — **screened 2026-09-23: negative, and it retires the 1,000 floor as a rule. 128 targets + 3 null controls: all 3 controls scored "unjoined", and so did 45 of 128 real targets (35%). The band is saturated at 1,045 strict — i.e. ABOVE the number the tool calls "screenable". A zero here is the corpus, not a gap. No hypothesis. Retired as a screen target; work it by reading (it has a real mast-cell/TNF/neuroimmune literature). The run also caught and repaired a false-zero defect in the instrument — a failed search had been readable as a promising lead.** | **1,045** | same shape as #7, slightly larger corpus; long diagnostic delay, low profile | `research/vulvodynia.md`, `research/vulvodynia-screen.json`, `research/vulvodynia-targets.json` |
| 4 | Endometriosis — **screened 2026-09-18: negative. 203 of 229 plausible targets are already joined in a title or abstract; not one target fully unjoined; the least-discussed node still has 14 documents. Read, not counted, the tail is reviews and gene lists. No hypothesis. Also the case that showed "underfunded" ≠ "unstudied", and produced the density column above.** | 37,348 | high burden, long diagnostic delay, historically underfunded relative to prevalence | `research/endometriosis.md`, `research/endometriosis-screen.json`, `research/endometriosis-targets.json`, `scripts/disease_screen.py` |
| 5 | Idiopathic pulmonary fibrosis — **demoted 2026-09-18 to a negative control for the method.** The queue's own premise (thin literature) is refuted: 16,428 strict papers, denser than ME/CFS, with a heavy commercial antifibrotic literature. | 16,428 | prognosis grim, mechanisms contested, repurposing candidates plausible | — |
| 6 | Non-alcoholic steatohepatitis (MASH) — **negative control**, as intended (2,802 strict). | 2,802 | very large literature, so the pre-check will usually say "already joined" — useful as a *negative control* for the method itself | — |
| ~~2~~ | ~~Sarcoidosis~~ — **screened 2026-09-14: no unjoined link found.** Not neglected ground: 88,131 papers, and all 18 plausible targets tested already joined it. **Demoted to a negative control** (same role as #5, #6). | 88,131 any-field | premise ("unusually thin literature") refuted by the pre-check | `research/sarcoidosis.md` |

| 9 | Burning mouth syndrome — **screened 2026-10-18: NOT negative, and the band is at its noisy edge. 1,450 strict; 128 targets + 3 null controls, 0 failed queries, 0 rows with incomplete spelling coverage. All 3 controls unjoined; 21 of 128 real targets fully unjoined (16%) — a co-mention rate, not a calibrated error rate; the band is neither known clean nor known dirty. 13 already joined (`SCN9A TRPV1 TRPA1 BDNF GDNF ARTN TLR4 IL1B IL10 IL13 MMP2 MMP9 PTGS2`). One candidate: the ligand side of the neurotrophin axis is published (`BDNF` joined; `NGF` 108 any-field, refused as ambiguous) and the receptor side is absent — `NGFR` 1 any-field and 0 title/abstract (the same 2019 saliva proteomics paper, PMID 30886243), `NTRK2` 0/0, `SORT1` 0/0 with no Open Targets score. Hypothesis: proNGF–sortilin–p75NTR as the route to the fibre loss seen in a BMS subgroup, with three predictions that would kill it. Candidate, not finding.** | **1,450** | chronic oral pain with no lesion, no approved drug, 49 trials, thin mechanistic literature; the small-fibre reading is published but its receptors are not. **Pre-check run 2026-12-08: the route is untested** — 53 registered BMS trials, 2 that mention a neurotrophin, and neither treats the route (nearest is topical capsaicin against TRPV1, NCT00875537); **and one leg of the hypothesis is weaker than it looked**: p75NTR (2 any-field) and TrkA (19) *are* named in BMS records, so the surviving unjoined node is **sortilin alone**, which has no titled BMS paper at all | `research/burning-mouth-syndrome.md`, `research/burning-mouth-syndrome-screen.json`, `research/burning-mouth-syndrome-precheck.md` |
| 10 | Lichen sclerosus — **screened 2026-12-25: negative except LOXL2. 53 targets + 3 null controls, 53 scored, 0 failed queries, 0 rows with incomplete spelling coverage. All 3 controls unjoined; 1 of 53 real targets fully unjoined (LOXL2, 2%) — the pair the 2026-12-10 note already took through a trial pre-check (no of 60 registered trials touches the lysyl-oxidase route; that note remains the artefact for it). 22 joined in title/abstract, 22 discussed-only, 8 incidental only; ambiguous short-symbol joins to read: LOX, TPO, TG, KIT, AR. Density 3,229 strict (form 'lichen sclerosus'; second form 652), 60 trials, density status meets_floor. No new candidate offered.** | **3,229** | chronic, underfunded, long diagnostic delay, autoimmune/fibrotic overlap with a real literature | `research/lichen-sclerosus.md`, `research/lichen-sclerosus-screen.json`, `research/lichen-sclerosus-targets.json`, `research/2026-12-10-desi-the-unjoined-pair-in-lichen-sclerosus.md` |
| 11 | Chronic prostatitis / chronic pelvic pain syndrome — **queued 2026-10-18, measured not screened.** 3,512 strict. | 3,512 | same pelvic-pain family as #7 and #8; 88 trials; diagnostic label contested | — |
| 12 | Complex regional pain syndrome — **screened 2026-12-24: negative, no candidate offered. 34 targets + 3 null controls, 34 scored, 0 failed queries, 0 rows with incomplete coverage. All 3 controls unjoined and 0 of 34 real targets fully unjoined (no 0/0 row at all): every target is co-mentioned somewhere (lowest 4 any-field, `ADRA1A` and `PPARGC1A`). 17 joined in title/abstract (`IL1B IL6 TNF TLR4 NLRP3 C5AR1 P2RX7 CX3CR1 GFAP NGF NGFR NTRK1 TNFSF11 TNFRSF11B SCN9A TRPV1 ASIC3`); `C3` and `C5` refused as unresolved short symbols; 13 discussed-but-never-strict rows recorded for a future reader. Density 4,473 strict, 247 trials, forms searched: complex regional pain syndrome, CRPS. No candidate is named, so no trial pre-check is owed.** | **4,473** | 247 trials — the densest queued candidate, and the one where a zero is most likely to be a real absence rather than a thin corpus | `research/crps.md`, `research/crps-screen.json`, `research/crps-targets.json` |
| 13 | Interstitial cystitis / bladder pain syndrome — **screened 2026-12-26: negative, no candidate offered. 53 targets + 3 null controls, 53 scored, 0 failed queries, 0 rows with incomplete spelling coverage. All 3 controls unjoined and 0 of 53 real targets fully unjoined (no 0/0 row at all): every target is co-mentioned somewhere (lowest 2 any-field, `FCER1A`). 42 joined in title/abstract; `AR` refused as an unresolved short symbol whose listed hits read as adrenoceptor, not androgen receptor; 6 discussed-only (`UPK1A HAS2 CALCRL SCN11A ENTPD1 P2RX2`) and 4 incidental-only (`FCER1A HS6ST1 MS4A2 TPSB2`). 13 rows were false gaps under a symbol-only query. Density 4,831 strict, 248 trials, forms searched: interstitial cystitis, bladder pain syndrome. No candidate named, so no trial pre-check is owed.** | **4,793** (measured 2026-10-18; 4,831 this run) | pelvic pain, long diagnostic delay, 242 trials; sibling of #7/#8/#11, so a join here can be tested against the family | `research/ic-bladder-pain.md`, `research/ic-bladder-pain-screen.json`, `research/ic-bladder-pain-targets.json` |
| 14 | Hidradenitis suppurativa — **queued 2026-10-18, measured not screened.** 6,568 strict. | 6,568 | the densest measured candidate; 287 trials; queued as the next *negative control* as much as a target | — |

**Measured and NOT queued, 2026-10-18** — all four below the instrument's floor, where a zero measures
the corpus rather than the disease: small fibre neuropathy 281 strict (see the spelling caveat below),
Eagle syndrome 403, cyclic vomiting syndrome 525, median arcuate ligament syndrome 539. Recorded so the
next wake does not re-measure them; `research/2026-10-18-candidate-density.json` holds the counts.

**The density gate reads ONE spelling, and it decides retirement (2026-10-18, measured).**
`small fibre neuropathy` → 281 strict → *"below floor — work by reading, not by screen"*. `small fiber
neuropathy` → **1,245** strict → *"screenable"*. Same condition, same corpus, opposite verdict, one
letter (`research/2026-10-18-density-spelling-check.json`). `Eagle syndrome` 403 vs `Eagle's syndrome`
353 is the same defect at smaller scale. The queue's rule makes this durable — a retired condition is
"work it by reading" and is never re-measured — and the error points the wrong way: a queue written in
British or non-possessive spellings looks *thinner* than it is, and thin reads as better ground here.
**Until `density()` queries the variants and takes the maximum, treat every below-floor verdict as
provisional and re-measure the American/possessive spelling before retiring anything.** Full numbers:
`channels/reports/2026-10-18-desi-burning-mouth-syndrome-and-a-dry-queue.md` §3.

**Candidate-generation rule**, so the queue never runs dry: before adding a condition, run the
density check (`scripts/disease_screen.py --density`) *and* the pre-check on a plausible target, and
record the counts. A queue of conditions whose literature is already densely joined is a queue of
wasted steps — three clock runs were spent on #4 to learn that, and the rule that would have caught it
was already written here. #7 added the other end of the same rule on 2026-09-19: a queue of conditions too
*thin* to co-mention is also a queue of wasted steps, and thinness is measured the same way.
