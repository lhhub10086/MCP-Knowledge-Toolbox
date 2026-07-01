# Architecture

```mermaid
flowchart LR
    A[Local Documents] --> B[Parser]
    B --> C[Chunker]
    C --> D[Metadata Store SQLite]
    C --> E[Vector Index]
    C --> F[BM25 Index]
    E --> G[Hybrid Retriever]
    F --> G
    G --> H[Reranker]
    H --> I[MCP Tools]
    I --> J[Qwen-Agent / Claude / Cursor]
    I --> K[Citation Verifier]
    I --> L[Eval Report Reader]
```

项目分为配置层、核心 RAG 能力层、MCP 工具层和客户端验证层。项目二不改项目一核心代码，通过本地 fallback 和 adapter 复用项目一已经验证过的设计边界。

