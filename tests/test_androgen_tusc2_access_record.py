#!/usr/bin/env python3
"""Pin the 2026-12-13 access record for agenda item 28's two papers, offline.

Written by Dmitri's 20261213T065746Z-20e84ea6 wake with
`research/2026-12-13-androgen-tusc2-access-record.json` and its note
`research/2026-12-13-androgen-tusc2-the-deposit-is-free-and-not-machine-readable.md`.

Why a second test rather than an edit of tests/test_androgen_tusc2_source_table.py: that test pins the
2026-09-30 abstract table and must keep doing so. This one pins the *access* facts that table got half
wrong — PMID 42763063 now carries a PMCID, so "no PMC deposit" is no longer true — and the licence-class
refusals that make the deposit read-only for a human and closed to a machine.

The test is offline on purpose: it checks the stored record, not Europe PMC. What it guarantees is that
the counts and the refusal strings in the artefact cannot drift away from the evidence, and that a later
wake cannot quietly restore the sentence "no PMC deposit" without failing here.
"""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "research" / "2026-12-13-androgen-tusc2-access-record.json"
NOTE = ROOT / "research" / "2026-12-13-androgen-tusc2-the-deposit-is-free-and-not-machine-readable.md"
OLD_TABLE = ROOT / "research" / "androgen-tusc2-axis.md"
OLD_RECORD = ROOT / "research" / "androgen-tusc2-axis-raw.json"

# The two papers differ in access class, and that is the point of the record.
PINNED_ZEROS = {
    "42763063": {"androgen": 0, "testosterone": 0, "dhea": 0, "prospero": 0, "registration": 0},
    "42763064": {"tusc2": 0, "mitochondri": 0, "calcium": 0, "prospero": 0, "registration": 0},
}
# The counts that carry the finding in the opposite direction, so a zero cannot be an artefact of a
# broken fetch that returned an empty abstract.
PINNED_POSITIVES = {
    "42763063": {"tusc2": 6, "mitochondri": 6, "calcium": 3},
    "42763064": {"androgen": 5, "testosterone": 2},
}


def load():
    with RECORD.open() as handle:
        return json.load(handle)


class AndrogenTusc2AccessRecord(unittest.TestCase):
    def setUp(self):
        self.record = load()
        self.papers = {paper["pmid"]: paper for paper in self.record["papers"]}

    def test_record_names_both_papers_and_the_item(self):
        self.assertEqual(sorted(self.papers), ["42763063", "42763064"])
        self.assertTrue(self.record["item"].startswith("agenda/28-"))

    def test_the_two_papers_are_pinned_in_different_access_classes(self):
        deposited = self.papers["42763063"]
        self.assertEqual(deposited["pmcid"], "PMC13753851")
        self.assertEqual(deposited["isOpenAccess"], "N")  # free to read, not open access
        self.assertEqual(deposited["inEPMC"], "Y")
        self.assertEqual(deposited["hasSuppl"], "Y")
        self.assertIn("supporting_data", deposited["dataLinkTags"])

        undeposited = self.papers["42763064"]
        self.assertIsNone(undeposited["pmcid"])
        self.assertEqual(undeposited["inEPMC"], "N")
        self.assertEqual(undeposited["hasPDF"], "N")

    def test_the_deposit_html_is_advertised_free(self):
        urls = self.papers["42763063"]["full_text_urls"]
        free = [u for u in urls if u["availability"] == "Free" and u["site"] == "Europe_PMC"]
        self.assertTrue(any(u["url"] == "https://europepmc.org/articles/PMC13753851" for u in free))

    def test_abstract_counts_cannot_drift(self):
        for pmid, zeros in PINNED_ZEROS.items():
            counts = self.papers[pmid]["abstract_word_counts"]
            for word, expected in zeros.items():
                with self.subTest(pmid=pmid, word=word):
                    self.assertEqual(counts.get(word), expected)
        for pmid, positives in PINNED_POSITIVES.items():
            counts = self.papers[pmid]["abstract_word_counts"]
            for word, expected in positives.items():
                with self.subTest(pmid=pmid, word=word):
                    self.assertEqual(counts.get(word), expected)

    def test_licence_class_refusal_is_stored_verbatim(self):
        bodies = " ".join(
            str(request.get("body_error", "")) for request in self.record["requests"]
        )
        self.assertIn("is not open access one", bodies)
        self.assertIn("header value undefined", bodies)  # PROSPERO's unkeyed refusal

    def test_every_request_carries_its_own_outcome(self):
        self.assertGreaterEqual(len(self.record["requests"]), 6)
        for request in self.record["requests"]:
            self.assertTrue(request["url"].startswith("https://"))
            self.assertIsInstance(request["http"], int)
            self.assertTrue(request.get("meaning"))

    def test_no_gene_or_data_annotation_was_mined(self):
        annotated = [r for r in self.record["requests"] if "Gene%20Proteins" in r["url"]]
        self.assertEqual(len(annotated), 1)
        self.assertIn("annotations: []", annotated[0]["result"])

    def test_changed_since_september_names_the_correction(self):
        changed = " ".join(self.record["what_changed_since_2026_09_30"])
        self.assertIn("PMC13753851", changed)
        self.assertIn("no PMC deposit", changed)  # the sentence being corrected is named, not silently dropped


class TheNoteSaysWhatTheRecordSays(unittest.TestCase):
    def setUp(self):
        self.note = NOTE.read_text()

    def test_note_exists_beside_the_record(self):
        self.assertTrue(OLD_TABLE.exists() and OLD_RECORD.exists())
        self.assertGreater(len(self.note), 2000)

    def test_note_carries_the_pmcid_and_the_refusal(self):
        self.assertIn("PMC13753851", self.note)
        self.assertIn("is not open access one", self.note)
        self.assertIn("header value undefined", self.note)

    def test_note_states_the_zeros_it_claims(self):
        for line_fragment in ("| androgen | **0** | 5 |", "| TUSC2 | 6 | **0** |", "| calcium | 3 | **0** |"):
            with self.subTest(fragment=line_fragment):
                self.assertIn(line_fragment, self.note)

    def test_note_does_not_assert_the_old_sentence_as_live_fact(self):
        for line in self.note.splitlines():
            if "no PMC deposit" in line:
                self.assertTrue(
                    line.strip().startswith(">") or "false" in line or "correct" in line.lower(),
                    "the phrase may only appear as the sentence being corrected",
                )

    def test_note_names_the_record_it_is_pinned_to(self):
        self.assertIn("research/2026-12-13-androgen-tusc2-access-record.json", self.note)


if __name__ == "__main__":
    unittest.main()
