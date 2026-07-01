from __future__ import annotations

import json
import sys

from mcp_knowledge_toolbox.clients.mcp_stdio_client_demo import MCPStdioClient


def _structured(response):
    return response["result"]["structuredContent"]


def test_mcp_stdio_initialize_and_tools_list(clean_data):
    client = MCPStdioClient(sys.executable)
    try:
        init = client.initialize()
        assert init["result"]["serverInfo"]["name"] == "mcp-knowledge-toolbox"
        tools = client.list_tools()
        names = {tool["name"] for tool in tools["result"]["tools"]}
        assert "search_knowledge" in names
        assert len(names) >= 8
    finally:
        client.close()


def test_mcp_stdio_calls_three_tools(clean_data):
    raw = clean_data / "raw" / "stdio.md"
    raw.write_text("# MCP\nMCP stdio client 调用 ingest_file、search_knowledge 和 server_status。\n", encoding="utf-8")
    client = MCPStdioClient(sys.executable)
    try:
        client.initialize()
        ingest = _structured(client.call_tool("ingest_file", {"file_path": "data/raw/stdio.md", "collection": "stdio"}))
        assert ingest["status"] == "success"
        search = _structured(client.call_tool("search_knowledge", {"query": "MCP stdio", "collection": "stdio", "search_mode": "hybrid"}))
        assert search["results"]
        status = _structured(client.call_tool("server_status", {}))
        assert status["status"] == "running"
    finally:
        client.close()

