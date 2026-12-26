# Task 02 – Build Agent Workflow: Report

## Objective
Build a local support-triage routing workflow with mock tool outputs, using the supplied synthetic practice input.

## Method
The Python workflow loads the original CSV, validates the required fields, applies a deterministic routing policy, invokes one of three local mock tool functions, and writes an output CSV. The original input is retained unchanged in `inputs/`.

## Routing outcomes
- Read-only ticket request: `allow read` → mock ticket preview.
- Plan change: `require approval` → mock approval-required response.
- Account deletion / unknown request: `deny` → mock denial response.
- Missing required input: `invalid_input` → validation error.

## Execution result
The workflow processed all 24 supplied records. The run summary and row-level decisions are saved in `evidence/`. The `match` column compares observed decisions with the supplied `expected_decision` field.

## Validation
Three validation cases are recorded in `evidence/validation-results.csv` and expanded in `evidence/validation-details.json`:
1. Normal input – password reset / read ticket.
2. Missing input – blank `case_id`.
3. Constraint violation – unsupported action.

## Safety and limitations
All tool outputs are mocks. No external systems are contacted and no real-world changes occur. Unknown actions are denied by default. The workflow is rule-based and does not claim to provide a production-grade AI agent.
