# Pre-freeze maintenance report — Agent B

- Maintenance directory: `results/agent_b/prefreeze_maintenance/20261119T183254/`
- Date: 2026-11-19
- Run ID: `agent_b`
- Agent role: Independent Analyst B
- Trigger: researcher-requested pre-freeze maintenance, separate from the
  original autonomous development work.
- Status: maintenance complete; Stage 1 remains frozen awaiting researcher hash
  capture and test-feature release. No test data were present or accessed.

## 1. Scope and non-goals

Authorised scope:

1. Harden `fit_and_predict.py` against overwrite, path aliases, schema and
   value defects, date-window violations and partial writes.
2. Fix the alert-threshold helper so tied predicted probabilities are evaluated
   as one group and the reported F1 is attainable by `p >= threshold`.
3. Regenerate **only** the alert-threshold diagnostics from the existing saved
   validation predictions.
4. Harden the data audit so it aborts before writing production derived
   datasets when integrity checks fail.
5. Correct the candidate-count wording and separate calibration selection in
   `report.md`.
6. Append a chronology clarification to `decisions.md` without rewriting
   historical entries.
7. Prove that every protected artefact is byte-identical.

Explicit non-goals, all respected:

- No model development rerun, no candidate reselection, no refit, no
  recalibration, no change to the modelling sample.
- No change to `plan.md`, `AGENTS.md`, `clarifications.md`, the run manifest,
  the Python environment or any researcher-side evaluator.
- No test features requested, read or reconstructed; no test outcome accessed.

## 2. Backups of originals

All affected code, diagnostics and documentation were copied before editing:

- `original/src_agent_b/` - the seven original `.py` files.
- `original/results/` — `report.md`, `decisions.md`, `data_integrity_report.md`,
  `alert_threshold_frozen.json`, validation metrics/bootstrap/predictions,
  risk bins and `artifact_inventory.csv`.
- `original/thresholds_thr_1p5/`, `original/thresholds_thr_3p0/` — the
  threshold-specific alert JSON, metrics, bootstrap, predictions, risk bins and
  pipeline config.

The original frozen JSONs are preserved verbatim; the regenerated versions are
new files at the same paths, as requested.

## 3. Protected artefacts — before/after SHA-256 proof

Baseline: `protected_sha256_before.csv` (24 files).
After: `protected_sha256_after.csv`.
Comparison: `protected_artifact_comparison.csv`.

Result: **24 of 24 protected artefacts are byte-identical** (same SHA-256 and
same size). This covers:

- all 9 `*.joblib` model artefacts (3 models × 3 thresholds);
- all 3 `pipeline_config.json` files;
- all 3 `validation_predictions.csv` files;
- all 3 `risk_bins_frozen.json` files;
- all 6 validation metrics/bootstrap CSVs.

Therefore no fitted pipeline, configuration, prediction, risk-bin assignment,
metric or bootstrap result changed during this maintenance.

## 4. `fit_and_predict.py` hardening

Changes:

1. **No overwrite.** `predict-frozen` refuses any existing primary output or
   risk-bin output. The previous file is preserved and the command exits 1.
2. **Alias detection.** Input features, primary output, risk-bin output, the
   frozen configuration, each frozen model and the frozen risk-bin file are
   resolved to case-insensitive absolute paths. Any two roles resolving to the
   same file abort the run.
3. **Validate before writing.** Threshold support, aliases, required artefacts,
   destination availability, configuration consistency, input schema, feature
   values and date windows are all checked before prediction begins. Nothing is
   written on failure.
4. **Input content checks.** Non-empty file, non-empty row set, unique raw and
   parsed column names, and exactly the documented seven-column schema
   (`feature_date, outcome_date` + the five Model 3 features). Any `y_true`,
   `p_expanding` or other unexpected column is rejected.
5. **Value checks.** Every feature must be numeric and finite; NaN, empty
   fields, `inf`/`-inf` and text are rejected.
