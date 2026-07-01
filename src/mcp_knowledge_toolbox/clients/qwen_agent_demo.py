from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from mcp_knowledge_toolbox.server import build_tool_registry


EXAMPLES = [
    "请总结这篇文档的主要方法，并给出引用来源。",
    "文档中提到的 rerank 有什么作用？",
    "表格中 baseline 的 accuracy 是多少？",
    "这个回答是否被引用片段支持？",
    "请列出当前知识库里有哪些文档。",
]


def run_demo(question: str | None = None, collection: str = "demo") -> dict:
    tools = build_tool_registry("configs/default.yaml")
    q = question or EXAMPLES[1]
    called = []
    if "列出" in q and "文档" in q:
        called.append("list_documents")
        docs = tools["list_documents"](collection=collection)
        final = "当前知识库文档：" + "、".join(d["file_name"] for d in docs.get("documents", []))
        citations = []
        check = {"supported": True, "confidence": 1.0, "evidence": [], "unsupported_claims": []}
    elif "表格" in q or "accuracy" in q.lower():
        called.append("list_documents")
        docs = tools["list_documents"](collection=collection).get("documents", [])
        if docs:
            called.append("query_table")
            table = tools["query_table"](doc_id=docs[0]["doc_id"], query=q)
            final = str(table.get("matched_tables", table.get("message")))
        else:
            final = "当前没有可查询文档。"
        citations = []
        check = {"supported": False, "confidence": 0, "evidence": [], "unsupported_claims": [final]}
    else:
        called.append("search_knowledge")
        search = tools["search_knowledge"](query=q, collection=collection, top_k=3, search_mode="hybrid", use_rerank=True)
        results = search.get("results", [])
        citations = [r["chunk_id"] for r in results]
        if results:
            called.append("read_chunk_neighbors")
            tools["read_chunk_neighbors"](chunk_id=results[0]["chunk_id"], window_size=1)
            final = results[0]["text"][:400]
        else:
            final = "未检索到相关内容。"
        called.append("verify_citation")
        check = tools["verify_citation"](answer=final, citations=citations)
    return {"用户问题": q, "调用工具": called, "最终回答": final, "引用来源": citations, "引用校验": check}


def main() -> None:
    question = input("用户问题: ").strip() or EXAMPLES[1]
    result = run_demo(question)
    print("用户问题：")
    print(result["用户问题"])
    print("\n调用工具：")
    for i, name in enumerate(result["调用工具"], 1):
        print(f"{i}. {name}")
    print("\n最终回答：")
    print(result["最终回答"])
    print("\n引用来源：")
    for c in result["引用来源"]:
        print(f"- {c}")
    print("\n引用校验：")
    check = result["引用校验"]
    print(f"supported = {check.get('supported')}")
    print(f"confidence = {check.get('confidence')}")


if __name__ == "__main__":
    main()
