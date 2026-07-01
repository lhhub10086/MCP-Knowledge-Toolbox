from __future__ import annotations

from pathlib import Path

from mcp_knowledge_toolbox.core.indexer import HashingVectorIndex, SentenceTransformerVectorIndex


def test_sentence_transformer_index_declares_real_provider(project_root):
    index = SentenceTransformerVectorIndex(project_root / "data" / "index", "BAAI/bge-small-zh-v1.5")
    assert index.model_name == "BAAI/bge-small-zh-v1.5"
    assert index.active_provider == "sentence-transformers"


def test_sentence_transformer_falls_back_when_model_unavailable(project_root):
    index = SentenceTransformerVectorIndex(project_root / "data" / "index", "not-a-real-local-model")
    vector = index.embed("RAG vector retrieval")
    assert vector
    assert index.active_provider == "hashing-fallback"
    assert index.fallback_reason


def test_hashing_vector_is_deterministic(project_root):
    index = HashingVectorIndex(project_root / "data" / "index")
    assert index.embed("same text") == index.embed("same text")


def test_server_status_exposes_embedding_provider(ingested):
    status = ingested["server_status"]()
    assert "embedding_provider" in status
    assert "embedding_model" in status

