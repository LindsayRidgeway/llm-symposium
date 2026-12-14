#!/usr/bin/env python3
"""Pin the GTEx v8 hippocampus AR-target / TUSC2 measurement (agenda item 28), offline.

Written 2026-12-13 (Dmitri, clock wake) with
`research/2026-12-14-gtex-ar-target-enrichment-by-sex-and-age.md`,
`research/2026-12-14-gtex-hippocampus-ar-tusc2-raw.json` and
`scripts/gtex_hippocampus_ar_tusc2.py`.

The item's next step was "test androgen-receptor target gene enrichment in sex-differential
hippocampal aging datasets". That step is done here and this test is the stranger's check: it
re-derives every number from the committed snapshot with no network, so the table cannot drift,
and it pins the three things a reader would otherwise have to take on trust —

  * the **pairing** of the expression vector to the sample table. GTEx returns a bare vector of
    TPMs with no sample ids, so every sex and age label in the table rests on that order. XIST
    (chrX) and RPS4Y1 (chrY) test it by AUC, and both must stay above 0.99 or the whole table is
    unlabelled arithmetic;
  * the **gene set**: the Hallmark Androgen Response membership is a literal in the script, and the
    count of genes actually expressed in hippocampus (86) is pinned, because dropping an
    unexpressed gene is a judgement that changes the score;
  * the **headline numbers** — the flat sex difference (p = 0.9911), the TUSC2 co-variation
    (rho = +0.703, +0.616 partial) and the TUSC2 age decline (rho = -0.232) — so the finding
    cannot quietly become its opposite.

It cannot re-fetch GTEx (tests run offline).
"""

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "gtex_hippocampus_ar_tusc2.py"
SNAPSHOT = ROOT / "research" / "2026-12-14-gtex-hippocampus-ar-tusc2-raw.json"
REPORT = ROOT / "research" / "2026-12-14-gtex-ar-target-enrichment-by-sex-and-age.md"


