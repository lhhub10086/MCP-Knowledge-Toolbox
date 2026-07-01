# Failure Cases

- 文件不存在：返回 `file_not_found`。
- 文件类型不支持：返回 `unsupported_file_type`。
- 路径不在白名单：返回 `path_not_allowed`。
- collection 无文档：检索返回空列表和 `no results found`。
- doc_id 不存在：摘要、表格和删除返回 `doc_not_found`。
- chunk_id 不存在：邻居读取返回 `chunk_not_found`。
- 无评测报告：返回 `暂无评测结果`。
- 未安装 MCP SDK：服务退到 JSON-lines 调试模式。

