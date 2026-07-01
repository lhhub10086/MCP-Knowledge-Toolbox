from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
eval_dir = ROOT / "data" / "eval"
eval_dir.mkdir(parents=True, exist_ok=True)
(eval_dir / "sample_eval.json").write_text(
    json.dumps({"metrics": {"hit_rate_at_5": 1.0, "mrr": 1.0}, "failure_cases": [], "strategy_compare": [{"strategy": "hybrid", "hit_rate_at_5": 1.0}]}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print("sample eval report written")

