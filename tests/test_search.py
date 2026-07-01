from __future__ import annotations


def test_vector_search(ingested):
    result = ingested["search_knowledge"]("vector retrieval", collection="demo", search_mode="vector", top_k=2)
    assert result["results"]


def test_bm25_search(ingested):
    result = ingested["search_knowledge"]("rerank", collection="demo", search_mode="bm25", top_k=2)
    assert result["results"]


def test_hybrid_search(ingested):
    result = ingested["search_knowledge"]("BM25 hybrid rerank", collection="demo", search_mode="hybrid", top_k=2)
    assert result["results"][0]["chunk_id"]
    assert "score" in result["results"][0]


def test_no_results(ingested):
    result = ingested["search_knowledge"]("zzzzzzzzzz", collection="demo", search_mode="bm25", top_k=2)
    assert result["results"] == []
    assert result["message"] == "no results found"

