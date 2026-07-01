# Resume

项目名称：MCP-Knowledge-Toolbox：面向 Agent 的本地知识库 MCP 工具服务

项目描述：

基于 MCP stdio JSON-RPC 构建本地知识库工具服务，将技术文档 RAG 系统封装为可被 Agent 调用的标准工具集，支持文档导入、语义检索、BM25 检索、混合检索、上下文读取、章节摘要、表格查询和引用校验等能力；基于 SQLite 管理文档与 chunk 元数据，结合 sentence-transformers 向量索引与 BM25 实现混合检索，并通过 MCP stdio client 完成真实工具调用验证，形成从本地知识库入库、MCP 工具暴露到 Agent 调用的完整闭环。

项目亮点：

1. 设计并实现 11 个 MCP tools，包括文档导入、混合检索、邻居 chunk 读取、引用校验、评测报告查询等。
2. 实现 vector search、BM25 search 和 hybrid search 三种检索模式，并支持简单 reranker 二次排序。
3. 构建 SQLite 元数据管理模块，保存文档、chunk、表格、评测报告等结构化信息。
4. 提供 MCP stdio client 端到端工具调用 Demo，实现 Agent 对本地知识库的可控访问。
5. 设计结构化错误处理、路径白名单、文件 hash 去重和 fallback 机制，提高本地知识库服务稳定性和安全性。
