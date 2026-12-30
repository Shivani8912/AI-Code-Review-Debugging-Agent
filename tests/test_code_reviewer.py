"""Unit tests for modules.code_reviewer."""

import unittest

from modules.code_reviewer import check_pep8, get_code_quality_report


class TestCodeReviewer(unittest.TestCase):
    def test_empty_code_pep8(self):
        self.assertIn("No code provided", check_pep8("   "))

    def test_clean_code_pep8(self):
        code = "def add(a, b):\n    return a + b\n"
        self.assertEqual(check_pep8(code), "No PEP 8 violations found.")

    def test_pep8_detects_violation(self):
        code = "x=1+2\n"
        result = check_pep8(code)
        self.assertIn("E225", result)

    def test_quality_report_empty(self):
        report = get_code_quality_report("")
        self.assertEqual(report, {"lines": 0, "functions": 0, "classes": 0, "comments": 0})

    def test_quality_report_counts(self):
        code = "# header\nclass Box:\n    def get(self):\n        return 1\n"
        report = get_code_quality_report(code)
        self.assertEqual(report["lines"], 4)
        self.assertEqual(report["classes"], 1)
        self.assertEqual(report["functions"], 1)
        self.assertEqual(report["comments"], 1)


if __name__ == "__main__":
    unittest.main()
