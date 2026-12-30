"""Unit tests for modules.bug_detector."""

from pathlib import Path
import unittest

from modules.bug_detector import detect_bugs, format_bug_report, get_bug_summary

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "data" / "samples"


class TestBugDetector(unittest.TestCase):
    def test_empty_code(self):
        bugs = detect_bugs("   ")
        self.assertEqual(bugs[0]["type"], "No Code Provided")
        self.assertEqual(get_bug_summary(bugs)["total"], 0)

    def test_syntax_error(self):
        bugs = detect_bugs("def broken(:\n    pass\n")
        self.assertEqual(len(bugs), 1)
        self.assertEqual(bugs[0]["type"], "Syntax Error")
        self.assertEqual(bugs[0]["severity"], "High")

    def test_clean_sample(self):
        code = (SAMPLES_DIR / "clean_sample.py").read_text(encoding="utf-8")
        bugs = detect_bugs(code)
        self.assertEqual(get_bug_summary(bugs)["total"], 0)

    def test_buggy_sample_findings(self):
        code = (SAMPLES_DIR / "buggy_sample.py").read_text(encoding="utf-8")
        bugs = detect_bugs(code)
        types = {b["type"] for b in bugs}
        self.assertIn("Potential Runtime Error", types)
        self.assertIn("Undefined Variable", types)
        self.assertIn("Mutable Default Argument", types)
        self.assertIn("Broad Exception Handling", types)
        self.assertIn("Unreachable Code", types)
        self.assertIn("Unused Variable", types)
        self.assertIn("Code Quality Issue", types)

    def test_no_duplicate_division_by_zero(self):
        code = "def f():\n    try:\n        return 1 / 0\n    except Exception:\n        return 0\n"
        bugs = detect_bugs(code)
        div_bugs = [b for b in bugs if "Division by zero" in b["message"]]
        self.assertEqual(len(div_bugs), 1)

    def test_is_literal_check(self):
        bugs = detect_bugs('x = "hi"\nif x is "hi":\n    print(x)\n')
        self.assertTrue(any(b["type"] == "Logical Error Risk" for b in bugs))

    def test_format_bug_report(self):
        bugs = detect_bugs("a = 10 / 0\nprint(a)\n")
        text = format_bug_report(bugs)
        self.assertIn("[High]", text)
        self.assertIn("Division by zero", text)


if __name__ == "__main__":
    unittest.main()
