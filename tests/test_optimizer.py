"""Unit tests for modules.optimizer."""

from pathlib import Path
import unittest

from modules.optimizer import analyze_optimization, format_optimization_report

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "data" / "samples"


class TestOptimizer(unittest.TestCase):
    def test_empty_code(self):
        report = analyze_optimization("")
        self.assertEqual(report["score"], 0)
        self.assertEqual(report["suggestions"][0]["category"], "Input")

    def test_clean_sample_high_score(self):
        code = (SAMPLES_DIR / "clean_sample.py").read_text(encoding="utf-8")
        report = analyze_optimization(code)
        self.assertEqual(report["score"], 100)
        self.assertEqual(report["metrics"]["suggestion_count"], 0)

    def test_slow_sample_hotspots_and_no_duplicates(self):
        code = (SAMPLES_DIR / "slow_sample.py").read_text(encoding="utf-8")
        report = analyze_optimization(code)
        categories = {item["category"] for item in report["suggestions"]}
        self.assertIn("Nested Loops", categories)
        self.assertIn("String Concatenation", categories)
        self.assertIn("Loop Pattern", categories)
        self.assertIn("Membership Lookup", categories)
        self.assertIn("Too Many Parameters", categories)
        keys = [(item["category"], item["line"]) for item in report["suggestions"]]
        self.assertEqual(len(keys), len(set(keys)))

    def test_format_optimization_report(self):
        report = analyze_optimization("def f(x):\n    return x\n")
        text = format_optimization_report(report)
        self.assertIn("Optimization Score: 100 / 100", text)


if __name__ == "__main__":
    unittest.main()
