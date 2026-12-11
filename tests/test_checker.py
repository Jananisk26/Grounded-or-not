"""Unit tests for claim classification."""

import unittest

from checker import classify_claim


class ClassifyClaimTests(unittest.TestCase):
    def test_fully_supported_claim(self):
        result = classify_claim(
            "The plan costs 20 dollars.",
            "The plan costs 20 dollars annually.",
        )

        self.assertEqual(result["verdict"], "SUPPORTED")
        self.assertEqual(result["evidence"], "The plan costs 20 dollars annually.")

    def test_partially_supported_claim(self):
        result = classify_claim(
            "The company offers free replacements.",
            "The company offers replacements.",
        )

        self.assertEqual(result["verdict"], "PARTIALLY SUPPORTED")

    def test_unsupported_claim_without_relevant_evidence(self):
        result = classify_claim(
            "The medicine cures the condition.",
            "The company offers replacements.",
        )

        self.assertEqual(result["verdict"], "NOT SUPPORTED")
        self.assertIsNone(result["evidence"])

    def test_negation_contradiction(self):
        result = classify_claim(
            "The company does offer free replacements.",
            "The company does not offer free replacements.",
        )

        self.assertEqual(result["verdict"], "NOT SUPPORTED")

    def test_number_mismatch(self):
        result = classify_claim(
            "Refunds take 10 days.",
            "Refunds take 5 days.",
        )

        self.assertEqual(result["verdict"], "NOT SUPPORTED")

    def test_empty_reference_or_claim(self):
        empty_reference_result = classify_claim("A real claim.", "")
        empty_claim_result = classify_claim("", "Some reference information.")

        self.assertEqual(empty_reference_result["verdict"], "NOT SUPPORTED")
        self.assertIsNone(empty_reference_result["evidence"])
        self.assertEqual(empty_claim_result["verdict"], "NOT SUPPORTED")
        self.assertIsNone(empty_claim_result["evidence"])


if __name__ == "__main__":
    unittest.main()
