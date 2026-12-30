"""Unit tests for the local RAG package."""

import unittest
from unittest.mock import patch

from rag.document_loader import load_knowledge_base
from rag.rag_assistant import ask_rag_assistant, retrieve_context
from rag.retriever import TFIDFRetriever


class TestRAG(unittest.TestCase):
    def test_load_knowledge_base_returns_chunks(self):
        chunks = load_knowledge_base()
        self.assertGreaterEqual(len(chunks), 15)
        self.assertIn("source", chunks[0])
        self.assertIn("title", chunks[0])
        self.assertIn("text", chunks[0])

    def test_tfidf_retriever_ranks_relevant_chunk_first(self):
        chunks = [
            {"chunk_id": "1", "source": "a.md", "title": "SQL", "text": "Use parameterized queries to prevent SQL injection."},
            {"chunk_id": "2", "source": "b.md", "title": "Loops", "text": "Use list comprehensions instead of append loops."},
        ]
        retriever = TFIDFRetriever(chunks)
        results = retriever.search("prevent SQL injection", top_k=1)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["source"], "a.md")
        self.assertGreater(results[0]["score"], 0)

    def test_retrieve_context_default_kb(self):
        results = retrieve_context("mutable default arguments", top_k=2)
        self.assertTrue(results)
        self.assertEqual(results[0]["source"], "common_python_bugs.md")

    def test_ask_rag_assistant_empty_question_raises(self):
        with self.assertRaises(ValueError):
            ask_rag_assistant("   ")

    @patch("rag.rag_assistant.answer_with_rag", return_value="Mocked grounded answer.")
    def test_ask_rag_assistant_uses_retrieved_context(self, mock_answer):
        result = ask_rag_assistant("How should I avoid SQL injection?")
        self.assertEqual(result["answer"], "Mocked grounded answer.")
        self.assertTrue(result["sources"])
        self.assertIn("python_security.md", result["context_text"])
        mock_answer.assert_called_once()


if __name__ == "__main__":
    unittest.main()
