from __future__ import annotations

from typing import Any, Callable
from .admin_tools import ToolboxContext, ok_error


def register_read_tools(ctx: ToolboxContext) -> dict[str, Callable[..., dict[str, Any]]]:
    def read_chunk_neighbors(chunk_id: str, window_size: int = 2) -> dict[str, Any]:
        window = max(0, min(int(window_size), 5))
        chunks = ctx.store.neighbor_chunks(chunk_id, window)
        if chunks is None:
            return ok_error("chunk_not_found", f"chunk_id not found: {chunk_id}")
        center = ctx.store.get_chunk(chunk_id)
        return {
            "center_chunk_id": chunk_id,
            "neighbors": [
                {"chunk_id": c.chunk_id, "position": c.chunk_index - center.chunk_index, "text": c.text, "section": c.section, "page": c.page}
                for c in chunks
            ],
        }

    return {"read_chunk_neighbors": read_chunk_neighbors}

