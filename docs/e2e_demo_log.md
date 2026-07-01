# End-to-End MCP Demo Log

## Start MCP Server
Command: `python scripts/run_mcp_server.py --config configs/default.yaml` via stdio subprocess.
## stdio client initialize
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "capabilities": {
      "tools": {}
    },
    "serverInfo": {
      "name": "mcp-knowledge-toolbox",
      "version": "0.1.0"
    }
  }
}
```
## tools/list
Tools returned: 11
```json
{
  "tools": [
    "ingest_file",
    "ingest_folder",
    "search_knowledge",
    "read_chunk_neighbors",
    "summarize_document",
    "query_table",
    "verify_citation",
    "get_eval_report",
    "list_documents",
    "delete_document",
    "server_status"
  ]
}
```
## tools/call ingest_folder
```json
{
  "status": "success",
  "collection": "e2e",
  "file_count": 20,
  "success_count": 20,
  "failed_count": 0,
  "failed_files": [],
  "chunks": 1201
}
```
## tools/call list_documents
Document count: 20
```json
{
  "collection": "e2e",
  "documents": [
    {
      "doc_id": "doc_3d0052b871fcd924",
      "file_name": "20_eval_workflow.pdf",
      "file_type": "pdf",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_9d1d8249df617d1d",
      "file_name": "19_delete_sync.pdf",
      "file_type": "pdf",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_c67c1ba5b31b3f43",
      "file_name": "18_hybrid_search.pdf",
      "file_type": "pdf",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_a60c6338a8aa82fb",
      "file_name": "17_metadata_store.txt",
      "file_type": "txt",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_694003fea47a1292",
      "file_name": "16_security_policy.txt",
      "file_type": "txt",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_256135e63d42c946",
      "file_name": "15_operations_guide.txt",
      "file_type": "txt",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_54fbec0c804e39df",
      "file_name": "14_table_report.txt",
      "file_type": "txt",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_fd8dfcd42161d317",
      "file_name": "13_citation_eval.txt",
      "file_type": "txt",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_6b29c9b9ce8a4964",
      "file_name": "12_mcp_tooling.txt",
      "file_type": "txt",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_c2941aeaad7e51fe",
      "file_name": "11_rag_architecture.txt",
      "file_type": "txt",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_92a1a864ee47433e",
      "file_name": "10_eval_workflow.txt",
      "file_type": "txt",
      "chunk_count": 60
    },
    {
      "doc_id": "doc_a49694e1eb400764",
      "file_name": "09_delete_sync.txt",
      "file_type": "txt",
      "chunk_count": 60
    },
    
...
```
## tools/call search_knowledge
```json
{
  "query": "How does rerank improve RAG retrieval relevance?",
  "search_mode": "hybrid",
  "results": [
    {
      "chunk_id": "doc_b815dad0d3d7bf16_chunk_0001",
      "doc_id": "doc_b815dad0d3d7bf16",
      "file_name": "01_rag_architecture.md",
      "section": "RAG architecture section 1",
      "page": 1,
      "score": 0.9455,
      "vector_score": 1.0,
      "bm25_score": 1.0,
      "rerank_score": 0.9455,
      "text": "ommand logs. Repeated topic marker: RAG architecture. Document marker: demo_document_01_rag_architecture. Evidence phrase: RAG uses parsing, chunking, vector retrieval, BM25 retrieval, hybrid fusion, and rerank. Rerank reorders candidate chunks to improve final context relevance."
    },
    {
      "chunk_id": "doc_b815dad0d3d7bf16_chunk_0003",
      "doc_id": "doc_b815dad0d3d7bf16",
      "file_name": "01_rag_architecture.md",
      "section": "RAG architecture section 2",
      "page": 1,
      "score": 0.9455,
      "vector_score": 1.0,
      "bm25_score": 1.0,
      "rerank_score": 0.9455,
      "text": "ommand logs. Repeated topic marker: RAG architecture. Document marker: demo_document_01_rag_architecture. Evidence phrase: RAG uses parsing, chunking, vector retrieval, BM25 retrieval, hybrid fusion, and rerank. Rerank reorders candidate chunks to improve final context relevance."
    },
    {
      "chunk_id": "doc_b815dad0d3d7bf16_chunk_0005",
      "doc_id": "doc_b815dad0d3d7bf16",
      "file_name": "01_rag_architecture.md",
      "section": "RAG architecture section 3",
      "page": 1,
      "score": 0.9455,
      "vector_score": 1.0,
      "bm25_score": 1.0,
      "rerank_score": 0.9455,
      "text": "ommand logs. Repeated topic marker: RAG architecture. Document marker: demo_document_01_rag_architecture. Evidence phrase: RAG uses
...
```
## tools/call read_chunk_neighbors
```json
{
  "center_chunk_id": "doc_b815dad0d3d7bf16_chunk_0001",
  "neighbors": [
    {
      "chunk_id": "doc_b815dad0d3d7bf16_chunk_0000",
      "position": -1,
      "text": "RAG uses parsing, chunking, vector retrieval, BM25 retrieval, hybrid fusion, and rerank. Rerank reorders candidate chunks to improve final context relevance. This section records collection, doc_id, chunk_id, section, page, score, vector_score, bm25_score, and rerank_score. During ingest the system computes a file hash, parses the document, splits sections into chunks, persists metadata in SQLite, and rebuilds local indexes. Retrieval can run in vector, bm25, hybrid, or hybrid with rerank mode. The acceptance workflow checks Windows compatibility, MCP stdio JSON-RPC compatibility, path allowlist safety, structured error responses, citation verification, and reproducible command logs. Repeated topic marker: RAG architecture. Document marker: demo_document_01_rag_architecture. Evidence phras",
      "section": "RAG architecture section 1",
      "page": 1
    },
    {
      "chunk_id": "doc_b815dad0d3d7bf16_chunk_0001",
      "position": 0,
      "text": "ommand logs. Repeated topic marker: RAG architecture. Document marker: demo_document_01_rag_architecture. Evidence phrase: RAG uses parsing, chunking, vector retrieval, BM25 retrieval, hybrid fusion, and rerank. Rerank reorders candidate chunks to improve final context relevance.",
      "section": "RAG architecture section 1",
      "page": 1
    },
    {
      "chunk_id": "doc_b815dad0d3d7bf16_chunk_0002",
      "position": 1,
      "text": "RAG uses parsing, chunking, vector retrieval, BM25 retrieval, hybrid fusion, and rerank. Rerank reorders candidate chunks to improve final context relevance. This section records collection, doc_id, chunk_id, sect
...
```
## tools/call verify_citation
```json
{
  "supported": false,
  "confidence": 0.9,
  "evidence": [
    {
      "chunk_id": "doc_b815dad0d3d7bf16_chunk_0001",
      "support_level": "strong",
      "reason": "keyword overlap=0.45"
    },
    {
      "chunk_id": "doc_b815dad0d3d7bf16_chunk_0003",
      "support_level": "strong",
      "reason": "keyword overlap=0.45"
    }
  ],
  "unsupported_claims": [
    "[01_rag_architecture"
  ]
}
```
## Final Answer With Citations
Rerank improves RAG retrieval relevance by reordering candidate chunks after first-stage retrieval, so the final context is more relevant. [01_rag_architecture.md / RAG architecture section 1 / doc_b815dad0d3d7bf16_chunk_0001]

Citations:
- 01_rag_architecture.md / RAG architecture section 1 / doc_b815dad0d3d7bf16_chunk_0001
- 01_rag_architecture.md / RAG architecture section 2 / doc_b815dad0d3d7bf16_chunk_0003

Citation supported: `False`, confidence: `0.9`
