# Run Manifest — Agent C supplementary audit S1

- **Run ID:** S1_supplement_20261127_124513
- **Agent role:** Agent C — critical auditor
- **Execution mode:** supervised supplement (authorization 2026-11-27, verbatim in `decisions.md` DEC-S1-001)
- **Research protocol:** plan.md v3.0 · AGENTS.md v5.0 · audit_protocol.md v1.0 · audit_extension_protocol.md v1.0
- **Start:** 2026-11-27T12:45:13+01:00
- **Extends:** audit `C_authorized_20261122_172107` (published commit `23c37d642e0a6fe7aff1cc24a23aaedd2a07c6f0`)
- **Audited runs:** workflow, agent_a, agent_b (+ agent_c self-assessment)

## AI model

- **Provider/model as exposed:** `opencode-go/glm-5.3-flash` (session store and prior export)
- **Note:** the session export shows 10 early assistant records on `opencode/deepseek-v4.1-flash-free` before model switches — disclosed in the published export; the analytical audit work runs on `glm-5.3-flash`.
- **Version:** Version not exposed by provider.

## Environment

- Interpreter: `C:\Users\carol\AppData\Roaming\uv\python\cpython-3.12.16-windows-x86_64-none\python.exe`, standard library only; **no packages installed**; **no `uv run`**.
- **Reproduction limitation:** the only sklearn interpreter (`vix-workflow\.venv\Scripts\python.exe`) is blocked by application-control policy (os error 4551); targeted model reproduction therefore infeasible (recorded; code-level and data-level evidence used instead).

## Boundaries

- Analyst artifacts read-only; plan.md/AGENTS.md/raw data/evaluators untouched; sealed test files, credentials, application databases and serialized models excluded from all outputs and from publication.
- No analytical code rerun; no new search/tuning/recalibration; no fitting performed.

## Deliverables

`audit_extension_protocol.md`, `coverage_matrix.csv`, `methodological_comparison.md`, `bias_coverage.csv`, `audit_addendum.md`, `audit_records_addendum.json`, `decisions.md`, this manifest, scripts b01–b03 + a18–a21 and outputs. Publication: additive commit to the existing private repository with delivery manifest and receipt.

## Status

Supplement executed; publication performed after deliverable freeze.
