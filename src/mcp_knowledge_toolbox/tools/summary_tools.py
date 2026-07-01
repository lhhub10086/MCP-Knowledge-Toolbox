from __future__ import annotations

from typing import Any, Callable
from .admin_tools import ToolboxContext, ok_error


def register_summary_tools(ctx: ToolboxContext) -> dict[str, Callable[..., dict[str, Any]]]:
    def summarize_document(doc_id: str, section: str | None = None, summary_type: str = "structured") -> dict[str, Any]:
        if summary_type not in {"short", "structured", "bullet"}:
            return ok_error("invalid_summary_type", "summary_type must be short, structured, or bullet")
        return ctx.summarizer.summarize(doc_id, section, summary_type)

    def query_table(doc_id: str, query: str) -> dict[str, Any]:
        if not ctx.store.get_document(doc_id):
            return ok_error("doc_not_found", f"doc_id not found: {doc_id}")
        terms = [t for t in query.lower().split() if t]
        matched = []
        for table in ctx.store.tables(doc_id):
            hay = f"{table.get('caption','')} {table.get('markdown','')}".lower()
            if not terms or any(t in hay for t in terms):
                matched.append(
                    {
                        "table_id": table["table_id"],
                        "page": table.get("page"),
                        "caption": table.get("caption", ""),
                        "answer": "matched table content; please inspect raw_table_markdown for exact value",
                        "raw_table_markdown": table.get("markdown", ""),
                    }
                )
        return {"doc_id": doc_id, "matched_tables": matched, "message": "" if matched else "no parsed markdown tables found or matched"}

    return {"summarize_document": summarize_document, "query_table": query_table}

