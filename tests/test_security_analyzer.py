"""Unit tests for modules.security_analyzer."""

from pathlib import Path
import unittest

from modules.security_analyzer import analyze_security, format_security_report

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "data" / "samples"


class TestSecurityAnalyzer(unittest.TestCase):
    def test_clean_sample(self):
        code = (SAMPLES_DIR / "clean_sample.py").read_text(encoding="utf-8")
        report = analyze_security(code)
        self.assertEqual(report["score"], 100)
        self.assertEqual(report["risk_level"], "Low")
        self.assertEqual(report["summary"]["total"], 0)

    def test_security_sample_detections(self):
        code = (SAMPLES_DIR / "security_sample.py").read_text(encoding="utf-8")
        report = analyze_security(code)
        self.assertEqual(report["risk_level"], "Critical")
        categories = {f["category"] for f in report["findings"]}
        self.assertIn("Code Injection", categories)
        self.assertIn("Command Injection", categories)
        self.assertIn("Insecure Deserialization", categories)
        self.assertIn("Weak Cryptography", categories)
        self.assertIn("SQL Injection Risk", categories)

    def test_secret_masking(self):
        secret = "my_very_private_password_9876"
        report = analyze_security(f'DB_PASSWORD = "{secret}"\n')
        text = format_security_report(report)
        self.assertNotIn(secret, text)
        self.assertIn("***", text)

    def test_yaml_safe_loader_allowed(self):
        code = "import yaml\ndata = yaml.load('a: 1', Loader=yaml.SafeLoader)\n"
        report = analyze_security(code)
        self.assertEqual(report["summary"]["total"], 0)

    def test_verify_false_detected(self):
        code = "import requests\nrequests.get('https://example.com', verify=False)\n"
        report = analyze_security(code)
        categories = {f["category"] for f in report["findings"]}
        self.assertIn("Insecure TLS", categories)


if __name__ == "__main__":
    unittest.main()
