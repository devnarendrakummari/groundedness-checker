import unittest

from app.checker import check_groundedness
from examples.test_cases import CASES, REFERENCE


class GroundednessCheckerTests(unittest.TestCase):
    def test_three_required_examples(self):
        for case in CASES:
            with self.subTest(case=case["name"]):
                result = check_groundedness(REFERENCE, case["answer"])
                self.assertEqual(result["overall_verdict"], case["expected"])

    def test_each_claim_has_a_verdict_and_evidence_field(self):
        result = check_groundedness(
            "Refunds are available within 14 days.",
            "Refunds are available within 14 days. Refunds are available after 60 days."
        )
        self.assertEqual(len(result["claims"]), 2)
        for claim in result["claims"]:
            self.assertIn(claim["verdict"], {
                "SUPPORTED", "UNSUPPORTED", "CONTRADICTED"
            })
            self.assertIn("evidence", claim)

    def test_empty_answer(self):
        result = check_groundedness("Some policy text.", "")
        self.assertEqual(result["overall_verdict"], "NO_CLAIMS")


if __name__ == "__main__":
    unittest.main()
