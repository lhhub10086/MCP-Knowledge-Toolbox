from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mcp_knowledge_toolbox.server import build_tool_registry


QUERY_TEMPLATES = [
    ("RAG architecture", "rag_architecture", "How does rerank improve RAG retrieval relevance?"),
    ("MCP tooling", "mcp_tooling", "Which MCP stdio methods expose local knowledge tools?"),
    ("Citation verification", "citation_eval", "How does citation verification detect unsupported claims?"),
    ("Table query", "table_report", "Where can baseline accuracy be found in table query documents?"),
    ("Operations guide", "operations_guide", "What steps are included in the acceptance workflow?"),
    ("Security policy", "security_policy", "How does the toolbox restrict unsafe file access?"),
    ("Metadata store", "metadata_store", "What metadata is stored in SQLite?"),
    ("Hybrid search", "hybrid_search", "How is hybrid score computed from vector and bm25 scores?"),
    ("Delete synchronization", "delete_sync", "What happens to indexes after delete_document?"),
    ("Evaluation workflow", "eval_workflow", "Which metrics are reported by retrieval evaluation?"),
]


def build_qa(tools: dict, collection: str, output: Path, count: int = 50) -> list[dict]:
    docs = tools["list_documents"](collection=collection)["documents"]
    samples: list[dict] = []
    for i in range(count):
        title, slug, question = QUERY_TEMPLATES[i % len(QUERY_TEMPLATES)]
        candidates = [d for d in docs if slug in d["file_name"]]
        if not candidates:
            continue
        doc = candidates[i % len(candidates)]
        samples.append(
            {
                "id": f"demo_q{i + 1:03d}",
                "question": f"{question} Sample {i + 1}.",
                "expected_file": doc["file_name"],
                "expected_doc_id": doc["doc_id"],
                "topic": title,
            }
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(json.dumps(s, ensure_ascii=False) for s in samples) + "\n", encoding="utf-8")
    return samples


def reciprocal_rank(results: list[dict], expected_doc_id: str) -> float:
    for idx, result in enumerate(results, 1):
        if result["doc_id"] == expected_doc_id:
            return 1.0 / idx
    return 0.0


def evaluate_strategy(tools: dict, samples: list[dict], collection: str, name: str, search_mode: str, use_rerank: bool) -> dict:
    hit3 = 0
    hit5 = 0
    rr: list[float] = []
    latencies: list[float] = []
    for sample in samples:
        start = time.perf_counter()
        result = tools["search_knowledge"](
            query=sample["question"],
            collection=collection,
            top_k=5,
            search_mode=search_mode,
            use_rerank=use_rerank,
        )
        latencies.append((time.perf_counter() - start) * 1000)
        results = result.get("results", [])
        top3 = results[:3]
        if any(r["doc_id"] == sample["expected_doc_id"] for r in top3):
            hit3 += 1
        if any(r["doc_id"] == sample["expected_doc_id"] for r in results[:5]):
            hit5 += 1
        rr.append(reciprocal_rank(results, sample["expected_doc_id"]))
    total = max(1, len(samples))
    return {
        "strategy": name,
        "search_mode": search_mode,
        "use_rerank": use_rerank,
        "samples": len(samples),
        "hit_at_3": hit3 / total,
        "hit_at_5": hit5 / total,
        "mrr": sum(rr) / total,
        "avg_latency_ms": statistics.mean(latencies) if latencies else 0.0,
    }


def write_report(path: Path, rows: list[dict], qa_path: Path) -> None:
    best = max(rows, key=lambda r: (r["hit_at_5"], r["mrr"])) if rows else None
    lines = [
        "# Retrieval Evaluation Report",
        "",
        f"QA file: `{qa_path.as_posix()}`",
        "",
        "| Strategy | Hit@3 | Hit@5 | MRR | Avg Latency (ms) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        lines.append(
            f"| {row['strategy']} | {row['hit_at_3']:.3f} | {row['hit_at_5']:.3f} | {row['mrr']:.3f} | {row['avg_latency_ms']:.2f} |"
        )
    lines.extend(["", "## Analysis", ""])
    if best:
        lines.append(f"Best observed strategy by Hit@5/MRR: `{best['strategy']}`.")
    hybrid = next((r for r in rows if r["strategy"] == "hybrid"), None)
    rerank = next((r for r in rows if r["strategy"] == "hybrid_rerank"), None)
    if hybrid and rerank:
        delta = rerank["mrr"] - hybrid["mrr"]
        lines.append(f"Hybrid + rerank MRR delta vs hybrid: `{delta:.3f}`.")
        if delta <= 0.01:
            lines.append(
                "No obvious rerank gain was observed. The demo corpus is synthetic and repetitive by topic, so first-stage retrieval already ranks many expected documents at the top."
            )
        else:
            lines.append("Rerank improved ranking on this demo set, likely by rewarding direct keyword overlap with the question.")
    lines.append("These metrics are measured on the local demo corpus and should not be reported as production retrieval quality.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--collection", default="demo")
    parser.add_argument("--qa-file", default="data/eval/demo_qa.jsonl")
    parser.add_argument("--report", default="docs/retrieval_eval_report.md")
    args = parser.parse_args()
    tools = build_tool_registry("configs/default.yaml")
    qa_path = ROOT / args.qa_file
    samples = build_qa(tools, args.collection, qa_path, 50)
    rows = [
        evaluate_strategy(tools, samples, args.collection, "bm25", "bm25", False),
        evaluate_strategy(tools, samples, args.collection, "vector", "vector", False),
        evaluate_strategy(tools, samples, args.collection, "hybrid", "hybrid", False),
        evaluate_strategy(tools, samples, args.collection, "hybrid_rerank", "hybrid", True),
    ]
    write_report(ROOT / args.report, rows, qa_path.relative_to(ROOT))
    print(json.dumps({"qa_count": len(samples), "rows": rows}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

