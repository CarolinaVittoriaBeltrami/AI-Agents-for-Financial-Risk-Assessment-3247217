# Submission Checklist

Status legend: **COMPLETE** = saved evidence exists in this repository and is
traceable to a generating script or record; **ASSERTED** = stated in a saved
document but without a separate evidence file; **NOT VERIFIED** = cannot be
confirmed from the material in this repository.

| # | Requirement | Repository path | Status / evidence |
|---|---|---|---|
| 1 | Frozen research protocol (plan.md v3.0) | `plan.md` | COMPLETE — SHA-256 matches the code-freeze record (`evidence/workflow_code_model_freeze.json`) |
| 2 | Agent instructions (AGENTS.md v5.0) | `AGENTS.md` | COMPLETE — SHA-256 matches the code-freeze record |
| 3 | Shared clarifications | `clarifications.md` | COMPLETE — copied unchanged |
| 4 | Data dictionary | `data/README.md` (v1.0) | COMPLETE — copied unchanged |
| 5 | Original datasets, bytes preserved | `data/raw/sp500.xls`, `data/raw/VIX_History.csv` | COMPLETE — copied with SHA-256 equality verification; see `DATA_REDISTRIBUTION_NOTE.md` |
| 6 | Restricted analyst-input package | `analyst_inputs/` (4 files + INPUTS_README) | COMPLETE — identical package in both source projects; copied once |
| 7 | Data audit (structure + integrity) | `results/workflow/audit_step1_structure.csv`, `audit_step2_integrity.csv`, `audit_step2_findings.csv`, `data_integrity_report.md` | COMPLETE — generators `src/workflow/audit_step1_structure.py`, `audit_step2_integrity_v2.py` |
| 8 | Derived common sample | `data/derived/workflow/common_sample.csv` (5,263 rows: 4,004 train / 1,259 validation) | COMPLETE — generator `src/workflow/build_common_sample.py` |
| 9 | Workflow source code | `src/workflow/` (5 scripts) | COMPLETE — frozen in `evidence/workflow_code_model_freeze.json` |
| 10 | Independent verification code | `src/verification/` (3 scripts) | COMPLETE — researcher-owned; copied unchanged |
| 11 | Saved pipelines + selected configurations | `results/workflow/pipeline_*.joblib` (9), `model_config.json`, `grid_search_results.csv` | COMPLETE — hashes in the code-freeze record |
| 12 | Training/validation outputs and selection tables | `results/workflow/validation_predictions{,_m15,_m30}.csv`, `validation_diagnostics.csv`, `risk_bins_frozen.csv` | COMPLETE — in the code-freeze record |
| 13 | Code/model freeze record | `evidence/workflow_code_model_freeze.json` (2026-11-15T16:06:04+01:00) | COMPLETE — 23 artifacts with SHA-256 |
| 14 | Frozen test predictions, all three thresholds | `results/workflow/predictions_frozen.csv`, `predictions_frozen_m15.csv`, `predictions_frozen_m30.csv` (1,255 rows each, no y_true) | COMPLETE — hashes recorded in `decisions.md` and the recovered freeze record |
| 15 | Prediction freeze evidence | `evidence/workflow_prediction_freeze_recovered.json` (authoritative, 2026-11-15T16:42:42+01:00); `evidence/workflow_prediction_freeze.json` (empty, preserved evidence of failed write); recovery script `evidence/recover_prediction_freeze.py` | COMPLETE with documented limitation — original execution time/exit code not certified |
| 16 | Independent test evaluation (primary + robustness) | `results/workflow_independent_evaluation/` (originals); installed copies in `results/workflow/` (metrics, confirmatory_tests, predictions, risk_bins, figures, console logs) | COMPLETE — evaluation record `evaluation_completed.json`; copies verified byte-identical |
| 17 | Evaluation provenance records | `results/workflow/independent_evaluation_records/` | COMPLETE — wrapper `workflow_final_package/researcher_tools/evaluate_workflow_frozen.py` |
| 18 | Independent numerical verification | `results/workflow/final_verification.json` — PASS, 37 generated files, max metric diff 1.1e-16 | COMPLETE — generator `workflow_final_package/researcher_tools/verify_evaluation_archive.py` |
| 19 | Robustness analyses (−1.5%, −3%) | `results/workflow/robustness_m15/`, `robustness_m30/` | COMPLETE — same dates/procedures as primary |
| 20 | Final English report | `results/workflow/report.md` | COMPLETE — also in `workflow_final_package/results/workflow/report.md` (identical bytes) |
| 21 | Final Italian closure summary | `workflow_final_package/README_IT.md` | COMPLETE — copied unchanged |
| 22 | Data-integrity report | `results/workflow/data_integrity_report.md` | COMPLETE |
| 23 | Calibration plots and risk-group tables | `results/workflow/figures/` (15 calibration PNGs + primary CI figure), `risk_bins.csv` | COMPLETE — produced by the independent evaluator with pre-frozen boundaries |
| 24 | Current workflow manifest | `results/workflow/run_manifest.md` | COMPLETE — includes transcript verification section (updated 2026-11-16) |
| 25 | Complete decision log | `results/workflow/decisions.md` (DEC-001…DEC-013 + freeze/evaluation/installation sections + closure) | COMPLETE with gap — closure date placeholder unfilled (see `MISSING_ITEMS.md`) |
| 26 | Main vixagent transcript | `results/workflow/transcripts/workflow_vixagent.json` | COMPLETE — SHA-256 in run manifest; completeness of the underlying session not certified |
| 27 | Four preparation transcripts + index | `workflow_preparation_transcripts/` (+ supplied ZIP) | COMPLETE — hashes match `carol_sessions_index.json` per the run-manifest review of 2026-11-16 |
| 28 | Isolation / access probes | `evidence/isolation_probe.txt`, `evidence/agent_a_access_probe.txt`; report `results/workflow/isolation_verification.md` | COMPLETE — limited to the documented harmless probes; full isolation not established |
| 29 | Bias taxonomy and audit ontology | `evidence/bias_taxonomy.md`, `evidence/bias_taxonomy.json`, `evidence/audit_ontology.json` | COMPLETE — copied unchanged |
| 30 | Environment definitions | `pyproject.toml`, `uv.lock` (frozen run env, in code-freeze record); `evidence/researcher_tools_env/` (historical researcher env) | COMPLETE |
| 31 | Final-package installer and delivery manifest | `workflow_final_package/install_final_reports.py`, `delivery_manifest.json` (42 installed files) | COMPLETE |
| 32 | Manual verification of the three report claims | Stated in `decisions.md` closure section only | ASSERTED — no separate evidence file (see `MISSING_ITEMS.md`) |
| 33 | mistakes.md contemporaneous log | Absent (0-byte placeholder in the source project) | MISSING — retrospective summary in `RETROSPECTIVE_MISTAKES.md` with references |
| 34 | Agent A / Agent B / critic stages | Not included | NOT VERIFIED — separate, incomplete project stages; excluded by researcher decision |
| 35 | H1 decision | `results/workflow/final_verification.json` (`primary_H1_decision: partial evidence`, ordered comparisons [true, true, false]); `results/workflow/report.md` | COMPLETE — PARTIAL EVIDENCE; strong-support criterion not met |
