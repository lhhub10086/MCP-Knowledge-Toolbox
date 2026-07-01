from __future__ import annotations

from typing import Any, Callable
from .admin_tools import ToolboxContext


def register_citation_tools(ctx: ToolboxContext) -> dict[str, Callable[..., dict[str, Any]]]:
    def verify_citation(answer: str, citations: list[str]) -> dict[str, Any]:
        return ctx.verifier.verify(answer, citations)

    return {"verify_citation": verify_citation}