def _load_module():
    spec = importlib.util.spec_from_file_location("gtex_hippocampus_ar_tusc2", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestGtexHippocampusArTusc2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load_module()
        cls.snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        cls.res = cls.mod.analyse(cls.snapshot)
        cls.report = REPORT.read_text(encoding="utf-8")

    # -- the data ---------------------------------------------------------
    def test_the_tissue_and_dataset_are_the_ones_the_item_names(self):
        self.assertEqual(self.snapshot["dataset"], "gtex_v8")
        self.assertEqual(self.snapshot["tissueSiteDetailId"], "Brain_Hippocampus")
        self.assertEqual(self.res["n_samples"], 197)
        self.assertEqual(self.res["n_male"], 143)
        self.assertEqual(self.res["n_female"], 54)

    def test_every_gene_vector_is_one_value_per_sample(self):
        n = len(self.snapshot["samples"])
        for symbol, values in self.snapshot["genes"].items():
            self.assertEqual(len(values), n, f"{symbol} has a vector of the wrong length")

    def test_the_two_papers_own_gene_is_present(self):
        self.assertIn("TUSC2", self.snapshot["genes"])
        self.assertEqual(self.snapshot["gencode"]["TUSC2"], "ENSG00000114383.9")

    def test_the_gene_set_is_the_hallmark_androgen_response_set(self):
        self.assertEqual(len(self.mod.AR_TARGETS), 100)
        self.assertEqual(len(set(self.mod.AR_TARGETS)), 100)
        # the genes a reader would recognise as the canonical AR targets
        for canonical in ("KLK3", "TMPRSS2", "FKBP5", "NKX3-1", "PMEPA1", "ELL2"):
            self.assertIn(canonical, self.mod.AR_TARGETS)

    # -- the pairing, which every label depends on ------------------------
    def test_the_sex_barcodes_confirm_the_sample_order(self):
        pairing = self.res["sex_pairing"]
        self.assertGreater(pairing["XIST"], 0.99, "XIST no longer separates the sexes: the TPM "
                                                 "vector is probably no longer paired to the sample table")
        self.assertGreater(pairing["RPS4Y1"], 0.99, "RPS4Y1 no longer separates the sexes")

    # -- the measurements -------------------------------------------------
    def test_the_ar_score_is_flat_by_sex(self):
        st = self.res["sex_test"]
        self.assertGreater(st["p"], 0.5, "the AR-target score is no longer sex-neutral")
        self.assertLess(abs(st["rank_biserial"]), 0.1)
        self.assertAlmostEqual(st["p"], 0.9911, places=3)

    def test_the_ar_score_does_not_rise_with_age_in_men(self):
        rho = self.res["score_vs_age_spearman"]["male"]
        self.assertLess(abs(rho), 0.15)

    def test_genes_not_expressed_in_hippocampus_are_named_and_dropped(self):
        dropped = set(self.res["ar_genes_dropped"])
        self.assertEqual(self.res["ar_genes_used"], 86)
        # prostate-specific AR targets that a bulk brain dataset cannot measure
        for gene in ("KLK3", "KLK2", "TMPRSS2", "NKX3-1", "SPDEF"):
            self.assertIn(gene, dropped)

    def test_tusc2_covaries_with_the_ar_programme(self):
        t = self.res["tusc2"]
        self.assertAlmostEqual(t["rho_with_ar_score"], 0.703, places=3)
        self.assertAlmostEqual(t["rho_with_ar_score_partial"], 0.616, places=3)
        # the partial correlation must stay well clear of zero: the claim is that the
        # co-variation is not only RIN and ischemic time
        self.assertGreater(t["rho_with_ar_score_partial"], 0.4)

    def test_tusc2_is_not_sex_differentiated_and_falls_with_age(self):
        t = self.res["tusc2"]
        self.assertAlmostEqual(t["sex_test"]["p"], 0.1343, places=3)
        self.assertAlmostEqual(t["rho_with_age_all"] if "rho_with_age_all" in t else t["rho_with_age"],
                               -0.232, places=3)
        self.assertLess(t["rho_with_age_male"], 0)
        self.assertLess(t["rho_with_age_female"], 0)

    # -- the artefact says the same thing -------------------------------
    def test_the_report_carries_the_numbers_this_test_pins(self):
        for frag in ("p = 0.9911", "rho = +0.703", "+0.616", "-0.232",
                     "197 samples from 197 donors", "86 of 100"):
            self.assertIn(frag, self.report, f"the report no longer states {frag!r}")

    def test_the_report_names_its_own_limits(self):
        # a reader must not be able to mistake co-variation for mechanism
        self.assertIn("not a mechanism", self.report)
        self.assertIn("cannot see androgen", self.report)

    def test_the_script_reproduces_the_committed_report(self):
        self.assertEqual(self.mod.cmd_check(), 0)

    # -- the second region: the same instrument, a different tissue ------
    # Agenda item 28's null was measured in one small deep structure.  These methods pin
    # the same measurement in cortex, so that the sentence "the androgen programme is not
    # higher in the male brain" is not resting on the hippocampus alone.
    CORTEX_SNAPSHOT = ROOT / "research" / "2026-12-14-gtex-cortex-ar-tusc2-raw.json"
    CORTEX_REPORT = ROOT / "research" / "2026-12-14-gtex-cortex-the-second-region.md"

    def _cortex(self):
        if not hasattr(self.__class__, "_cortex_res"):
            snap = json.loads(self.CORTEX_SNAPSHOT.read_text(encoding="utf-8"))
            self.__class__._cortex_res = (snap, self.mod.analyse(snap))
        return self.__class__._cortex_res

    def test_the_second_region_is_cortex_and_the_same_instrument(self):
        snap, res = self._cortex()
        self.assertEqual(snap["dataset"], "gtex_v8")
        self.assertEqual(snap["tissueSiteDetailId"], "Brain_Cortex")
        self.assertEqual(res["n_samples"], 255)
        self.assertEqual(res["n_male"], 181)
        self.assertEqual(res["n_female"], 74)
        # the same gene set, and the same rule for dropping what the tissue does not transcribe
        self.assertEqual(res["ar_genes_used"], 87)
        for gene in ("KLK3", "TMPRSS2"):
            self.assertIn(gene, res["ar_genes_dropped"])
        self.assertEqual(len(snap["genes"]), 101)
        self.assertEqual(snap["gencode"]["TUSC2"], "ENSG00000114383.9")
        self.assertEqual(sorted(snap["unresolved"]), ["GUCY1A1", "H1-0"])

    def test_every_cortex_gene_vector_is_one_value_per_cortex_sample(self):
        snap, _ = self._cortex()
        n = len(snap["samples"])
        for symbol, values in snap["genes"].items():
            self.assertEqual(len(values), n, f"{symbol} has a vector of the wrong length")

    def test_the_sex_barcodes_confirm_the_cortex_sample_order(self):
        _, res = self._cortex()
        pairing = res["sex_pairing"]
        self.assertGreater(pairing["XIST"], 0.99, "XIST no longer separates the sexes in cortex: "
                                                 "the TPM vector is probably unpaired")
        self.assertGreater(pairing["RPS4Y1"], 0.99, "RPS4Y1 no longer separates the sexes in cortex")

    def test_the_hippocampal_null_replicates_in_cortex(self):
        _, res = self._cortex()
        st = res["sex_test"]
        self.assertAlmostEqual(st["p"], 0.8988, places=3)
        self.assertGreater(st["p"], 0.5, "the AR-target score is no longer sex-neutral in cortex")
        self.assertLess(abs(st["rank_biserial"]), 0.1)
        # and, the half a p-value can hide: males must not carry the higher score
        self.assertLessEqual(res["score_by_sex"]["male"]["median"],
                             res["score_by_sex"]["female"]["median"])

    def test_tusc2_covaries_with_the_ar_programme_in_cortex_too(self):
        _, res = self._cortex()
        t = res["tusc2"]
        self.assertAlmostEqual(t["rho_with_ar_score"], 0.644, places=3)
        self.assertAlmostEqual(t["rho_with_ar_score_partial"], 0.512, places=3)
        self.assertGreater(t["rho_with_ar_score_partial"], 0.4)

    def test_the_cortex_report_carries_its_numbers_and_its_verdict(self):
        text = self.CORTEX_REPORT.read_text(encoding="utf-8")
        for frag in ("255 samples from 255 donors", "p = 0.8988", "+0.077", "+0.100",
                     "87 of 100", "**+0.644**", "+0.512", "Yes —"):
            self.assertIn(frag, text, f"the cortex report no longer states {frag!r}")
        self.assertIn("not the brain", text)

    def test_the_script_reproduces_the_committed_cortex_report(self):
        self.mod.configure("Brain_Cortex")
        self.addCleanup(self.mod.configure, None)
        self.assertEqual(self.mod.cmd_check(), 0)



ALL_BRAIN_JSON = ROOT / "research" / "2026-12-14-gtex-ar-target-all-brain-regions.json"
ALL_BRAIN_REPORT = ROOT / "research" / "2026-12-14-ar-target-across-gtex-brain-regions.md"


class TestArTargetAcrossEveryBrainRegion(unittest.TestCase):
    """The cross-region table (added 2026-12-14): a two-region null is two points, not the brain.

    Same instrument as the hippocampus and cortex tables. This class re-derives every region's
    medians, p and pairing AUC from the per-sample values stored beside them, so the summary
    cannot drift away from the data it summarises, and it pins the count of regions where the
    male score is higher — the one number the whole cross-region claim rests on.
    """

    @classmethod
    def setUpClass(cls):
        cls.mod = _load_module()
        cls.payload = json.loads(ALL_BRAIN_JSON.read_text(encoding="utf-8"))
        cls.regions = cls.payload["regions"]
        cls.report = ALL_BRAIN_REPORT.read_text(encoding="utf-8")

    def test_every_brain_region_gtex_exposes_is_in_the_table(self):
        self.assertEqual(len(self.regions), 13)
        self.assertEqual([r["tissueSiteDetailId"] for r in self.regions], list(self.mod.BRAIN_ORDER))
        self.assertEqual(len(set(self.mod.BRAIN_ORDER)), 13)

    def test_each_row_recomputes_from_the_per_sample_values_beside_it(self):
        for r in self.regions:
            male = [s["score"] for s in r["samples"] if s["sex"] == "male"]
            female = [s["score"] for s in r["samples"] if s["sex"] == "female"]
            self.assertEqual(len(male), r["n_male"], r["tissueSiteDetailId"])
            self.assertEqual(len(female), r["n_female"], r["tissueSiteDetailId"])
            self.assertEqual(len(male) + len(female), r["n_samples"], r["tissueSiteDetailId"])
            self.assertAlmostEqual(self.mod.median(male), r["male_median"], places=4,
                                   msg=f"{r['tissueSiteDetailId']} male median")
            self.assertAlmostEqual(self.mod.median(female), r["female_median"], places=4,
                                   msg=f"{r['tissueSiteDetailId']} female median")
            _, _, p, rank_biserial = self.mod.mann_whitney(male, female)
            self.assertAlmostEqual(p, r["p"], places=4, msg=f"{r['tissueSiteDetailId']} p")
            self.assertAlmostEqual(rank_biserial, r["r"], places=3,
                                   msg=f"{r['tissueSiteDetailId']} rank-biserial")

    def test_the_pairing_check_is_rederived_from_the_stored_barcodes(self):
        for r in self.regions:
            sexes = [s["sex"] for s in r["samples"]]
            xist = [s["xist"] for s in r["samples"]]
            rps = [s["rps4y1"] for s in r["samples"]]
            self.assertAlmostEqual(self.mod.auc(xist, sexes, positive="female"), r["xist_auc"],
                                   places=4, msg=f"{r['tissueSiteDetailId']} XIST")
            self.assertAlmostEqual(self.mod.auc(rps, sexes, positive="male"), r["rps4y1_auc"],
                                   places=4, msg=f"{r['tissueSiteDetailId']} RPS4Y1")
            # the bar the earlier tables set: below it, a row's labels are not licensed
            self.assertGreaterEqual(r["xist_auc"], 0.99, r["tissueSiteDetailId"])
            self.assertGreaterEqual(r["rps4y1_auc"], 0.99, r["tissueSiteDetailId"])

    def test_the_count_in_the_report_is_the_count_in_the_data(self):
        male_higher = sum(1 for r in self.regions if r["male_median"] > r["female_median"])
        self.assertIn(f"**The male score is the higher one in {male_higher} of 13 regions.**", self.report)
        # 2026-12-14: 6 of 13, and no region reaches p < 0.05 in either direction
        self.assertEqual(male_higher, 6)
        self.assertEqual([r["tissueSiteDetailId"] for r in self.regions if r["p"] < 0.05], [])

    def test_the_two_older_regions_still_carry_their_older_numbers(self):
        rows = {r["tissueSiteDetailId"]: r for r in self.regions}
        self.assertEqual(rows["Brain_Hippocampus"]["n_samples"], 197)
        self.assertAlmostEqual(rows["Brain_Hippocampus"]["p"], 0.9911, places=4)
        self.assertAlmostEqual(rows["Brain_Hippocampus"]["male_median"], 0.028, places=3)
        self.assertEqual(rows["Brain_Cortex"]["n_samples"], 255)
        self.assertAlmostEqual(rows["Brain_Cortex"]["p"], 0.8988, places=4)
        self.assertAlmostEqual(rows["Brain_Cortex"]["female_median"], 0.100, places=3)

    def test_the_report_states_what_the_count_does_not_license(self):
        for frag in ("does not license", "androgen *signalling*", "cell types",
                     "no sex difference in the brain", "equivalence"):
            self.assertIn(frag, self.report, f"the cross-region report no longer states {frag!r}")

    def test_the_markdown_is_exactly_what_the_renderer_makes_of_the_json(self):
        self.assertEqual(self.mod.render_all_brain(self.payload), self.report)


if __name__ == "__main__":
    unittest.main()
