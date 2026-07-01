from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mcp_knowledge_toolbox.server import build_tool_registry


TOPICS = [
    ("rag_architecture", "RAG architecture", "RAG uses parsing, chunking, vector retrieval, BM25 retrieval, hybrid fusion, and rerank. Rerank reorders candidate chunks to improve final context relevance."),
    ("mcp_tooling", "MCP tooling", "MCP stdio exposes initialize, tools/list, and tools/call so an Agent client can call local knowledge tools with structured JSON arguments."),
    ("citation_eval", "Citation verification", "Citation verification compares answer claims with evidence chunks and separates supported claims from unsupported claims."),
    ("table_report", "Table query", "Markdown tables preserve experiment metrics such as baseline accuracy and hybrid rerank accuracy for simple table lookup."),
    ("operations_guide", "Operations guide", "Acceptance requires document ingest, index build, MCP stdio calls, retrieval evaluation, and pytest verification."),
    ("security_policy", "Security policy", "The toolbox restricts file access with allowed_paths, normalizes paths, rejects unsupported file types, and avoids shell execution."),
    ("metadata_store", "Metadata store", "SQLite stores documents, chunks, tables, eval reports, file hashes, sections, pages, and timestamps."),
    ("hybrid_search", "Hybrid search", "Hybrid search normalizes vector_score and bm25_score then computes alpha weighted fusion for ranking."),
    ("delete_sync", "Delete synchronization", "delete_document removes document metadata, chunks, tables, and rebuilds vector and BM25 indexes."),
    ("eval_workflow", "Evaluation workflow", "Evaluation uses QA samples with expected source files and reports Hit@3, Hit@5, MRR, and average latency."),
]

DEMO_RAW_NAMES = {
    "rag_architecture.md",
    "mcp_tooling.md",
    "citation_eval.md",
    "table_report.md",
    "operations_guide.txt",
}


def long_section(title: str, paragraph: str, i: int, doc_marker: str) -> str:
    return (
        f"## {title} section {i}\n"
        f"{paragraph} This section records collection, doc_id, chunk_id, section, page, score, vector_score, bm25_score, and rerank_score. "
        f"During ingest the system computes a file hash, parses the document, splits sections into chunks, persists metadata in SQLite, "
        f"and rebuilds local indexes. Retrieval can run in vector, bm25, hybrid, or hybrid with rerank mode. "
        f"The acceptance workflow checks Windows compatibility, MCP stdio JSON-RPC compatibility, path allowlist safety, "
        f"structured error responses, citation verification, and reproducible command logs. "
        f"Repeated topic marker: {title}. Document marker: {doc_marker}. Evidence phrase: {paragraph}\n"
    )


def markdown_content(title: str, paragraph: str, doc_marker: str, include_table: bool = False) -> str:
    sections = [long_section(title, paragraph, i, doc_marker) for i in range(1, 31)]
    if include_table:
        sections.append(
            "\n## Experiment table\n"
            "| model | accuracy |\n"
            "| --- | --- |\n"
            "| baseline | 82.3% |\n"
            "| hybrid-rerank | 88.1% |\n"
        )
    return f"# {title}\n\n" + "\n".join(sections)


def write_pdf(path: Path, title: str, paragraph: str, doc_marker: str) -> bool:
    try:
        import fitz

        doc = fitz.open()
        for i in range(1, 31):
            page = doc.new_page()
            text = long_section(title, paragraph, i, doc_marker)
            page.insert_textbox(fitz.Rect(54, 54, 540, 760), text, fontsize=10)
        doc.save(path)
        doc.close()
        return True
    except Exception:
        return False


def write_docx(path: Path, title: str, paragraph: str, doc_marker: str) -> bool:
    try:
        from docx import Document

        doc = Document()
        doc.add_heading(title, level=1)
        for i in range(1, 31):
            doc.add_heading(f"{title} section {i}", level=2)
            doc.add_paragraph(long_section(title, paragraph, i, doc_marker))
        doc.save(path)
        return True
    except Exception:
        return False


def ensure_samples(input_dir: Path) -> None:
    input_dir.mkdir(parents=True, exist_ok=True)
    for path in input_dir.iterdir():
        if path.name in DEMO_RAW_NAMES or (len(path.name) > 3 and path.name[:2].isdigit() and path.name[2] == "_"):
            if path.is_file():
                path.unlink()
    for idx in range(20):
        slug, title, paragraph = TOPICS[idx % len(TOPICS)]
        file_stem = f"{idx + 1:02d}_{slug}"
        marker = f"demo_document_{idx + 1:02d}_{slug}"
        if idx < 8:
            path = input_dir / f"{file_stem}.md"
            path.write_text(markdown_content(title, paragraph, marker, include_table=("table" in slug)), encoding="utf-8")
        elif idx < 14:
            path = input_dir / f"{file_stem}.txt"
            path.write_text(markdown_content(title, paragraph, marker), encoding="utf-8")
        elif idx < 17:
            path = input_dir / f"{file_stem}.docx"
            if not write_docx(path, title, paragraph, marker):
                path.with_suffix(".txt").write_text(markdown_content(title, paragraph, marker), encoding="utf-8")
        else:
            path = input_dir / f"{file_stem}.pdf"
            if not write_pdf(path, title, paragraph, marker):
                path.with_suffix(".txt").write_text(markdown_content(title, paragraph, marker), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/raw")
    parser.add_argument("--collection", default="demo")
    args = parser.parse_args()
    input_dir = ROOT / args.input
    tools = build_tool_registry("configs/default.yaml")
    for doc in tools["list_documents"](collection=args.collection).get("documents", []):
        tools["delete_document"](doc["doc_id"])
    ensure_samples(input_dir)
    result = tools["ingest_folder"](
        folder_path=args.input,
        collection=args.collection,
        recursive=True,
        file_types=["md", "txt", "pdf", "docx"],
    )
    status = tools["server_status"]()
    print(f"ingested files: {result.get('file_count', 0)}")
    print(f"success: {result.get('success_count', 0)}")
    print(f"failed: {result.get('failed_count', 0)}")
    print(f"chunks: {result.get('chunks', 0)}")
    print(f"documents: {status.get('document_count', 0)}")
    print(f"collections: {', '.join(status.get('collections', []))}")
    print(f"embedding_provider: {status.get('embedding_provider')}")
    if status.get("embedding_fallback_reason"):
        print(f"embedding_fallback_reason: {status.get('embedding_fallback_reason')}")


if __name__ == "__main__":
    main()
