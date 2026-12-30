"""Unit tests for modules.report_generator."""

import json
import unittest

from modules.bug_detector import detect_bugs
from modules.optimizer import analyze_optimization
from modules.report_generator import (
    build_report_payload,
    calculate_health_score,
    generate_json_report,
    generate_markdown_report,
)
from modules.security_analyzer import analyze_security


class TestReportGenerator(unittest.TestCase):
    def test_health_score_without_checks(self):
        health = calculate_health_score()
        self.assertIsNone(health["overall"])
        self.assertEqual(health["grade"], "N/A")

    def test_health_score_perfect_clean_code(self):
        code = "def add(a, b):\n    return a + b\n"
        health = calculate_health_score(
            pep8_report="No PEP 8 violations found.",
            bug_findings=detect_bugs(code),
            optimization_report=analyze_optimization(code),
            security_report=analyze_security(code),
        )
        self.assertEqual(health["overall"], 100)
        self.assertEqual(health["grade"], "A")

    def test_build_and_export_markdown_and_json(self):
        code = "eval('1+1')\n"
        payload = build_report_payload(
            file_name="risky.py",
            code_stats={"lines": 1, "characters": len(code), "words": 1},
            pep8_report="No PEP 8 violations found.",
            bug_findings=detect_bugs(code),
            optimization_report=analyze_optimization(code),
            security_report=analyze_security(code),
            analysis_result="Sample AI note.",
        )
        md = generate_markdown_report(payload)
        self.assertIn("risky.py", md)
        self.assertIn("Security Vulnerability Analysis", md)
        self.assertIn("Sample AI note.", md)

        raw_json = generate_json_report(payload)
        decoded = json.loads(raw_json)
        self.assertEqual(decoded["file_name"], "risky.py")
        self.assertIn("security", decoded)


if __name__ == "__main__":
    unittest.main()
