# Code guide

This directory holds the final analytical, audit, verification and reporting
code of the four components, together with the dependency files that pin the
historical environments. Each role keeps its own environment; no common
dependency version is imposed, because a different library version can change
saved-model behaviour.

Unless stated otherwise, the code under `code/<role>/` is copied unchanged
from the original repositories at the pinned commits; the curated file
locations differ from the historical snapshot layout, and that packaging
adaptation is recorded in [`results/verification/SOURCES.csv`](../results/verification/SOURCES.csv).
No statistical algorithm, decision rule, threshold or seed was changed.

| Component | Entry points (run from the directory shown) | Environment | Key inputs | Key outputs |
|---|---|---|---|---|
| **Workflow** (`code/workflow/`) | `build_common_sample.py`, then `fit_and_predict.py --stage dev`; frozen-test stage is internal to `fit_and_predict.py` and only loads saved pipelines | Python 3.12.16, pinned in `pyproject.toml`/`uv.lock` (numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, statsmodels 0.15.0, matplotlib 3.11.2, joblib 1.6.0) | `data/development/` (audited analyst inputs), `data/raw/`, and — for the frozen-test stage only — `data/test_features/test_features.csv` | `data/development/common_sample.csv` (builder output); development outputs and frozen predictions as configured in the scripts (the historical copies are under `results/workflow/`) |
| **Agent A** (`code/agent_a/`) | `audit_and_build.py`, `develop_models.py`, `fit_and_predict.py` (development and frozen-test stages); helper `model_lib.py`; post-evaluation correction in `correction/correct_risk_bins.py`; evaluation wrapper `verification/evaluate_agent_a_frozen.py` | Python 3.12.16, pinned in `environment/pyproject.toml` + `environment/uv.lock` (numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, statsmodels 0.15.0, matplotlib 3.11.2, joblib 1.6.0) | `data/development/` (approved analyst inputs); `data/test_features/test_features.csv` for the frozen-test stage | A's saved pipelines live in `results/agent_a/artifacts/`; A's validation/evaluation outputs in `results/agent_a/` |
| **Agent B** (`code/agent_b/`) | `src_agent_b/01_data_audit.py` … `06_maintenance_regression_tests.py` (Stage 1 pipeline: audit → dataset → develop → smoke test → thresholds → regression tests); frozen-stage helper `fit_and_predict.py`; researcher-side checks in `scripts/` (`verify_delivery.py`, `reproduce_evaluation.py`, `apply_frozen_models.py`, `summarise_results.py`, `lib_agentb.py`, `verify_agent_b_independently.py`) | Python 3.12.16, pinned in `pyproject.toml`/`uv.lock` (numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, statsmodels 0.15.0, scipy 1.18.1, matplotlib 3.11.2, joblib 1.6.0). Run scripts with `uv run --frozen python …` from this directory (or activate `.venv` first) | `data/development/`, `data/raw/`, and for reapplication `data/test_features/test_features.csv` | B's models in `results/agent_b/models/`, predictions and metrics in `results/agent_b/` |
| **Agent C** (`code/agent_c/`) | `audit_scripts/a01…a16_*.py` (main audit checks, stdlib only); `s1_scripts/b01…b05_*.py` (S1 supplement: budget/config accounting, calibration reconciliation, coverage matrices, bias matrix, consolidated comparison table) | Python 3.10+ standard library only | The frozen artifacts and evaluation outputs under `results/` | C's reports and structured records under `results/audit/` |
| **Verification** (`code/verification/`) | `verify_saved_results.py` (see command below); `verify_agent_a_artifacts.py`; `apply_agent_b_frozen_models.py` (needs B's pinned environment) | Standard library (except the B reapplication wrapper) | `results/`, `data/` | Fresh output directory only (never written into `results/`) |
| **Reporting** (`code/reporting/`) | `build_readme_figures.py` (see command below); dependency in `requirements.txt` (matplotlib 3.11.0) | Separate plotting environment; historical forecasting environments are not reused | `results/audit/saved_comparisons.csv`, `results/audit/saved_metrics.csv`, `results/audit/model3_risk_groups.csv` | `assets/figures/*.png` and `*.svg` |

## Consolidated verification (from the repository root)

Python 3.10 or later, standard library only. **Each run needs a new output
directory**; the script refuses an existing one:

```bash
python code/verification/verify_saved_results.py --repo-root . --output-dir local_checks/reader_check
```

This recomputes 45 Brier Scores from the saved evaluated predictions and
reconciles all 63 comparison rows against C's consolidated table
(`results/audit/saved_comparisons.csv`, a byte-preserving copy of the original
saved source). It does not rerun the bootstrap, reconstruct labels from raw
prices, fit models or certify historical isolation. Generated `local_checks/`
directories are not committed.

Additional checks, each with its own fresh output directory:

```bash
python code/verification/verify_agent_a_artifacts.py --repo-root . --output-dir local_checks/agent_a_artifacts
```

verifies Agent A's 53 frozen-bundle rows against its original freeze manifest,
translated to the curated layout (51 verified; the two maintenance-reference
duplicates are excluded by the manifest itself).

```bash
cd code/agent_b
uv run --frozen python ..\verification\apply_agent_b_frozen_models.py --repo-root ..\.. --output-dir ..\..\local_checks\agent_b_models
```

re-applies B's saved models to the released test features without fitting
(numerical equivalence, tolerance 1e-12). This is a saved-model application
check, not a metric recomputation and not a fitting rerun. It requires the
pinned B environment and was not executed during packaging; the historical
delivery's own reapplication record remains in B's frozen records.

## What is adapted, and what is not

- Path constants inside `code/verification/verify_saved_results.py` and
  `code/reporting/build_readme_figures.py` were translated to the curated
  layout; their logic, tolerances and expected values are unchanged. Neither
  file is byte-identical to its original; both note the adaptation in their
  docstrings.
- `code/verification/verify_agent_a_artifacts.py` and
  `code/verification/apply_agent_b_frozen_models.py` are new thin wrappers
  around Agent A's frozen manifest and Agent B's frozen application logic;
  the frozen originals are retained unchanged under `code/agent_a/tools_original/`
  and `code/agent_b/scripts/`.
- Everything else under `code/` is byte-identical to the pinned source commits
  (per-file hashes in `results/verification/SOURCES.csv`).
- Historical execution details (absolute paths, original working directories)
  are part of the frozen evidence and are documented in each role's decision
  logs and run manifests; they were not rewritten for portability.
