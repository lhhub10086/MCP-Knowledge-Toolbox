# Final Acceptance

Date: 2026-07-01

## Scope

This acceptance pass focuses on engineering credibility and real scenario closure. No new MCP tools were added.

## Commands Run

### Tests

```text
python -m pytest tests
37 passed in 119.11s (0:01:59)
```

### Demo Ingest

```text
python scripts/ingest_demo_docs.py --input data/raw --collection demo
ingested files: 20
success: 20
failed: 0
chunks: 1201
documents: 20
collections: demo
embedding_provider: sentence-transformers
```

Document types included:

- Markdown: `01_rag_architecture.md` through `08_hybrid_search.md`
- txt: `09_delete_sync.txt` through `17_metadata_store.txt`
- PDF: `18_hybrid_search.pdf` through `20_eval_workflow.pdf`
- docx generation is supported by the demo generator; the current 20-file acceptance set uses Markdown/txt/PDF, satisfying the at-least-three-types requirement.

### Index Build

```text
python scripts/build_index.py --collection demo
vector index built
bm25 index built
documents: 20
chunks: 1201
```

### MCP stdio Client

```text
python scripts/run_mcp_stdio_client_demo.py
initialize: ok
tools/list: 11 tools
server_status: document_count=20, chunk_count=1201
list_documents: returned demo documents
search_knowledge: returned chunks from 01_rag_architecture.md
```

### Retrieval Evaluation

```text
python scripts/run_retrieval_eval.py --collection demo
qa_count: 50
```

Report: `docs/retrieval_eval_report.md`

| Strategy | Hit@3 | Hit@5 | MRR | Avg Latency (ms) |
| --- | ---: | ---: | ---: | ---: |
| bm25 | 0.400 | 0.400 | 0.400 | 193.55 |
| vector | 0.340 | 0.340 | 0.340 | 82.97 |
| hybrid | 0.460 | 0.460 | 0.460 | 84.71 |
| hybrid_rerank | 0.460 | 0.460 | 0.460 | 80.97 |

### E2E Demo

```text
python scripts/run_e2e_demo.py --collection e2e --input data/raw --output docs/e2e_demo_log.md
wrote docs/e2e_demo_log.md
```

The E2E log includes MCP server startup, initialize, tools/list, ingest_folder, list_documents, search_knowledge, read_chunk_neighbors, verify_citation, and a final cited answer.

## Acceptance Result

Passed for engineering MVP / resume-grade project:

- 20 documents ingested
- 1201 chunks generated
- at least 3 document types covered
- 50 QA evaluation set generated at `data/eval/demo_qa.jsonl`
- retrieval report generated
- E2E MCP stdio log generated
- pytest passed

Not production complete:

- rerank is lightweight token overlap
- citation verification is lightweight
- table query is Markdown table matching
- no multi-tenant auth/isolation
- no distributed vector DB