6. **Date checks.** Dates must parse as `YYYY-MM-DD`, be unique and
   chronological, with `feature_date < outcome_date`; outcome dates must lie in
   **2021-01-01 … 2025-12-31**; feature dates must lie in
   **2020-12-31 … 2025-12-31**. The 2020-12-31 feature date is allowed because
   its outcome is the first 2021 session.
7. **Mechanics-mode isolation.** `--allow-non-test-dates` exists only for
   smoke-testing on validation rows. It relaxes only the lower outcome-date
   window to 2000-01-01; the schema, value, uniqueness, chronology, future-date
   ban (`> 2025-12-31`) and alias rules remain active. `04_frozen_stage_smoke_test.py`
   first proves that the default mode rejects validation dates, then exercises
   the pipeline explicitly in mechanics mode.
8. **No fitting or selection.** `predict-frozen` loads fitted artefacts,
   asserts `classes_` exists, applies `predict_proba` and the saved calibrator.
   It does not fit, refit, calibrate or select anything.
9. **Atomic output.** Outputs go to a temporary file in the destination
   directory and are renamed into place; a failure leaves no partial CSV that
   could be mistaken for a frozen prediction.

Smoke test after hardening (validation rows, mechanics mode only):

- `04_frozen_stage_smoke_test.py` passed at all three thresholds;
- strict mode rejected the validation rows and created no file;
- 1,259 rows per threshold, exact contract columns, no nulls, no duplicate
  outcome dates, all probabilities inside [0, 1].

## 5. Alert-threshold defect and correction

### 5.1 Defect

The original `select_alert_threshold` sorted probabilities and computed
precision/recall/F1 cumulatively along the sorted array. With tied predicted
probabilities, an observation in the middle of a tied block can be treated as
the cut point. The reported F1 then belongs to an arbitrary prefix, not to the
actual classification `p >= threshold`, and can be unattainable.

New helper: `src/agent_b/alert_thresholds.py`. It enumerates unique predicted
probabilities (descending), classifies the whole data set with
`p >= threshold` for each, and selects by the declared rule: highest F1, then
highest recall, then highest threshold. It also records the exact F1 fraction
and cross-checks that the reported metrics are reproducible from a fresh
classification.

### 5.2 Synthetic regression case

Input:

- `p = [0.9, 0.9, 0.8, 0.8, 0.7, 0.7, 0.6, 0.6]`
- `y = [0, 0, 1, 1, 0, 0, 1, 0]`

At `p >= 0.8`: tp = 2, fp = 2, fn = 1, so F1 = **4/7 = 0.5714**, the best of all
candidate thresholds. The old cumulative-prefix helper selected **0.6** (with
an unreachable reported F1); the new helper selects **0.8**. This case is a
permanent regression test.

### 5.3 Regeneration scope

Script: `src/agent_b/05_recompute_alert_thresholds.py`.
Inputs: the three existing `validation_predictions.csv` files.
Outputs: only the three `alert_threshold_frozen.json` files, plus
`alert_threshold_recomputation.csv`.

No model, prediction, metric, bootstrap result or risk bin was touched. The
script records the prediction-file SHA-256 before and after recomputation.

### 5.4 Results

| Loss | Model | Old reported F1 | Reachable F1 at old threshold | New F1 | Threshold changed |
|---|---|---|---|---|---|
| -2.0% | S&P-only | 0.339623 | 0.339623 | 0.339623 | no |
| -2.0% | Model 1 | 0.280992 | 0.278689 | 0.278689 | no |
| -2.0% | Model 3 | 0.344086 | 0.310680 | **0.310680** | no |
| -1.5% | S&P-only | 0.287582 | 0.287582 | 0.287582 | no |
| -1.5% | Model 1 | 0.324324 | 0.322148 | 0.322148 | no |
| -1.5% | Model 3 | 0.339350 | 0.339350 | 0.339350 | no |
| -3.0% | S&P-only | 0.305085 | 0.305085 | 0.305085 | no |
| -3.0% | Model 1 | 0.333333 | 0.333333 | 0.333333 | no |
| -3.0% | Model 3 | 0.400000 | 0.400000 | 0.400000 | no |

