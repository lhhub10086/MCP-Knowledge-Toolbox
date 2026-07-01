from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from mcp_knowledge_toolbox.server import build_tool_registry


def main() -> None:
    tools = build_tool_registry("configs/default.yaml")
    question = input("请输入问题: ").strip() or "请问文档中 RAG 的检索流程是什么？"
    search = tools["search_knowledge"](query=question, collection="demo", top_k=3, search_mode="hybrid", use_rerank=True)
    results = search.get("results", [])
    answer = "未检索到相关内容。"
    citations = []
    if results:
        answer = results[0]["text"][:300]
        citations = [r["chunk_id"] for r in results]
    print(f"answer: {answer}")
    print("citations:")
    for r in results:
        print(f"- {r['file_name']} / {r['section']} / {r['chunk_id']}")
    if citations:
        print("citation_check:")
        print(tools["verify_citation"](answer=answer, citations=citations))


if __name__ == "__main__":
    main()
