from __future__ import annotations

import argparse
import inspect
import json
import os
import sys
from typing import Any, Callable

from .logging_config import configure_logging
from .tools.admin_tools import create_context, register_admin_tools
from .tools.citation_tools import register_citation_tools
from .tools.eval_tools import register_eval_tools
from .tools.ingest_tools import register_ingest_tools
from .tools.read_tools import register_read_tools
from .tools.search_tools import register_search_tools
from .tools.summary_tools import register_summary_tools


def build_tool_registry(config_path: str | None = None) -> dict[str, Callable[..., dict[str, Any]]]:
    ctx = create_context(config_path)
    registry: dict[str, Callable[..., dict[str, Any]]] = {}
    for group in (
        register_ingest_tools,
        register_search_tools,
        register_read_tools,
        register_summary_tools,
        register_citation_tools,
        register_eval_tools,
        register_admin_tools,
    ):
        registry.update(group(ctx))
    return registry


def tool_schemas(registry: dict[str, Callable[..., Any]]) -> list[dict[str, Any]]:
    schemas = []
    for name, fn in registry.items():
        sig = inspect.signature(fn)
        props = {}
        required = []
        for param_name, param in sig.parameters.items():
            props[param_name] = {"title": param_name, "type": "string"}
            if param.annotation in {int, "int"}:
                props[param_name]["type"] = "integer"
            elif param.annotation in {bool, "bool"}:
                props[param_name]["type"] = "boolean"
            elif "list" in str(param.annotation):
                props[param_name]["type"] = "array"
            if param.default is inspect._empty:
                required.append(param_name)
        schemas.append({"name": name, "description": (fn.__doc__ or name).strip(), "inputSchema": {"type": "object", "properties": props, "required": required}})
    return schemas


def run_stdio(config_path: str | None = None) -> None:
    configure_logging("INFO")
    registry = build_tool_registry(config_path)
    if os.getenv("MKT_FORCE_MINIMAL_MCP") == "1":
        run_minimal_mcp_stdio(registry)
        return
    try:
        from mcp.server.fastmcp import FastMCP

        mcp = FastMCP("mcp-knowledge-toolbox")
        for name, fn in registry.items():
            mcp.tool(name=name)(fn)
        mcp.run()
    except Exception:
        print("MCP SDK unavailable; using built-in MCP JSON-RPC stdio transport.", file=sys.stderr, flush=True)
        run_minimal_mcp_stdio(registry)


def _reply(req_id: Any, result: Any) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": result}, ensure_ascii=True)


def _error(req_id: Any, code: int, message: str) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}, ensure_ascii=True)


def run_minimal_mcp_stdio(registry: dict[str, Callable[..., dict[str, Any]]]) -> None:
    schemas = tool_schemas(registry)
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            req = json.loads(line)
            method = req.get("method")
            req_id = req.get("id")
            params = req.get("params") or {}
            if method == "initialize":
                result = {
                    "protocolVersion": params.get("protocolVersion", "2024-11-05"),
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "mcp-knowledge-toolbox", "version": "0.1.0"},
                }
                print(_reply(req_id, result), flush=True)
            elif method == "notifications/initialized":
                continue
            elif method == "tools/list":
                print(_reply(req_id, {"tools": schemas}), flush=True)
            elif method == "tools/call":
                name = params.get("name")
                args = params.get("arguments") or {}
                if name not in registry:
                    print(_error(req_id, -32602, f"unknown tool: {name}"), flush=True)
                    continue
                result = registry[name](**args)
                print(_reply(req_id, {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=True)}], "structuredContent": result}), flush=True)
            else:
                print(_error(req_id, -32601, f"method not found: {method}"), flush=True)
        except Exception as exc:
            print(_error(None, -32603, str(exc)), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--list-tools", action="store_true")
    args = parser.parse_args()
    if args.list_tools:
        registry = build_tool_registry(args.config)
        print(json.dumps(tool_schemas(registry), ensure_ascii=False, indent=2))
        return
    run_stdio(args.config)


if __name__ == "__main__":
    main()