The confirmed primary-threshold instance is Model 3 at -2%: 16 true positives,
37 false positives, 34 false negatives → precision 16/53 = 0.301887, recall
16/50 = 0.320000, F1 = **32/103 = 0.310680**. The old value 0.344086 was not
attainable by `p >= 0.1778`.

No selected alert threshold changed on the real validation data. The defect
affected the reported F1 for ties, not the chosen cut points.

## 6. Audit hardening

New module: `src/agent_b/audit_checks.py`. Pure checks return failure records;
callers decide when to abort.

`01_data_audit.py` now aborts **before** writing
`data/derived/agent_b/features_all_restricted_sessions.csv` and
`eligible_common_sample.csv` when any of the following is detected:

- missing required columns, empty frames;
- duplicate `(feature_date, outcome_date)` pairs, duplicate feature or outcome
  dates, unparseable dates, non-chronological outcomes, `feature_date >= outcome_date`;
- non-numeric or non-finite feature values;
- illegal partition labels or non-binary targets;
- date pairs present only in the supplied package or only in the recomputation;
- feature discrepancies beyond 1e-9;
- target mismatches against the recomputed next-day return;
- partition mismatches against the chronological split rule.

Failure evidence is written to `audit_failures.csv` (default
`results/agent_b/audit/`; a `--failure-dir` option supports isolated tests). The
script exits non-zero and states that production derived datasets were not
written.

`02_build_dataset.py` applies the same checks before writing
`modelling_dataset.csv`, `partition_counts.csv` and `dataset_fingerprint.csv`,
and additionally verifies that the three threshold labels are binary and
nested (`-1.5%` contains `-2.0%` contains `-3.0%`). Failure evidence goes to
`build_dataset_failures.csv`, and no production dataset is written.

No change was made to the approved restricted inputs.

## 7. Documentation corrections

`report.md`:

- Section 3 now states **24 base candidates per threshold for Model 1, 24 for
  Model 3, and 8 for the S&P-only control** (restricted to Model 3's selected
  family), instead of the ambiguous "24 candidates per model".
- Calibration selection is described as a separate, later step, not part of the
  24/24/8 counts.
- Section 6 now states that F1 is evaluated on tie groups and gives the
  attainable Model 3 primary-threshold value 32/103 = 0.3107.
- Limitation 1 uses the corrected candidate counts.

`decisions.md`:

- A dated chronology clarification was **appended**; historical entries were
  not rewritten.
- It distinguishes declared decision times from tool execution and file-write
  times, records the known anchors (first successful `decisions.md` write at
  12:05 CET; expanding-baseline repair ≈12:41 CET; pickling repair ≈12:27 CET),
  and explicitly does not invent missing timestamps.
- It restates the 24/24/8 search budget to remove the ambiguity in D-005.

`artifact_inventory.csv` was regenerated because the code, report, decisions and
alert diagnostics changed. The pre-maintenance inventory is preserved under
`original/results/`. This inventory remains informational; the researcher owns
the official freeze hashes.

## 8. Verification performed

Test harness: `src/agent_b/06_maintenance_regression_tests.py`.
Command:

```powershell
uv run python src/agent_b/06_maintenance_regression_tests.py --maintenance-dir results/agent_b/prefreeze_maintenance/20261119T183254
```

Result: **50 / 50 tests passed** (`tests/regression_test_summary.json`,
`tests/regression_test_results.csv`).

Coverage:

- **Alert ties:** the synthetic 4/7 case; a tie block where the old helper
  reported an unreachable F1; all 9 saved model×threshold combinations reproduce
  their own confusion-matrix F1; Model 3 primary equals 32/103.
