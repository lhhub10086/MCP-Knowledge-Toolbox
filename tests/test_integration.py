from __future__ import annotations

import json


def test_persistence_across_registry_rebuild(ingested):
    from mcp_knowledge_toolbox.server import build_tool_registry

    fresh = build_tool_registry("configs/default.yaml")
    docs = fresh["list_documents"](collection="demo")["documents"]
    assert len(docs) >= 2
    result = fresh["search_knowledge"]("rerank", collection="demo", search_mode="hybrid")
    assert result["results"]


def test_delete_document_syncs_metadata_and_index(ingested):
    docs = ingested["list_documents"](collection="demo")["documents"]
    target = docs[0]
    delete = ingested["delete_document"](target["doc_id"])
    assert delete["status"] == "success"
    remaining = ingested["list_documents"](collection="demo")["documents"]
    assert all(d["doc_id"] != target["doc_id"] for d in remaining)
    search = ingested["search_knowledge"](target["file_name"], collection="demo", search_mode="hybrid")
    assert all(r["doc_id"] != target["doc_id"] for r in search["results"])


def test_delete_missing_document_returns_error(ingested):
    result = ingested["delete_document"]("doc_missing")
    assert result["status"] == "error"
    assert result["error_type"] == "doc_not_found"


def test_search_modes_are_comparable(ingested):
    query = "rerank hybrid BM25"
    outputs = {
        mode: ingested["search_knowledge"](query, collection="demo", search_mode=mode, top_k=3)["results"]
        for mode in ["vector", "bm25", "hybrid"]
    }
    assert set(outputs) == {"vector", "bm25", "hybrid"}
    assert all(isinstance(v, list) for v in outputs.values())
    assert any(outputs.values())


def test_summarize_document_returns_basis_chunks(ingested):
    doc = ingested["list_documents"](collection="demo")["documents"][0]
    result = ingested["summarize_document"](doc_id=doc["doc_id"], summary_type="structured")
    assert result["basis_chunk_ids"]


def test_query_table_matches_markdown_table(tools, clean_data):
    table_doc = clean_data / "raw" / "table.md"
    table_doc.write_text("# Results\n| model | accuracy |\n| --- | --- |\n| baseline | 82.3% |\n", encoding="utf-8")
    ingest = tools["ingest_file"]("data/raw/table.md", collection="demo")
    result = tools["query_table"](doc_id=ingest["doc_id"], query="baseline accuracy")
    assert result["matched_tables"]


def test_read_neighbors_window_is_capped(ingested):
    result = ingested["search_knowledge"]("rerank", collection="demo")
    chunk_id = result["results"][0]["chunk_id"]
    neighbors = ingested["read_chunk_neighbors"](chunk_id=chunk_id, window_size=99)
    assert len(neighbors["neighbors"]) <= 11


def test_status_counts_collections(ingested):
    status = ingested["server_status"]()
    assert "demo" in status["collections"]
    assert status["document_count"] >= 2

