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


if __name__ == "__main__":
    unittest.main()
