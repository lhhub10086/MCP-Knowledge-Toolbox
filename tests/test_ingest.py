from __future__ import annotations


def test_ingest_txt(tools, clean_data):
    path = clean_data / "raw" / "a.txt"
    path.write_text("RAG retrieval flow uses chunks and citations.", encoding="utf-8")
    result = tools["ingest_file"]("data/raw/a.txt", collection="demo")
    assert result["status"] == "success"
    assert result["chunk_count"] >= 1


def test_ingest_markdown(tools, clean_data):
    path = clean_data / "raw" / "a.md"
    path.write_text("# Title\nRerank improves retrieval relevance.", encoding="utf-8")
    result = tools["ingest_file"]("data/raw/a.md", collection="demo")
    assert result["status"] == "success"
    assert result["file_name"] == "a.md"


def test_duplicate_ingest(tools, clean_data):
    path = clean_data / "raw" / "dup.txt"
    path.write_text("duplicate document", encoding="utf-8")
    first = tools["ingest_file"]("data/raw/dup.txt", collection="demo")
    second = tools["ingest_file"]("data/raw/dup.txt", collection="demo")
    assert first["doc_id"] == second["doc_id"]
    assert second["message"] == "file already indexed"


def test_missing_file(tools):
    result = tools["ingest_file"]("data/raw/missing.txt", collection="demo")
    assert result["status"] == "error"
    assert result["error_type"] == "file_not_found"