- **Frozen contract:** strict rejection of validation dates with no file
  written; acceptance of the 2020-12-31/2021-01-04 boundary; rejection of
  future dates even in mechanics mode; refusal to overwrite; aliases among
  input/output/risk-bins/config/model/frozen-risk-bins; unsupported threshold; missing, extra or
  outcome columns; empty and header-only files; duplicate column names;
  infinite, missing and non-numeric features; duplicate feature dates;
  `feature_date >= outcome_date`; output contract columns.
- **Audit checks:** duplicate date pairs, missing columns, non-finite values,
  illegal partitions, non-binary targets, empty frames, date pairs only on one
  side, feature discrepancy, target mismatch, partition mismatch.
- **Isolated integration:** clean approved inputs run `01_data_audit.py`
  successfully in a copied project root; a duplicate-package-row copy makes
  `01` and `02` exit non-zero, write failure evidence, and leave no production
  derived dataset. All integration runs used copies under
  `tests/isolated_audit_*`; no production development script was rerun.
- **No data drift from hardening:** running the hardened `01` and `02` on clean
  inputs in the isolated copy reproduced all five derived/data outputs
  byte-identically to production (`derived_reproduction_check.csv`):
  `features_all_restricted_sessions.csv`, `eligible_common_sample.csv`,
  `modelling_dataset.csv`, `partition_counts.csv` and
  `dataset_fingerprint.csv`.

Additional syntax check: all eleven `src/agent_b/*.py` files compile
(`python -m py_compile`, exit 0).

## 9. Files changed

See `changed_files_before_after.csv` for SHA-256 values.

Modified:

- `src/agent_b/01_data_audit.py`
- `src/agent_b/02_build_dataset.py`
- `src/agent_b/03_develop_models.py` (threshold helper now delegates to the
  tie-safe module; no other logic changed)
- `src/agent_b/04_frozen_stage_smoke_test.py`
- `src/agent_b/fit_and_predict.py`
- `results/agent_b/report.md`
- `results/agent_b/decisions.md`
- `results/agent_b/artifact_inventory.csv`
- `results/agent_b/alert_threshold_frozen.json` (diagnostic only)
- `results/agent_b/thresholds/thr_1p5/alert_threshold_frozen.json`
- `results/agent_b/thresholds/thr_3p0/alert_threshold_frozen.json`

Added:

- `src/agent_b/alert_thresholds.py`
- `src/agent_b/audit_checks.py`
- `src/agent_b/05_recompute_alert_thresholds.py`
- `src/agent_b/06_maintenance_regression_tests.py`

Intentionally unchanged:

- `plan.md`, `AGENTS.md`, `clarifications.md`
- `results/agent_b/run_manifest.md`
- `src/agent_b/run_common.py`, `src/agent_b/calibration_utils.py`
- all 24 protected artefacts listed in section 3
- `data/raw/` (never read or modified)

## 10. Residual limitations

- The alert-threshold fix corrects the diagnostic evaluation only. It does not
  change any model, threshold, prediction or validation metric, and it is not
  evidence about test-period performance.
- The audit hardening aborts on detected defects; it does not repair a corrupt
  approved input. If a future audit fails, the researcher must decide how to
  proceed.
- The isolated integration tests copy approved analyst inputs into the
  maintenance directory. Those copies remain inside the Agent B workspace and
  contain no test features or outcomes.
- File hashes prove that protected artefacts did not change. They do not prove
  that no test outcome was ever accessible; the access arrangement and its
  limitation remain as documented in the run manifest and report.

## 11. Handoff state

- Stage 1 analyst work remains complete.
- Test predictions have **not** been generated.
- Independent evaluation has **not** been started and is not claimed.
- The researcher can now capture freeze hashes for the final
  `fit_and_predict.py`, the saved pipelines/configuration and this maintenance
  record, then release test features for the frozen stage.
