from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mcp_knowledge_toolbox.clients.mcp_stdio_client_demo import main


if __name__ == "__main__":
    main()

