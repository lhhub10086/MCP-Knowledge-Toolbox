from __future__ import annotations

import json
from mcp_knowledge_toolbox.core.eval_reader import EvalReader


def test_eval_summary(tools, clean_data):
    report = clean_data / "eval" / "report.json"
    report.write_text(json.dumps({"metrics": {"hit_rate_at_5": 0.82}, "failure_cases": []}), encoding="utf-8")
    result = tools["get_eval_report"](collection="demo", report_type="summary")
    assert result["metrics"]["hit_rate_at_5"] == 0.82


def test_eval_failure_cases(tools, clean_data):
    report = clean_data / "eval" / "failures.jsonl"
    report.write_text(json.dumps({"question": "q", "failure_type": "retrieval_miss", "reason": "miss"}) + "\n", encoding="utf-8")
    result = tools["get_eval_report"](collection="demo", report_type="failure_cases")
    assert result["failure_cases"][0]["failure_type"] == "retrieval_miss"


def test_eval_no_report(tools):
    result = EvalReader([]).read(collection="demo", report_type="summary")
    assert result["message"] == "暂无评测结果"


def test_project1_eval_report_is_readable(tools):
    result = tools["get_eval_report"](collection="default", report_type="strategy_compare")
    assert "strategy_compare" in result
    assert isinstance(result["strategy_compare"], list)
