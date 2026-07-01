from __future__ import annotations

import re
from .document_store import DocumentStore
from .indexer import tokenize


def claims(answer: str) -> list[str]:
    parts = re.split(r"[。.!?\n]+", answer)
    return [p.strip() for p in parts if p.strip()]


class CitationVerifier:
    def __init__(self, store: DocumentStore) -> None:
        self.store = store

    def verify(self, answer: str, citations: list[str]) -> dict:
        evidence = []
        cited_text = []
        for chunk_id in citations:
            chunk = self.store.get_chunk(chunk_id)
            if not chunk:
                evidence.append({"chunk_id": chunk_id, "support_level": "missing", "reason": "chunk_id not found"})
                continue
            cited_text.append(chunk.text)
            a = set(tokenize(answer))
            c = set(tokenize(chunk.text))
            overlap = len(a & c) / max(1, len(a))
            level = "strong" if overlap >= 0.35 else "partial" if overlap >= 0.15 else "weak"
            evidence.append({"chunk_id": chunk_id, "support_level": level, "reason": f"keyword overlap={overlap:.2f}"})
        joined = " ".join(cited_text)
        unsupported = []
        for claim in claims(answer):
            q = set(tokenize(claim))
            t = set(tokenize(joined))
            if q and len(q & t) / len(q) < 0.15:
                unsupported.append(claim)
        confidence = 0.0
        if evidence:
            confidence = sum({"strong": 0.9, "partial": 0.55, "weak": 0.2, "missing": 0.0}.get(e["support_level"], 0.0) for e in evidence) / len(evidence)
        return {"supported": bool(evidence) and confidence >= 0.5 and not unsupported, "confidence": round(confidence, 2), "evidence": evidence, "unsupported_claims": unsupported}

