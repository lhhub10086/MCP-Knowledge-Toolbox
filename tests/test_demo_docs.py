from __future__ import annotations

from scripts.ingest_demo_docs import ensure_samples


def test_demo_docs_generate_at_least_five_files(clean_data):
    ensure_samples(clean_data / "raw")
    files = list((clean_data / "raw").glob("*"))
    assert len(files) >= 5


def test_demo_docs_ingest_to_100_chunks(tools, clean_data):
    ensure_samples(clean_data / "raw")
    result = tools["ingest_folder"]("data/raw", collection="demo", recursive=True, file_types=["md", "txt"])
    assert result["success_count"] >= 5
    assert result["chunks"] >= 100

