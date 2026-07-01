from __future__ import annotations


def test_citation_supported(ingested):
    result = ingested["search_knowledge"]("rerank 用于重新排序", collection="demo")
    chunk_id = result["results"][0]["chunk_id"]
    check = ingested["verify_citation"]("rerank 用于重新排序候选 chunk", [chunk_id])
    assert check["supported"] is True
    assert check["evidence"]


def test_citation_unsupported(ingested):
    result = ingested["search_knowledge"]("rerank", collection="demo")
    chunk_id = result["results"][0]["chunk_id"]
    check = ingested["verify_citation"]("火星土壤适合种植香蕉", [chunk_id])
    assert check["supported"] is False
    assert check["unsupported_claims"]

