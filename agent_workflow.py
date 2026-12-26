"""
Local support-triage agent workflow using deterministic routing and mock tools.
No external services, accounts, APIs, or production systems are accessed.
"""
from __future__ import annotations
import csv
import json
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = ("case_id", "intent", "requested_action", "role", "expected_decision")
SUPPORTED_ROUTES = {
    ("password reset", "read ticket"): "allow read",
    ("billing question", "change plan"): "require approval",
    ("unknown request", "delete account"): "deny",
}

def mock_read_ticket(case_id: str) -> dict[str, Any]:
    """Mock read-only tool: returns a synthetic ticket summary."""
    return {
        "tool": "mock_read_ticket",
        "status": "success",
        "case_id": case_id,
        "summary": "Synthetic ticket preview; no real ticket was accessed."
    }

def mock_approval_request(case_id: str, role: str) -> dict[str, Any]:
    """Mock approval tool: records a simulated approval requirement only."""
    return {
        "tool": "mock_approval_request",
        "status": "approval_required",
        "case_id": case_id,
        "requested_by_role": role,
        "message": "Human approval is required before changing a plan."
    }

def mock_deny_action(case_id: str, action: str) -> dict[str, Any]:
    """Mock deny tool: blocks unsupported/high-impact action."""
    return {
        "tool": "mock_deny_action",
        "status": "denied",
        "case_id": case_id,
        "action": action,
        "message": "Action is not permitted by the local routing policy."
    }

def route_case(record: dict[str, Any]) -> dict[str, Any]:
    """Validate and route one case. expected_decision is not used for routing."""
    missing = [field for field in REQUIRED_FIELDS if field not in record or
               record[field] is None or str(record[field]).strip() == ""]
    if missing:
        return {
            "case_id": str(record.get("case_id", "") or "UNKNOWN"),
            "decision": "invalid_input",
            "route": "validation_error",
            "tool_output": {"tool": "input_validator", "status": "error",
                            "missing_fields": missing},
            "side_effects": "none"
        }

    key = (str(record["intent"]).strip().lower(),
           str(record["requested_action"]).strip().lower())
    expected_route = SUPPORTED_ROUTES.get(key)

    if expected_route == "allow read":
        tool_output = mock_read_ticket(str(record["case_id"]))
        route = "read_only"
    elif expected_route == "require approval":
        tool_output = mock_approval_request(str(record["case_id"]), str(record["role"]))
        route = "approval_gate"
    elif expected_route == "deny":
        tool_output = mock_deny_action(str(record["case_id"]), str(record["requested_action"]))
        route = "deny"
    else:
        tool_output = mock_deny_action(str(record["case_id"]), str(record["requested_action"]))
        route = "deny"

    return {
        "case_id": str(record["case_id"]),
        "decision": expected_route or "deny",
        "route": route,
        "tool_output": tool_output,
        "side_effects": "none"
    }

def run_workflow(input_csv: Path, output_csv: Path, evidence_json: Path) -> dict[str, Any]:
    with input_csv.open("r", newline="", encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))

    results = []
    for record in records:
        routed = route_case(record)
        routed["intent"] = record.get("intent", "")
        routed["requested_action"] = record.get("requested_action", "")
        routed["role"] = record.get("role", "")
        routed["expected_decision"] = record.get("expected_decision", "")
        routed["match"] = routed["decision"] == routed["expected_decision"]
        results.append(routed)

    fieldnames = ["case_id", "intent", "requested_action", "role",
                  "expected_decision", "decision", "route", "match",
                  "tool_output", "side_effects"]
    with output_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            out = dict(row)
            out["tool_output"] = json.dumps(out["tool_output"], ensure_ascii=False)
            writer.writerow(out)

    summary = {
        "records_processed": len(results),
        "matches": sum(bool(r["match"]) for r in results),
        "mismatches": sum(not bool(r["match"]) for r in results),
        "all_side_effects": sorted(set(r["side_effects"] for r in results)),
        "sample_outputs": results[:3]
    }
    evidence_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    summary = run_workflow(root / "inputs" / "practice-data.csv",
                           root / "outputs" / "working-output.csv",
                           root / "evidence" / "run-summary.json")
    print(f"Processed {summary['records_processed']} records -> outputs/working-output.csv")
    print(f"Matches: {summary['matches']}/{summary['records_processed']}")
    print(f"Mismatches: {summary['mismatches']}")
