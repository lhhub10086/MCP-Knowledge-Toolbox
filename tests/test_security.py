from __future__ import annotations


def test_path_whitelist_blocks_parent_file(tools):
    result = tools["ingest_file"]("../docupilot-rag/README.md", collection="demo")
    assert result["status"] == "error"
    assert result["error_type"] == "path_not_allowed"


def test_unsupported_file_type(tools, clean_data):
    path = clean_data / "raw" / "bad.exe"
    path.write_text("not a document", encoding="utf-8")
    result = tools["ingest_file"]("data/raw/bad.exe", collection="demo")
    assert result["status"] == "error"
    assert result["error_type"] == "unsupported_file_type"


def test_folder_not_found(tools):
    result = tools["ingest_folder"]("data/raw/missing_folder", collection="demo")
    assert result["status"] == "error"
    assert result["error_type"] == "folder_not_found"

