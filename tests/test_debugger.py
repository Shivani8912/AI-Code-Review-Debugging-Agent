"""Unit tests for modules.debugger."""

import unittest

from modules.debugger import (
    extract_python_code,
    generate_unified_diff,
    get_error_context_lines,
    parse_traceback,
    prepare_debug_context,
)


class TestDebugger(unittest.TestCase):
    def test_parse_traceback(self):
        tb = (
            "Traceback (most recent call last):\n"
            '  File "app.py", line 12, in main\n'
            "    total = 1 / 0\n"
            "ZeroDivisionError: division by zero\n"
        )
        parsed = parse_traceback(tb)
        self.assertEqual(parsed["exception_type"], "ZeroDivisionError")
        self.assertEqual(parsed["message"], "division by zero")
        self.assertEqual(parsed["line_number"], 12)
        self.assertEqual(len(parsed["frames"]), 1)

    def test_parse_empty_traceback(self):
        parsed = parse_traceback("")
        self.assertEqual(parsed["exception_type"], "")
        self.assertIsNone(parsed["line_number"])

    def test_error_context_lines(self):
        code = "a = 1\nb = 0\nc = a / b\nprint(c)\n"
        snippet = get_error_context_lines(code, 3, window=1)
        self.assertIn(">>    3 | c = a / b", snippet)
        self.assertIn("      2 | b = 0", snippet)

    def test_prepare_debug_context(self):
        code = "def f(:\n    pass\n"
        ctx = prepare_debug_context(code)
        self.assertIn("SyntaxError", ctx["syntax_error"])
        self.assertEqual(ctx["focus_line"], 1)

    def test_extract_python_code(self):
        text = "Explanation\n```python\nx = 1\n```\nDone."
        self.assertEqual(extract_python_code(text), "x = 1")
        self.assertEqual(extract_python_code("no code block"), "")

    def test_generate_unified_diff(self):
        diff = generate_unified_diff("x = 1\n", "x = 2\n", "test.py")
        self.assertIn("--- a/test.py", diff)
        self.assertIn("+++ b/test.py", diff)
        self.assertIn("-x = 1", diff)
        self.assertIn("+x = 2", diff)


if __name__ == "__main__":
    unittest.main()
