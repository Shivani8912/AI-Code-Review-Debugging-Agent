"""High-level RAG assistant connecting local knowledge retrieval to Groq LLM."""

from modules.llm_service import answer_with_rag
from rag.document_loader import load_knowledge_base
from rag.retriever import TFIDFRetriever

_RETRIEVER_CACHE = {}


def get_retriever(kb_dir=None):
    """Return a cached TFIDFRetriever for the given knowledge base directory."""
    cache_key = str(kb_dir) if kb_dir is not None else "__default__"
    if cache_key not in _RETRIEVER_CACHE:
        chunks = load_knowledge_base(kb_dir)
        _RETRIEVER_CACHE[cache_key] = TFIDFRetriever(chunks)
    return _RETRIEVER_CACHE[cache_key]


def retrieve_context(query, top_k=3, kb_dir=None):
    """Retrieve the top-k most relevant knowledge base chunks for a query."""
    retriever = get_retriever(kb_dir)
    return retriever.search(query, top_k=top_k)


def format_retrieved_context(results):
    """Format retrieved chunks into a cited context block for LLM prompts."""
    if not results:
        return "No matching knowledge base entries found."

    parts = []
    for idx, item in enumerate(results, start=1):
        parts.append(
            f"[Source {idx}: {item['source']} — {item['title']} "
            f"(score={item['score']})]\n{item['text']}"
        )
    return "\n\n".join(parts)


def ask_rag_assistant(question, code="", top_k=3, kb_dir=None):
    """
    Answer a Python coding question grounded in the local knowledge base.

    Returns a dict with keys: answer, sources, context_text.
    """
    if not question or not question.strip():
        raise ValueError("Please enter a question for the RAG assistant.")

    search_query = question if not code else f"{question}\n{code[:500]}"
    sources = retrieve_context(search_query, top_k=top_k, kb_dir=kb_dir)
    context_text = format_retrieved_context(sources)
    answer = answer_with_rag(question, context_text, code=code)

    return {
        "answer": answer,
        "sources": sources,
        "context_text": context_text,
    }
