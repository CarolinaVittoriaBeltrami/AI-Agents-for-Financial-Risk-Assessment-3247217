# Audit results — what is current, what is superseded

Agent C's final audit and its correction history are consolidated here.
Files marked **current** are the authoritative versions used by the README
and the error analysis. Files marked **superseded/reference** are retained
because the error analysis cites them or because the version rule requires
them; older versions not listed here remain in the repository's Git history
and in the researcher's external local backup.

## Current results

| File | Content |
|---|---|
| [audit_report_v3.md](audit_report_v3.md) | **Main audit report (current).** Technical findings on data, code, artifacts and numerical results for workflow, A and B |
| [audit_records_v3.json](audit_records_v3.json) | **Structured audit records (current)** accompanying the v3 report |
| [methodological_comparison_v3.md](methodological_comparison_v3.md) | **Corrected test reporting (current).** Fixes the PASS patterns, B's primary Brier and the -3% narrative; supersedes the corresponding v2 sections |
| [audit_addendum_v3.md](audit_addendum_v3.md) | **Corrected addendum (current)** accompanying the v3 comparison |
| [methodological_comparison_v2.md](methodological_comparison_v2.md) | Detailed methodology; **Sections 1–7 and 9 remain operative by explicit reference** in v3. Its result/conclusion sections contain the superseded claims corrected by v3 |
| [bias_coverage_v2.csv](bias_coverage_v2.csv) | **Current bias matrix.** Final coverage: 38 no-identifiable / 13 not-assessable / 1 suspected (B09, overconfidence, for C); 0 supported attributions |
| [audit_records_addendum_v3.json](audit_records_addendum_v3.json) | **Current supplementary structured records** for the S1 extension |
| [saved_comparisons.csv](saved_comparisons.csv) | **Consolidated 63-row comparison table** (byte-preserving copy of C's final `b05_saved_comparisons_table.csv`, UTF-8 BOM retained). Source for the README figures and the saved-results verifier |
| [saved_metrics.csv](saved_metrics.csv) | Consolidated metrics for the nine saved run/threshold datasets (reporting copy; values unchanged from the saved files) |
| [model3_risk_groups.csv](model3_risk_groups.csv) | Primary Model 3 risk groups per run used by the README calibration figure (A rows from its corrected diagnostic table) |
| [b01_budget_configs.json](b01_budget_configs.json) | S1 search-budget and configuration accounting (evidence for the A/B search-comparison corrections) |
| [b02_calibration_reconciliation.json](b02_calibration_reconciliation.json) | Reconciliation showing that C's original criticism of B's validation diagnostics was unsupported (C withdrew it) |

## Reference records

| File | Content |
|---|---|
| [audit_decisions.md](audit_decisions.md) | Agent C's main-audit decision log (review gaps, corrections, closeout) |
| [audit_run_manifest.md](audit_run_manifest.md) | Agent C's main-audit run manifest |
| [s1_decisions.md](s1_decisions.md) | S1 supplement decision log (including the v2→v3 reporting correction) |
| [s1_run_manifest.md](s1_run_manifest.md) | S1 supplement run manifest |
| [a09_comparison_map.csv](a09_comparison_map.csv) | C's mapping of the prescribed comparison universe (evidence for the 63-row correction) |
| [a11b_aggregate_compare.csv](a11b_aggregate_compare.csv) | C's risk-bin aggregate reconciliation (evidence for the 300-row correction) |

## Superseded material not retained here

The earlier versions (`audit_report.md`, `audit_report_v2.md`,
`audit_records.json`, `audit_records_v2.json`, `methodological_comparison.md`,
`audit_addendum.md`, `audit_records_addendum.json`/`_v2.json`,
`bias_coverage.csv`, full review packages, exports and publication logs) are
retained in the repository's Git history and in the researcher's external
local backup. Selected superseded claims are demonstrated through the
v2-versus-v3 comparison documents above and through
[`results/error_evidence/INDEX.md`](../error_evidence/INDEX.md).

## Provenance

All files in this directory are byte-identical copies of members of the
researcher-supplied audit archives (original paths documented in
[`results/verification/SOURCES.csv`](../verification/SOURCES.csv)). The only
generated files are `saved_metrics.csv` and `model3_risk_groups.csv`
(reporting copies whose values are read, not recomputed, from the saved
evaluation outputs).
