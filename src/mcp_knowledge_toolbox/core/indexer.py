from __future__ import annotations

import json
import math
import re
import contextlib
import io
from pathlib import Path
from .document_store import Chunk

TOKEN_RE = re.compile(r"[\w]+", re.UNICODE)
SYNONYMS = {
    "vector": ["向量"],
    "retrieval": ["检索", "召回"],
    "search": ["检索"],
    "hybrid": ["融合", "混合"],
    "rerank": ["重排", "重新排序"],
    "citation": ["引用"],
}


def tokenize(text: str) -> list[str]:
    tokens = TOKEN_RE.findall(text.lower())
    if not tokens:
        tokens = [c for c in text.lower() if not c.isspace()]
    expanded = list(tokens)
    for token in tokens:
        expanded.extend(SYNONYMS.get(token, []))
    lowered = text.lower()
    for key, values in SYNONYMS.items():
        if any(value in lowered for value in values):
            expanded.append(key)
    return expanded


class HashingVectorIndex:
    def __init__(self, index_dir: Path, dimensions: int = 384) -> None:
        self.index_dir = index_dir
        self.path = index_dir / "vector_index.json"
        self.dimensions = dimensions
        self.vectors: dict[str, list[float]] = {}

    def embed(self, text: str) -> list[float]:
        vec = [0.0] * self.dimensions
        for token in tokenize(text):
            import hashlib

            digest = hashlib.md5(token.encode("utf-8")).hexdigest()
            idx = int(digest[:8], 16) % self.dimensions
            vec[idx] += 1.0
        norm = math.sqrt(sum(v * v for v in vec))
        return [v / norm for v in vec] if norm else vec

    def build(self, chunks: list[Chunk]) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.vectors = {c.chunk_id: self.embed(c.text) for c in chunks}
        self.path.write_text(json.dumps({"dimensions": self.dimensions, "vectors": self.vectors}), encoding="utf-8")

    def load(self) -> None:
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.dimensions = data.get("dimensions", self.dimensions)
            self.vectors = data.get("vectors", {})

    def score(self, query: str, chunks: list[Chunk]) -> dict[str, float]:
        if not self.vectors:
            self.load()
        q = self.embed(query)
        scores: dict[str, float] = {}
        for c in chunks:
            vec = self.vectors.get(c.chunk_id) or self.embed(c.text)
            scores[c.chunk_id] = sum(a * b for a, b in zip(q, vec))
        return scores


class SentenceTransformerVectorIndex:
    def __init__(self, index_dir: Path, model_name: str, fallback: HashingVectorIndex | None = None) -> None:
        self.index_dir = index_dir
        self.path = index_dir / "vector_index.json"
        self.model_name = model_name
        self.fallback = fallback or HashingVectorIndex(index_dir)
        self.vectors: dict[str, list[float]] = {}
        self.model = None
        self.active_provider = "sentence-transformers"
        self.fallback_reason = ""

    def _load_model(self):
        if self.model is not None:
            return self.model
        try:
            from sentence_transformers import SentenceTransformer

            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.model = SentenceTransformer(self.model_name, local_files_only=True)
            self.active_provider = "sentence-transformers"
            self.fallback_reason = ""
            return self.model
        except Exception as exc:
            self.active_provider = "hashing-fallback"
            self.fallback_reason = str(exc)
            return None

    def embed(self, text: str) -> list[float]:
        model = self._load_model()
        if model is None:
            return self.fallback.embed(text)
        vector = model.encode(text, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
        return vector.astype(float).tolist()

    def build(self, chunks: list[Chunk]) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.vectors = {c.chunk_id: self.embed(c.text) for c in chunks}
        payload = {
            "provider": self.active_provider,
            "model_name": self.model_name,
            "fallback_reason": self.fallback_reason,
            "vectors": self.vectors,
        }
        self.path.write_text(json.dumps(payload), encoding="utf-8")

    def load(self) -> None:
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.active_provider = data.get("provider", self.active_provider)
            self.fallback_reason = data.get("fallback_reason", "")
            self.vectors = data.get("vectors", {})

    def score(self, query: str, chunks: list[Chunk]) -> dict[str, float]:
        if not self.vectors:
            self.load()
        q = self.embed(query)
        scores: dict[str, float] = {}
        for c in chunks:
            vec = self.vectors.get(c.chunk_id) or self.embed(c.text)
            scores[c.chunk_id] = sum(a * b for a, b in zip(q, vec))
        return scores


class BM25Index:
    def __init__(self, index_dir: Path) -> None:
        self.index_dir = index_dir
        self.path = index_dir / "bm25_index.json"

    def build(self, chunks: list[Chunk]) -> None:
        data = {"chunk_ids": [c.chunk_id for c in chunks], "tokens": [tokenize(c.text) for c in chunks]}
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def score(self, query: str, chunks: list[Chunk]) -> dict[str, float]:
        q = tokenize(query)
        if not q:
            return {c.chunk_id: 0.0 for c in chunks}
        docs = [tokenize(c.text) for c in chunks]
        n = len(docs) or 1
        avgdl = sum(len(d) for d in docs) / n
        df = {term: sum(1 for d in docs if term in d) for term in set(q)}
        scores: dict[str, float] = {}
        for c, tokens in zip(chunks, docs):
            score = 0.0
            freqs = {t: tokens.count(t) for t in set(tokens)}
            for term in q:
                if term not in freqs:
                    continue
                idf = math.log(1 + (n - df.get(term, 0) + 0.5) / (df.get(term, 0) + 0.5))
                tf = freqs[term]
                denom = tf + 1.5 * (1 - 0.75 + 0.75 * len(tokens) / (avgdl or 1))
                score += idf * (tf * 2.5) / denom
            scores[c.chunk_id] = score
        return scores

    def rebuild_after_delete(self, chunks: list[Chunk]) -> None:
        self.build(chunks)
