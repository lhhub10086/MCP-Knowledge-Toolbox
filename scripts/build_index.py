from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mcp_knowledge_toolbox.tools.admin_tools import create_context


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--collection", default="demo")
    args = parser.parse_args()
    ctx = create_context("configs/default.yaml")
    result = ctx.retriever.rebuild(args.collection)
    print("vector index built")
    print("bm25 index built")
    print(f"documents: {result['documents']}")
    print(f"chunks: {result['chunks']}")


if __name__ == "__main__":
    main()

