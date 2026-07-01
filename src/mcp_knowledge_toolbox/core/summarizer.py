from __future__ import annotations

from .document_store import DocumentStore


class Summarizer:
    def __init__(self, store: DocumentStore) -> None:
        self.store = store

    def summarize(self, doc_id: str, section: str | None = None, summary_type: str = "structured") -> dict:
        doc = self.store.get_document(doc_id)
        if not doc:
            return {"status": "error", "error_type": "doc_not_found", "message": f"doc_id not found: {doc_id}"}
        chunks = [c for c in self.store.chunks(doc["collection"]) if c.doc_id == doc_id and (not section or section in c.section)]
        basis = [c.chunk_id for c in chunks[:5]]
        text = " ".join(c.text for c in chunks)[:1600]
        if summary_type == "short":
            summary = text[:240]
        elif summary_type == "bullet":
            summary = [s.strip() for s in text.replace("。", ".").split(".")[:5] if s.strip()]
        else:
            summary = {"研究问题": text[:160], "方法": text[160:360], "数据": "", "结论": text[360:560], "不足": "未配置 LLM，当前为抽取式摘要。"}
        return {"doc_id": doc_id, "file_name": doc["file_name"], "section": section, "summary": summary, "basis_chunk_ids": basis}

