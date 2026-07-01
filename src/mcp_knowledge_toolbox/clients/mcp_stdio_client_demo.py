from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]


class MCPStdioClient:
    def __init__(self, python_executable: str = sys.executable) -> None:
        self.process = subprocess.Popen(
            [
                python_executable,
                str(ROOT / "scripts" / "run_mcp_server.py"),
                "--config",
                "configs/default.yaml",
            ],
            cwd=str(ROOT),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env={**os.environ, "MKT_FORCE_MINIMAL_MCP": "1", "PYTHONIOENCODING": "utf-8"},
        )
        self._id = 0

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._id += 1
        payload: dict[str, Any] = {"jsonrpc": "2.0", "id": self._id, "method": method}
        if params is not None:
            payload["params"] = params
        assert self.process.stdin is not None
        assert self.process.stdout is not None
        self.process.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            err = self.process.stderr.read() if self.process.stderr else ""
            raise RuntimeError(f"server closed stdout: {err}")
        return json.loads(line)

    def initialize(self) -> dict[str, Any]:
        return self.request(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "toolbox-demo-client", "version": "0.1"},
            },
        )

    def list_tools(self) -> dict[str, Any]:
        return self.request("tools/list")

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return self.request("tools/call", {"name": name, "arguments": arguments})

    def close(self) -> None:
        if self.process.stdin:
            self.process.stdin.close()
        self.process.terminate()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()


def main() -> None:
    client = MCPStdioClient()
    try:
        print(json.dumps(client.initialize(), ensure_ascii=False, indent=2))
        print(json.dumps(client.list_tools(), ensure_ascii=False, indent=2))
        print(json.dumps(client.call_tool("server_status", {}), ensure_ascii=False, indent=2))
        print(json.dumps(client.call_tool("list_documents", {"collection": "demo"}), ensure_ascii=False, indent=2))
        print(
            json.dumps(
                client.call_tool(
                    "search_knowledge",
                    {"query": "How does rerank improve retrieval relevance?", "collection": "demo", "search_mode": "hybrid", "top_k": 2},
                ),
                ensure_ascii=False,
                indent=2,
            )
        )
    finally:
        client.close()


if __name__ == "__main__":
    main()
