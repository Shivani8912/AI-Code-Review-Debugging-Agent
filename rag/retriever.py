"""Lightweight TF-IDF + cosine similarity retriever built with stdlib and NumPy."""

import math
import re
from collections import Counter

import numpy as np

_TOKEN_RE = re.compile(r"[a-z0-9_]+")
_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "is", "it", "of", "on", "or", "that", "the", "this", "to", "with",
}


def tokenize(text):
    """Lowercase alphanumeric/underscore tokenizer with minimal stopword filtering."""
    tokens = _TOKEN_RE.findall((text or "").lower())
    return [tok for tok in tokens if len(tok) > 1 and tok not in _STOPWORDS]


class TFIDFRetriever:
    """In-memory TF-IDF cosine-similarity retriever over text chunks."""

    def __init__(self, chunks):
        self.chunks = list(chunks or [])
        self.vocab = {}
        self.idf = np.array([], dtype=np.float64)
        self.matrix = np.zeros((0, 0), dtype=np.float64)
        self._build_index()

    def _build_index(self):
        if not self.chunks:
            return

        tokenized = [
            tokenize(f"{chunk.get('title', '')} {chunk.get('text', '')}")
            for chunk in self.chunks
        ]

        doc_freq = Counter()
        for tokens in tokenized:
            for token in set(tokens):
                doc_freq[token] += 1

        terms = sorted(doc_freq.keys())
        if not terms:
            return

        self.vocab = {term: idx for idx, term in enumerate(terms)}
        num_docs = len(tokenized)
        self.idf = np.array(
            [math.log((1 + num_docs) / (1 + doc_freq[term])) + 1.0 for term in terms],
            dtype=np.float64,
        )

        matrix = np.zeros((num_docs, len(terms)), dtype=np.float64)
        for doc_idx, tokens in enumerate(tokenized):
            if not tokens:
                continue
            counts = Counter(tokens)
            total = len(tokens)
            for term, count in counts.items():
                term_idx = self.vocab[term]
                matrix[doc_idx, term_idx] = (count / total) * self.idf[term_idx]

            norm = np.linalg.norm(matrix[doc_idx])
            if norm > 0:
                matrix[doc_idx] /= norm

        self.matrix = matrix

    def search(self, query, top_k=3):
        """Return top_k matching chunks with cosine similarity scores."""
        if not self.chunks or self.matrix.size == 0 or top_k <= 0:
            return []

        tokens = tokenize(query)
        if not tokens:
            return []

        counts = Counter(tok for tok in tokens if tok in self.vocab)
        if not counts:
            return []

        qvec = np.zeros(len(self.vocab), dtype=np.float64)
        total = sum(counts.values())
        for term, count in counts.items():
            idx = self.vocab[term]
            qvec[idx] = (count / total) * self.idf[idx]

        qnorm = np.linalg.norm(qvec)
        if qnorm == 0:
            return []
        qvec /= qnorm

        scores = self.matrix @ qvec
        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            score = float(scores[idx])
            if score <= 0:
                continue
            item = dict(self.chunks[idx])
            item["score"] = round(score, 4)
            results.append(item)
        return results
