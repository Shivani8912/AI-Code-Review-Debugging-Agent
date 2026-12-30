"""Unit tests for modules.llm_service (using mocked Groq client)."""

import unittest
from unittest.mock import MagicMock, patch

from modules import llm_service


class TestLLMService(unittest.TestCase):
    @patch("modules.llm_service.os.getenv", return_value=None)
    def test_missing_api_key_raises(self, _mock_env):
        with self.assertRaises(ValueError):
            llm_service.get_groq_client()

    @patch("modules.llm_service.ask_ai", return_value="ok")
    def test_prompt_wrappers_delegate_to_ask_ai(self, mock_ask):
        self.assertEqual(llm_service.analyze_code("x = 1"), "ok")
        self.assertEqual(llm_service.review_code("x = 1", "No PEP 8 violations."), "ok")
        self.assertEqual(llm_service.detect_bugs("x = 1", "No bugs."), "ok")
        self.assertEqual(llm_service.debug_code("x = 1", "NameError", "ctx"), "ok")
        self.assertEqual(llm_service.optimize_code("x = 1", "opt"), "ok")
        self.assertEqual(llm_service.analyze_security("x = 1", "sec"), "ok")
        self.assertEqual(llm_service.answer_with_rag("Why?", "ctx", "x = 1"), "ok")
        self.assertEqual(mock_ask.call_count, 7)

    @patch("modules.llm_service.get_groq_client")
    def test_ask_ai_reads_completion_content(self, mock_get_client):
        fake_message = MagicMock(content="Hello from Groq")
        fake_choice = MagicMock(message=fake_message)
        fake_response = MagicMock(choices=[fake_choice])
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = fake_response
        mock_get_client.return_value = mock_client

        result = llm_service.ask_ai("test prompt")
        self.assertEqual(result, "Hello from Groq")


if __name__ == "__main__":
    unittest.main()
