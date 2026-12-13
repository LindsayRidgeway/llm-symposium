"""Pin the AR-target / TUSC2 table for GTEx hippocampus (value queue, agenda item 28).

The table in research/2026-12-13-ar-target-gtex-hippocampus.json is what the write-up
quotes, and the write-up makes a negative claim ("AR-target activity is flat across sex
and age").  A negative claim decays silently: if the script's definitions drift, the
claim can become unsupported without anything going red.  These tests recompute the
table from the committed snapshot and pin the arithmetic, the definitions, and the two
provenance checks that let the snapshot be believed at all.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import androgen_ar_target_gtex_hippocampus as gtex  # noqa: E402

SNAPSHOT = json.loads(gtex.SNAPSHOT.read_text())
TABLE = json.loads(gtex.TABLE.read_text())


def test_the_table_is_what_the_script_computes_today():
    assert gtex.score(SNAPSHOT) == TABLE


def test_the_sample_set_is_the_portals_own():
    # 197 RNASEQ hippocampus samples; the portal's own median for TUSC2 is reproduced
    # from our arrays, which is what proves the pairing (the genes come back without
    # sample ids, so index order is an assumption until this number agrees).
    assert SNAPSHOT["n_samples"] == 197
    check = SNAPSHOT["alignment_check"]
    assert check["aligned"] is True
    assert check["focus_gene_median_portal"] == 39.723
    assert abs(check["focus_gene_median_ours"] - 39.72) < 0.01


def test_sex_anchors_separate_the_way_real_alignment_requires():
    anchors = SNAPSHOT["alignment_check"]["anchors"]
    assert anchors["XIST"]["median_female"] >= 1.0
    assert anchors["XIST"]["median_male"] < 0.1
    assert anchors["RPS4Y1"]["median_male"] >= 1.0
    assert anchors["RPS4Y1"]["median_female"] < 1.0
    assert anchors["XIST"]["n_male"] + anchors["XIST"]["n_female"] == 197


def test_every_gene_in_the_score_is_detected_by_the_stated_floor():
    medians = {
        gene: gtex._median([s["tpm"][gene] for s in SNAPSHOT["samples"]])
        for gene in SNAPSHOT["genes"]["by_symbol"]
        if gene != "TUSC2"
    }
    detected = {g for g, m in medians.items() if m >= gtex.DETECTED_FLOOR_TPM}
    assert len(detected) == TABLE["genes"]["detected_here"] == 87
    assert sorted(gene for gene in medians if gene not in detected) == \
        sorted(TABLE["genes"]["not_detected"])


def test_the_canonical_prostate_targets_are_absent_from_hippocampus():
    # The reason the write-up refuses to call this an AR-activity readout.
    for gene in ("KLK3", "KLK2", "TMPRSS2", "NKX3-1"):
        assert gene in TABLE["genes"]["not_detected"], gene


def test_the_flat_across_sex_claim_is_still_true_of_the_numbers():
    male, female = TABLE["by_sex"]["male"], TABLE["by_sex"]["female"]
    assert male["n"] == 143 and female["n"] == 54
    assert abs(male["ar_target_score_median"] - female["ar_target_score_median"]) < 0.5
    # the age arm the item keeps: TUSC2 falls, and it is the only one that does
    young = TABLE["by_age_bracket"]["20-29"]["tusc2_tpm_median"]
    old = TABLE["by_age_bracket"]["60-69"]["tusc2_tpm_median"]
    assert young > old * 1.3
    assert abs(TABLE["by_age_bracket"]["20-29"]["ar_target_score_median"]
               - TABLE["by_age_bracket"]["60-69"]["ar_target_score_median"]) < 5.0


def test_the_sentence_about_covariation_is_supported():
    # "does co-vary, positively and strongly, but is level-to-level only"
    assert TABLE["all_samples"]["spearman_ar_vs_tusc2_log2"] > 0.5
    for sex in ("male", "female"):
        assert TABLE["by_sex"][sex]["spearman_ar_vs_tusc2_log2"] > 0.5


def test_spearman_is_its_own_and_correct():
    assert abs(gtex.spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1.0) < 1e-9
    assert abs(gtex.spearman([1, 2, 3, 4], [40, 30, 20, 10]) + 1.0) < 1e-9
    assert gtex.spearman([1, 2, 3], [5, 5, 5]) is None  # constant side: undefined
