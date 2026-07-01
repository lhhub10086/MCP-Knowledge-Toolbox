from __future__ import annotations

from .document_store import Chunk
from .indexer import tokenize


class SimpleReranker:
    def rerank(self, query: str, chunks: list[Chunk]) -> list[Chunk]:
        q = set(tokenize(query))
        for c in chunks:
            terms = set(tokenize(c.text))
            overlap = len(q & terms) / max(1, len(q))
            c.rerank_score = 0.7 * c.score + 0.3 * overlap
            c.score = c.rerank_score
        return sorted(chunks, key=lambda c: c.score, reverse=True)

