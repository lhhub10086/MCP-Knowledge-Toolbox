from __future__ import annotations

from .document_store import Chunk, DocumentStore
from .indexer import BM25Index, HashingVectorIndex
from .reranker import SimpleReranker


def normalize(scores: dict[str, float]) -> dict[str, float]:
    if not scores:
        return {}
    lo, hi = min(scores.values()), max(scores.values())
    if hi == lo:
        return {k: (1.0 if v > 0 else 0.0) for k, v in scores.items()}
    return {k: (v - lo) / (hi - lo) for k, v in scores.items()}


class Retriever:
    def __init__(self, store: DocumentStore, vector: HashingVectorIndex, bm25: BM25Index, alpha: float = 0.6) -> None:
        self.store = store
        self.vector = vector
        self.bm25 = bm25
        self.alpha = alpha
        self.reranker = SimpleReranker()

    def rebuild(self, collection: str | None = None) -> dict[str, int]:
        chunks = self.store.chunks(collection)
        self.vector.build(chunks)
        self.bm25.build(chunks)
        return {"documents": len(self.store.list_documents(collection)), "chunks": len(chunks)}

    def search(self, query: str, collection: str = "default", top_k: int = 5, search_mode: str = "hybrid", use_rerank: bool = True) -> list[Chunk]:
        chunks = self.store.chunks(collection)
        if not chunks:
            return []
        vector_scores = normalize(self.vector.score(query, chunks))
        bm25_scores = normalize(self.bm25.score(query, chunks))
        for c in chunks:
            c.vector_score = vector_scores.get(c.chunk_id, 0.0)
            c.bm25_score = bm25_scores.get(c.chunk_id, 0.0)
            if search_mode == "vector":
                c.score = c.vector_score
            elif search_mode == "bm25":
                c.score = c.bm25_score
            else:
                c.score = self.alpha * c.vector_score + (1 - self.alpha) * c.bm25_score
        ranked = sorted([c for c in chunks if c.score > 0], key=lambda c: c.score, reverse=True)[: max(top_k * 3, top_k)]
        if use_rerank and ranked:
            ranked = self.reranker.rerank(query, ranked)
        return ranked[:top_k]

