from __future__ import annotations

from typing import Any, Callable
from .admin_tools import ToolboxContext


def register_search_tools(ctx: ToolboxContext) -> dict[str, Callable[..., dict[str, Any]]]:
    def search_knowledge(query: str, collection: str = "default", top_k: int = 5, search_mode: str = "hybrid", use_rerank: bool = True) -> dict[str, Any]:
        if search_mode not in {"vector", "bm25", "hybrid"}:
            return {"status": "error", "error_type": "invalid_search_mode", "message": "search_mode must be vector, bm25, or hybrid"}
        results = ctx.retriever.search(query, collection, max(1, min(int(top_k), 20)), search_mode, use_rerank)
        return {
            "query": query,
            "search_mode": search_mode,
            "results": [r.to_result() for r in results],
            "message": "" if results else "no results found",
        }

    return {"search_knowledge": search_knowledge}

