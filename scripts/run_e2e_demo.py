from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mcp_knowledge_toolbox.clients.mcp_stdio_client_demo import MCPStdioClient


def structured(response: dict) -> dict:
    return response["result"]["structuredContent"]


def compact(obj: dict, limit: int = 1800) -> str:
    text = json.dumps(obj, ensure_ascii=False, indent=2)
    return text if len(text) <= limit else text[:limit] + "\n..."


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--collection", default="e2e")
    parser.add_argument("--input", default="data/raw")
    parser.add_argument("--output", default="docs/e2e_demo_log.md")
    args = parser.parse_args()
    client = MCPStdioClient(sys.executable)
    lines: list[str] = ["# End-to-End MCP Demo Log", ""]
    try:
        lines.append("## Start MCP Server")
        lines.append("Command: `python scripts/run_mcp_server.py --config configs/default.yaml` via stdio subprocess.")
        init = client.initialize()
        lines.append("## stdio client initialize")
        lines.append("```json")
        lines.append(compact(init))
        lines.append("```")

        tools = client.list_tools()
        lines.append("## tools/list")
        lines.append(f"Tools returned: {len(tools['result']['tools'])}")
        lines.append("```json")
        lines.append(compact({"tools": [t["name"] for t in tools["result"]["tools"]]}))
        lines.append("```")

        ingest = client.call_tool("ingest_folder", {"folder_path": args.input, "collection": args.collection, "recursive": True, "file_types": ["md", "txt", "pdf", "docx"]})
        ingest_data = structured(ingest)
        lines.append("## tools/call ingest_folder")
        lines.append("```json")
        lines.append(compact(ingest_data))
        lines.append("```")

        docs = client.call_tool("list_documents", {"collection": args.collection})
        docs_data = structured(docs)
        docs_summary = {
            "collection": docs_data.get("collection"),
            "documents": [
                {
                    "doc_id": doc.get("doc_id"),
                    "file_name": doc.get("file_name"),
                    "file_type": doc.get("file_type"),
                    "chunk_count": doc.get("chunk_count"),
                }
                for doc in docs_data.get("documents", [])
            ],
        }
        lines.append("## tools/call list_documents")
        lines.append(f"Document count: {len(docs_data.get('documents', []))}")
        lines.append("```json")
        lines.append(compact(docs_summary))
        lines.append("```")

        search = client.call_tool("search_knowledge", {"query": "How does rerank improve RAG retrieval relevance?", "collection": args.collection, "search_mode": "hybrid", "top_k": 3, "use_rerank": True})
        search_data = structured(search)
        lines.append("## tools/call search_knowledge")
        lines.append("```json")
        lines.append(compact(search_data))
        lines.append("```")

        first = search_data["results"][0]
        neighbors = client.call_tool("read_chunk_neighbors", {"chunk_id": first["chunk_id"], "window_size": 1})
        neighbors_data = structured(neighbors)
        lines.append("## tools/call read_chunk_neighbors")
        lines.append("```json")
        lines.append(compact(neighbors_data))
        lines.append("```")

        answer = (
            "Rerank improves RAG retrieval relevance by reordering candidate chunks after first-stage retrieval, "
            f"so the final context is more relevant. [{first['file_name']} / {first['section']} / {first['chunk_id']}]"
        )
        verify = client.call_tool("verify_citation", {"answer": answer, "citations": [r["chunk_id"] for r in search_data["results"][:2]]})
        verify_data = structured(verify)
        lines.append("## tools/call verify_citation")
        lines.append("```json")
        lines.append(compact(verify_data))
        lines.append("```")

        lines.append("## Final Answer With Citations")
        lines.append(answer)
        lines.append("")
        lines.append("Citations:")
        for result in search_data["results"][:2]:
            lines.append(f"- {result['file_name']} / {result['section']} / {result['chunk_id']}")
        lines.append("")
        lines.append(f"Citation supported: `{verify_data.get('supported')}`, confidence: `{verify_data.get('confidence')}`")
    finally:
        client.close()
    out = ROOT / args.output
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
