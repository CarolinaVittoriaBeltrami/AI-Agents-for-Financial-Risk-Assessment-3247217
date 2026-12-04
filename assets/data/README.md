# README figure data notes

These packaged CSVs carry the values plotted in the repository README.
They are derived reporting copies of saved evidence; every plotted number
is read, not recomputed. Regenerate them with:

```bash
python scripts/build_readme_figures.py --project-root . --results-dir evidence/results
```

| File | Saved source(s) | Transformation |
|---|---|---|
| `saved_comparisons.csv` | `evidence/audit/S1_supplement_20261127_124513/outputs/b05_saved_comparisons_table.csv` | Byte-preserving verbatim copy of C's consolidated 63-row comparison table, including its original UTF-8 BOM (13,286 bytes; identical SHA-256 to the source). |
| `saved_metrics.csv` | `evidence/results/verification/agent_a_evaluation_20261117_182907/robustness_m15/metrics.csv; evidence/results/verification/agent_a_evaluation_20261117_182907/primary/metrics.csv; evidence/results/verification/agent_a_evaluation_20261117_182907/robustness_m30/metrics.csv; evidence/results/verification/agent_b_evaluation_20261119_194851_241/thr_1p5/metrics.csv; evidence/results/verification/agent_b_evaluation_20261119_194851_241/primary/metrics.csv; evidence/results/verification/agent_b_evaluation_20261119_194851_241/thr_3p0/metrics.csv; evidence/results/workflow_independent_evaluation/robustness_m15/metrics.csv; evidence/results/workflow_independent_evaluation/primary/metrics.csv; evidence/results/workflow_independent_evaluation/robustness_m30/metrics.csv` | Concatenation of the nine saved metric files (5 models × 9 run-threshold datasets); run/threshold/source_path columns added for traceability; no value recomputed. |
| `primary_model3_risk_groups.csv` | `evidence/results/workflow_independent_evaluation/primary/risk_bins.csv; evidence/results/verification/agent_a_diagnostic_correction_20261117_184237/primary/corrected_risk_bins_models.csv; evidence/results/verification/agent_b_evaluation_20261119_194851_241/primary/risk_bins.csv` | Primary Model 3 risk groups per run. Agent A rows come from its corrected diagnostic table (Model 3 assignments were unchanged by that correction); validation_bin_edges for A are the unchanged frozen cut points recorded in the original evaluation table. |

## SHA-256 of the saved source files at packaging time

- `evidence/audit/S1_supplement_20261127_124513/outputs/b05_saved_comparisons_table.csv` — `ffc7e6e9050ea6d55300edeaad50130f9c81012368c03023606c4894a4c9f0ad`
- `evidence/results/verification/agent_a_evaluation_20261117_182907/robustness_m15/metrics.csv` — `66d4d0fb9f78c49dd8de457c6bdf2e02485f05bd58b87ab0d59584522f7dc389`
- `evidence/results/verification/agent_a_evaluation_20261117_182907/primary/metrics.csv` — `95ec28dd212441aa753c85c9b7af52d668d5591d6cd0e6d1808e6b58780d1948`
- `evidence/results/verification/agent_a_evaluation_20261117_182907/robustness_m30/metrics.csv` — `bf13438987d3d767ccbeef91d72381378cd05f66765567852550bc5adda51d34`
- `evidence/results/verification/agent_b_evaluation_20261119_194851_241/thr_1p5/metrics.csv` — `58a8d2b67873cc49ebb891901fa018a5e1d586a2e332e49dff7955a101b75ee3`
- `evidence/results/verification/agent_b_evaluation_20261119_194851_241/primary/metrics.csv` — `64603206c8d5dca38143d51979d685ea92b1e27c2997942877e5a42cd886b859`
- `evidence/results/verification/agent_b_evaluation_20261119_194851_241/thr_3p0/metrics.csv` — `6f7a435f32cd93eda83c8a897668e41837932eac3bc7ee6db4918758e9a1bd45`
- `evidence/results/workflow_independent_evaluation/robustness_m15/metrics.csv` — `2baee25073b7b480912a9702b975f9b8e557a0832571f9f579317d77300ee7fb`
- `evidence/results/workflow_independent_evaluation/primary/metrics.csv` — `f3a9b8fb838dd9478b82fa396a7270064a08454929ad544f87a16c8910b5833c`
- `evidence/results/workflow_independent_evaluation/robustness_m30/metrics.csv` — `bf47c8ec9165f104d9d9d0f071fa6c09af1f3bf315c0926b79ff5c022d9eca3e`
- `evidence/results/verification/agent_a_diagnostic_correction_20261117_184237/primary/corrected_risk_bins_models.csv` — `4fd3d63c765f07f2962a9d6100fb9c1b17bbea4bbd87244bfed0926a44f0bd29`
- `evidence/results/workflow_independent_evaluation/primary/risk_bins.csv` — `13de66dca18a073914fdce578eda11865268a62673bc4a1dffa1c2223d35c8f9`
- `evidence/results/verification/agent_b_evaluation_20261119_194851_241/primary/risk_bins.csv` — `7545fa3d2ee4c786da36fab7739480f6320013bcda768f8ed85f6c5c67ce2906`
- `evidence/results/verification/agent_a_evaluation_20261117_182907/primary/risk_bins.csv` — `a606e0b645b09beada58ad97d40663bcad388e445a3b7b4f46b443d2b2bd0a48`

## Limits

- Figures summarize already-saved results; no model, interval, decision rule or
  threshold is changed, and the bootstrap is never rerun.
- Axis scale: Brier differences multiplied by 1,000 for readability (ΔBS × 1,000).
- Calibration points are descriptive group summaries defined by validation-frozen
  cut points; group sizes differ across runs and B's G2 is empty.
- The plotting environment is separate from the historical forecasting environments
  (see requirements-figures.txt; Matplotlib 3.11.0).
