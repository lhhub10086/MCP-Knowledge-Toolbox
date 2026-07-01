from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from mcp_knowledge_toolbox.server import build_tool_registry


@pytest.fixture()
def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


@pytest.fixture()
def clean_data(project_root: Path):
    data = project_root / "data"
    if data.exists():
        shutil.rmtree(data)
    (data / "raw").mkdir(parents=True)
    (data / "parsed").mkdir(parents=True)
    (data / "index").mkdir(parents=True)
    (data / "eval").mkdir(parents=True)
    yield data


@pytest.fixture()
def tools(clean_data):
    return build_tool_registry("configs/default.yaml")


@pytest.fixture()
def ingested(tools, clean_data):
    raw = clean_data / "raw"
    (raw / "rag.md").write_text("# RAG\nRAG 使用向量检索、BM25 检索和 hybrid 融合。rerank 用于重新排序候选 chunk。\n", encoding="utf-8")
    (raw / "notes.txt").write_text("baseline accuracy is 82.3 percent. citation verification checks whether answer claims are supported.", encoding="utf-8")
    tools["ingest_file"]("data/raw/rag.md", collection="demo")
    tools["ingest_file"]("data/raw/notes.txt", collection="demo")
    return tools

