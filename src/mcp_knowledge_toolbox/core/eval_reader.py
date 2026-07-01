from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class EvalReader:
    def __init__(self, eval_dirs: list[Path]) -> None:
        self.eval_dirs = eval_dirs

    def read(self, collection: str = "default", report_type: str = "summary") -> dict[str, Any]:
        files: list[Path] = []
        for d in self.eval_dirs:
            if d.exists():
                files.extend(list(d.glob("*.json")) + list(d.glob("*.jsonl")) + list(d.glob("*.md")))
        if not files:
            return {"collection": collection, "message": "暂无评测结果", "metrics": {}, "failure_cases": [], "strategy_compare": []}
        metrics: dict[str, Any] = {}
        failure_cases: list[dict[str, Any]] = []
        strategy_compare: list[dict[str, Any]] = []
        for path in files:
            try:
                if path.suffix == ".json":
                    data = json.loads(path.read_text(encoding="utf-8"))
                    if "summary" in data and isinstance(data["summary"], dict):
                        strategy_compare.extend(
                            {"strategy": strategy, **values}
                            for strategy, values in data["summary"].items()
                            if isinstance(values, dict)
                        )
                        metrics.update({"source_report": path.name, "strategy_count": len(data["summary"])})
                    else:
                        metrics.update(data.get("metrics", data if isinstance(data, dict) else {}))
                    failure_cases.extend(data.get("failure_cases", []))
                    strategy_compare.extend(data.get("strategy_compare", []))
                elif path.suffix == ".jsonl":
                    for line in path.read_text(encoding="utf-8").splitlines():
                        if line.strip():
                            item = json.loads(line)
                            if item.get("failure_type"):
                                failure_cases.append(item)
                            if item.get("strategy"):
                                strategy_compare.append(item)
                else:
                    metrics[path.name] = path.read_text(encoding="utf-8")[:1000]
            except Exception as exc:
                failure_cases.append({"question": str(path), "failure_type": "report_parse_error", "reason": str(exc)})
        out = {"collection": collection, "metrics": metrics, "failure_cases": failure_cases, "strategy_compare": strategy_compare}
        if report_type == "failure_cases":
            return {"collection": collection, "failure_cases": failure_cases}
        if report_type == "strategy_compare":
            return {"collection": collection, "strategy_compare": strategy_compare}
        return out
