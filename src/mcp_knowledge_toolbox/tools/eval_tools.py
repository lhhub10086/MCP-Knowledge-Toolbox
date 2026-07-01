from __future__ import annotations

from typing import Any, Callable
from .admin_tools import ToolboxContext


def register_eval_tools(ctx: ToolboxContext) -> dict[str, Callable[..., dict[str, Any]]]:
    def get_eval_report(collection: str = "default", report_type: str = "summary") -> dict[str, Any]:
        return ctx.eval_reader.read(collection, report_type)

    return {"get_eval_report": get_eval_report}

