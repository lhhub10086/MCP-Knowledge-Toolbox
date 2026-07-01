# Demo Cases

1. 导入示例文档：

```bash
python scripts/ingest_demo_docs.py --input data/raw --collection demo
```

2. Simulation Demo 检索 rerank：

```bash
python scripts/run_simulation_demo.py
```

输入：`文档中提到的 rerank 有什么作用？`

预期：Demo 调用 `search_knowledge`、`read_chunk_neighbors`、`verify_citation`，返回带 chunk 引用的回答。

3. MCP stdio client：

```bash
python scripts/run_mcp_stdio_client_demo.py
```

预期：通过 stdio JSON-RPC 调用 `initialize`、`tools/list`、`server_status`、`list_documents`、`search_knowledge`。

4. 表格查询：

输入：`表格中 baseline 的 accuracy 是多少？`

预期：Demo 调用 `list_documents` 和 `query_table`，返回匹配的 Markdown 表格。
