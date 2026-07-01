from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from mcp_knowledge_toolbox.clients.qwen_agent_demo import main, run_demo


if __name__ == "__main__":
    main()

