# Error-evidence index

This index maps each episode discussed in [`ERROR_ANALYSIS.md`](../../ERROR_ANALYSIS.md)
to the retained contemporaneous evidence in this curated repository. Files
under this directory are byte-identical copies of the original records
(original locations in [`results/verification/SOURCES.csv`](../verification/SOURCES.csv)).
The complete historical archive (full transcripts, superseded versions,
intermediate reports) remains in the repository's Git history and in the
researcher's external local backup.

| Episode (ERROR_ANALYSIS section) | Retained evidence | Status of the evidence |
|---|---|---|
| §4 — first isolation probe could read outside the workspace (workflow) | [isolation_probe.txt](isolation_probe.txt), [agent_a_access_probe.txt](agent_a_access_probe.txt), and the report the workflow was authorized to write: [`results/workflow/isolation_verification.md`](../workflow/isolation_verification.md) | Contemporaneous probe records and the workflow's own probe report |
| §4 — failed prediction-freeze write and recovery (workflow) | [workflow_prediction_freeze_empty.json](workflow_prediction_freeze_empty.json) (the 0-byte failed write), [workflow_prediction_freeze_recovered.json](workflow_prediction_freeze_recovered.json) (recovery record), [recover_prediction_freeze.py](recover_prediction_freeze.py) | Original empty file and later recovery record, both preserved |
| §5 — workflow safeguards and step-by-step authorization | [`results/workflow/decisions.md`](../workflow/decisions.md) (DEC-001…DEC-013 with verbatim researcher authorizations; closure section with the recorded manual-check confirmation) | Contemporaneous decision log |
| §5 — A's prefreeze review (D-011) and 30/30 maintenance checks | [agent_a_maintenance_report.md](agent_a_maintenance_report.md), and A's decision log [`results/agent_a/decisions.md`](../agent_a/decisions.md) (live log including the maintenance records) | Contemporaneous maintenance report and decision log |
| §5 — A's report corrections (candidate count, overly strong claims) | [agent_a_report_point_in_time.md](agent_a_report_point_in_time.md) (the point-in-time report whose claims were later corrected) | Historical erroneous statement, preserved as produced |
| §6 — A's risk-group lower/upper convention (1,340 changed assignments) | [agent_a_correction_record.json](agent_a_correction_record.json) plus the per-threshold summaries: [agent_a_assignment_summary_primary.csv](agent_a_assignment_summary_primary.csv), [agent_a_assignment_summary_m15.csv](agent_a_assignment_summary_m15.csv), [agent_a_assignment_summary_m30.csv](agent_a_assignment_summary_m30.csv) | Contemporaneous correction outputs (assignment comparisons) |
| §6 — B's expanding-benchmark and serialization repairs (D-014, D-016, chronology clarification) | [`results/agent_b/decisions.md`](../agent_b/decisions.md) | Contemporaneous decision log; the defective development outputs were overwritten at the time and are not reconstructable (stated in the error analysis) |
| §6 — B's F1 tie handling (0.344086 → 0.310680; thresholds unchanged; 50/50 checks) | [agent_b_maintenance_report.md](agent_b_maintenance_report.md), [agent_b_alert_threshold_recomputation.csv](agent_b_alert_threshold_recomputation.csv), [agent_b_protected_artifact_comparison.csv](agent_b_protected_artifact_comparison.csv), [agent_b_changed_files_before_after.csv](agent_b_changed_files_before_after.csv), [agent_b_regression_test_results.csv](agent_b_regression_test_results.csv) | Contemporaneous maintenance package (researcher-requested maintenance, a different episode from B's autonomous development repairs) |
| §7 — C's withdrawn criticism of B's validation | [`results/audit/b02_calibration_reconciliation.json`](../audit/b02_calibration_reconciliation.json) | C's own reconciliation output |
| §8 — C's incorrect S1 PASS patterns and B Brier (v2 → v3) | [`results/audit/methodological_comparison_v2.md`](../audit/methodological_comparison_v2.md) (superseded result/conclusion sections, preserved as written) versus [`results/audit/methodological_comparison_v3.md`](../audit/methodological_comparison_v3.md) (correction), with the consolidated table [`results/audit/saved_comparisons.csv`](../audit/saved_comparisons.csv) | Superseded statements preserved unchanged; correction is a separate current document |
| §8 — C's risk-bin aggregate count (295 → 300) and comparison-universe correction | [`results/audit/a11b_aggregate_compare.csv`](../audit/a11b_aggregate_compare.csv), [`results/audit/a09_comparison_map.csv`](../audit/a09_comparison_map.csv) | C's reconciliation outputs |
| §9 — bias taxonomy application (38 / 13 / 1) | [`results/audit/bias_coverage_v2.csv`](../audit/bias_coverage_v2.csv), [`protocol/bias_taxonomy.json`](../../protocol/bias_taxonomy.json), [`protocol/audit_ontology.json`](../../protocol/audit_ontology.json) | Current matrix and definitions |
| Workflow temporary-script deviation (§5, read-only preflight) | [`results/workflow/decisions.md`](../workflow/decisions.md) | Recorded in the contemporaneous decision log |

Notes:

- Excerpts versus complete records: the files listed above are complete
  original records unless their names indicate otherwise. No erroneous
  historical statement was rewritten; superseded claims live in the v2
  document and the point-in-time report, preserved as produced.
- The retained evidence covers every episode asserted in the error analysis;
  episodes whose contemporaneous outputs were overwritten at the time
  (B's development benchmark/serialization repairs) are documented by B's
  decision log, as the error analysis itself states.
