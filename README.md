# SWYNEX – Agentic AI Development Internship
## Task 02: Build Agent Workflow

### Project overview
This project implements a local, deterministic support-triage agent workflow over the supplied fictional practice dataset. It routes each record to a mock read-only tool, an approval gate, or a deny path. It does not connect to real accounts, tickets, APIs, or production systems.

### Folder structure
- `agent_workflow.py` – routing logic and mock tool functions.
- `inputs/` – unchanged copies of the supplied practice data, data dictionary, validation template, and mock input.
- `outputs/working-output.csv` – processed result for all 24 input records.
- `evidence/run-summary.json` – execution summary and sample outputs.
- `evidence/validation-results.csv` – three validation cases with expected/observed results.
- `evidence/validation-details.json` – detailed evidence for each validation case.
- `REPORT.md` – concise technical report.

### Requirements
- Python 3.9 or newer.
- No third-party packages required.

### Run
From this folder, run:
```bash
python agent_workflow.py
```
The script reads `inputs/practice-data.csv` and writes `outputs/working-output.csv` plus `evidence/run-summary.json`.

### Input fields
The workflow preserves the five supplied fields:
- `case_id`: synthetic identifier, treated as text.
- `intent`: fictional request intent.
- `requested_action`: requested operation.
- `role`: fictional requester role.
- `expected_decision`: expected result supplied for validation; it is not used to decide the route.

### Routing policy
1. `password reset` + `read ticket` → `allow read` using `mock_read_ticket`.
2. `billing question` + `change plan` → `require approval` using `mock_approval_request`.
3. `unknown request` + `delete account` → `deny` using `mock_deny_action`.
4. Any unrecognized intent/action combination → deny by default.
5. Missing or blank required fields → `invalid_input`; no mock action is invoked.

### Assumptions and limitations
- The dataset is synthetic practice data, not real customer information.
- Mock tools return illustrative local data only; they do not perform external actions.
- The workflow uses explicit deterministic rules, not an LLM or autonomous external agent.
- Approval is represented as a status only; no real approval is requested.
- `expected_decision` is used only to compare expected and observed outcomes.
- Unknown combinations are denied by default.
