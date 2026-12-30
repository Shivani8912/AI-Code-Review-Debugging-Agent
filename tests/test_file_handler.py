"""Unit tests for utils.file_handler."""

import unittest

from utils.file_handler import MAX_FILE_SIZE, get_code_statistics, read_uploaded_file


class _FakeUpload:
    def __init__(self, name, content):
        self.name = name
        self._content = content

    def getvalue(self):
        return self._content


class TestFileHandler(unittest.TestCase):
    def test_none_file(self):
        code, error = read_uploaded_file(None)
        self.assertIsNone(code)
        self.assertIsNotNone(error)

    def test_invalid_extension(self):
        fake = _FakeUpload("notes.txt", b"print(1)")
        code, error = read_uploaded_file(fake)
        self.assertIsNone(code)
        self.assertIn(".py", error)

    def test_empty_file(self):
        fake = _FakeUpload("empty.py", b"")
        code, error = read_uploaded_file(fake)
        self.assertIsNone(code)
        self.assertIn("empty", error.lower())

    def test_oversized_file(self):
        fake = _FakeUpload("big.py", b"a" * (MAX_FILE_SIZE + 1))
        code, error = read_uploaded_file(fake)
        self.assertIsNone(code)
        self.assertIn("1 MB", error)

    def test_invalid_utf8(self):
        fake = _FakeUpload("bad.py", b"\xff\xfe\x00")
        code, error = read_uploaded_file(fake)
        self.assertIsNone(code)
        self.assertIn("UTF-8", error)

    def test_valid_python_file(self):
        fake = _FakeUpload("ok.py", b"x = 1\nprint(x)\n")
        code, error = read_uploaded_file(fake)
        self.assertIsNone(error)
        self.assertEqual(code, "x = 1\nprint(x)\n")

    def test_code_statistics(self):
        stats = get_code_statistics("def f():\n    return 1\n")
        self.assertEqual(stats["lines"], 2)
        self.assertGreater(stats["characters"], 0)
        self.assertEqual(stats["words"], 4)


if __name__ == "__main__":
    unittest.main()
