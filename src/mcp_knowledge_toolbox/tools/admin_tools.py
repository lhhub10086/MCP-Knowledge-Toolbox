from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from ..core.chunker import TextChunker
from ..core.citation import CitationVerifier
from ..core.document_store import DocumentStore, sha256_file
from ..core.eval_reader import EvalReader
from ..core.indexer import BM25Index, HashingVectorIndex, SentenceTransformerVectorIndex
from ..core.parser import DocumentParser
from ..core.retriever import Retriever
from ..core.summarizer import Summarizer
from ..settings import Settings


def ok_error(error_type: str, message: str, suggestion: str = "") -> dict[str, Any]:
    return {"status": "error", "error_type": error_type, "message": message, "suggestion": suggestion}


@dataclass
class ToolboxContext:
    settings: Settings
    store: DocumentStore
    parser: DocumentParser
    chunker: TextChunker
    vector: HashingVectorIndex
    bm25: BM25Index
    retriever: Retriever
    verifier: CitationVerifier
    summarizer: Summarizer
    eval_reader: EvalReader
    started_at: float


def create_context(config_path: str | Path | None = None) -> ToolboxContext:
    settings = Settings.load(config_path)
    store = DocumentStore(settings.sqlite_path)
    provider = str(settings.retrieval.get("embedding_provider", "sentence-transformers"))
    model_name = str(settings.retrieval.get("embedding_model", "BAAI/bge-small-zh-v1.5"))
    if provider == "hashing":
        vector = HashingVectorIndex(settings.index_dir)
    else:
        vector = SentenceTransformerVectorIndex(settings.index_dir, model_name)
    bm25 = BM25Index(settings.index_dir)
    retriever = Retriever(store, vector, bm25, float(settings.retrieval.get("hybrid_alpha", 0.6)))
    return ToolboxContext(
        settings=settings,
        store=store,
        parser=DocumentParser(),
        chunker=TextChunker(int(settings.chunking.get("chunk_size", 800)), int(settings.chunking.get("chunk_overlap", 120))),
        vector=vector,
        bm25=bm25,
        retriever=retriever,
        verifier=CitationVerifier(store),
        summarizer=Summarizer(store),
        eval_reader=EvalReader(
            [
                settings.eval_dir,
                settings.project_root.parent / "docupilot-rag" / "data" / "eval",
                settings.project_root.parent / "docupilot-rag" / "data" / "eval_results",
            ]
        ),
        started_at=time.time(),
    )


def ensure_allowed(ctx: ToolboxContext, path: Path) -> tuple[bool, str]:
    resolved = path.resolve()
    for allowed in ctx.settings.allowed_paths:
        try:
            resolved.relative_to(allowed)
            return True, ""
        except ValueError:
            continue
    return False, f"path is outside allowed_paths: {path}"


def register_admin_tools(ctx: ToolboxContext) -> dict[str, Callable[..., dict[str, Any]]]:
    def list_documents(collection: str = "default") -> dict[str, Any]:
        docs = ctx.store.list_documents(collection)
        return {"collection": collection, "documents": docs}

    def delete_document(doc_id: str) -> dict[str, Any]:
        if not ctx.store.delete_document(doc_id):
            return ok_error("doc_not_found", f"doc_id not found: {doc_id}")
        ctx.retriever.rebuild()
        return {"status": "success", "doc_id": doc_id, "message": "document deleted"}

    def server_status() -> dict[str, Any]:
        counts = ctx.store.counts()
        return {
            "status": "running",
            **counts,
            "embedding_provider": getattr(ctx.vector, "active_provider", ctx.settings.retrieval.get("embedding_provider", "hashing")),
            "embedding_model": ctx.settings.retrieval.get("embedding_model", "BAAI/bge-small-zh-v1.5"),
            "embedding_fallback_reason": getattr(ctx.vector, "fallback_reason", ""),
            "vector_store": ctx.settings.retrieval.get("vector_store", "local-json"),
            "bm25_enabled": bool(ctx.settings.retrieval.get("enable_bm25", True)),
            "rerank_enabled": bool(ctx.settings.retrieval.get("enable_rerank", True)),
            "started_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ctx.started_at)),
            "uptime_seconds": round(time.time() - ctx.started_at, 2),
        }

    return {"list_documents": list_documents, "delete_document": delete_document, "server_status": server_status}
