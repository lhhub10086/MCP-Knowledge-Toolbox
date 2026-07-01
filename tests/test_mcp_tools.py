from __future__ import annotations

from mcp_knowledge_toolbox.server import tool_schemas


def test_tools_registered(tools):
    assert len(tools) >= 8
    for name in ["ingest_file", "ingest_folder", "search_knowledge", "read_chunk_neighbors", "verify_citation", "server_status"]:
        assert name in tools


def test_tool_schema_format(tools):
    schemas = tool_schemas(tools)
    assert schemas
    assert all("name" in s and "inputSchema" in s for s in schemas)


def test_server_status(ingested):
    status = ingested["server_status"]()
    assert status["status"] == "running"
    assert status["document_count"] >= 2
    assert status["chunk_count"] >= 2


def test_read_neighbors(ingested):
    result = ingested["search_knowledge"]("rerank", collection="demo")
    chunk_id = result["results"][0]["chunk_id"]
    neighbors = ingested["read_chunk_neighbors"](chunk_id=chunk_id, window_size=2)
    assert neighbors["center_chunk_id"] == chunk_id
    assert neighbors["neighbors"]

