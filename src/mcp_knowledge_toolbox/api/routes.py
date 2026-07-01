from __future__ import annotations

from mcp_knowledge_toolbox.server import build_tool_registry


def register_routes(app) -> None:
    tools = build_tool_registry("configs/default.yaml")

    @app.get("/status")
    def status():
        return tools["server_status"]()

    @app.get("/tools")
    def list_tools():
        return {"tools": list(tools)}

