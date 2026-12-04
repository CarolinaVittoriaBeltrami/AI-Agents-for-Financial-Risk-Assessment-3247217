# Code guide

This directory holds the final analytical, audit, verification and reporting
code of the four components, together with the dependency files that pin the
historical environments. Each role keeps its own environment; no common
dependency version is imposed, because a different library version can change
saved-model behaviour.

Scripts resolve their inputs relative to their own file location or to the
repository root; none requires this repository to sit at a specific path or
user directory, except where explicitly noted below. Adapted files are
**not** byte-identical to their historical sources; per-file original
locations, hashes and adaptation notes are in
[`results/verification/SOURCES.csv`](../results/verification/SOURCES.csv),
and the historical bytes remain in this repository's Git history (baseline
commit `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`). No statistical method,
feature definition, threshold, calibration choice, seed or saved numerical
result was changed by any adaptation.

## Command categories used in this guide

1. **Verified in the curated layout** — executed during this revision with
   fresh output directories; results recorded in
   [`results/verification/README.md`](../results/verification/README.md).
2. **Runnable; requires an additional environment or archived material** —
   the command works from a fresh clone once the noted prerequisite is
   present; it was **not** executed during this revision.
3. **Historical scripts** — retained unchanged for provenance; they expect
   the historical working layout (documented per case) and are not presented
   as directly runnable here.

## Entry points per role

| Component | Entry points (script-relative roots; see notes) | Environment | Key inputs | Key outputs |
|---|---|---|---|---|
| **Workflow** (`code/workflow/`) | `audit_step1_structure.py`, `audit_step2_integrity_v2.py` (stdlib audits); `build_common_sample.py`; `fit_and_predict.py --stage dev` (fits models — excluded from verification); frozen-test stage inside `fit_and_predict.py` (loads saved pipelines only) | Python 3.12.16 pins in `pyproject.toml`/`uv.lock` (numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, statsmodels 0.15.0, matplotlib 3.11.2, joblib 1.6.0); the two audit scripts are stdlib-only | `analyst_inputs/` — **provided by the audit sandbox** from `data/development/`; `data/raw/` | Audit CSVs; development outputs and frozen predictions (historical copies under `results/workflow/`) |
| **Agent A** (`code/agent_a/`) | `audit_and_build.py`, `develop_models.py`, `fit_and_predict.py`, `model_lib.py`; correction `correction/correct_risk_bins.py`; evaluation wrapper `verification/evaluate_agent_a_frozen.py` | Same pinned environment (`environment/uv.lock`) | `analyst_inputs/` (provided by a sandbox built the same way as the workflow's); `data/test_features/test_features.csv` for the frozen-test stage | Saved pipelines in `results/agent_a/artifacts/`; outputs in `results/agent_a/` |
| **Agent B** (`code/agent_b/`) | `src_agent_b/01_data_audit.py` … `06_maintenance_regression_tests.py`; frozen-stage helper `fit_and_predict.py`; researcher checks `scripts/verify_delivery.py`, `scripts/reproduce_evaluation.py`, `scripts/apply_frozen_models.py`, `scripts/summarise_results.py`, `scripts/verify_agent_b_independently.py` | Pinned environment (`pyproject.toml`/`uv.lock`); run with `uv run --frozen python …` from this directory; `scripts/verify_delivery.py` is stdlib-only | Sandbox `analyst_inputs/` from `data/development/`; `data/test_features/test_features.csv` for reapplication | Models in `results/agent_b/models/`; predictions/metrics in `results/agent_b/` |
| **Agent C** (`code/agent_c/`) | `audit_scripts/a01…a16_*.py`; `s1_scripts/b01…b05_*.py` (all stdlib-only) | Python 3.10+ standard library | Historical C workspace layout — **archived material** (see below) | Audit outputs (delivered under `results/audit/`) |
| **Verification** (`code/verification/`) | see commands below | standard library (except B reapplication) | `results/`, `data/`, Git history for materializers | fresh `local_checks/` directories only |
| **Reporting** (`code/reporting/`) | `build_readme_figures.py`; `requirements.txt` (matplotlib 3.11.0) | separate plotting environment | `results/audit/*.csv` | `assets/figures/` |

## 1. Commands verified in the curated layout

All commands run from the repository root, Python 3.10+ (assembly used
CPython 3.14.6). Every output directory is fresh; `local_checks/` is
gitignored and never committed.

```bash
python code/verification/verify_saved_results.py --repo-root . --output-dir local_checks/reader_check
```

Recomputes 45 Brier Scores from the saved evaluated predictions and
reconciles all 63 comparison rows against C's consolidated table
(`results/audit/saved_comparisons.csv`). Not a model reapplication, not a
fitting rerun, no bootstrap rerun, no label reconstruction.

```bash
python code/verification/verify_agent_a_artifacts.py --repo-root . --output-dir local_checks/agent_a_artifacts
```

Re-verifies Agent A's 53-row original freeze manifest against the curated
layout (51 verified; 2 maintenance-reference duplicates excluded by the
manifest itself).

```bash
python code/verification/run_workflow_audit_sandbox.py --repo-root . --output-dir local_checks/workflow_audit_sandbox
```

Builds a fresh compatibility sandbox (`analyst_inputs/` copied from
`data/development/`, frozen workflow scripts copied unchanged into
`src/workflow/`) and executes `audit_step1_structure.py` and
`audit_step2_integrity_v2.py` there with the current interpreter. Every
produced audit CSV must be **byte-identical** to the frozen original under
`results/workflow/` — a failed subprocess, a missing output or a byte
difference makes the run fail with a nonzero exit code and a clear report
(the failure modes were verified with disposable fixtures: altered
reference, missing reference, missing output). Stdlib only; no fitting.

```bash
python code/verification/materialize_historical_layout.py agent-b-delivery --repo-root . --output-dir local_checks/agent_b_delivery
```

Materializes Agent B's historical `delivery/` tree byte-for-byte from Git
history (baseline commit `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`; 331
inventoried files). **Requires a full Git clone containing that commit** —
it cannot run from an extracted ZIP; the tool verifies Git, the baseline
commit and every source path before writing anything (a wrong or missing
baseline fails cleanly with no partial output tree).

Then re-run B's frozen inventory verifier unchanged against the
materialized delivery (result at packaging: 331/331 matched, run-manifest
prefix preserved, PASSED). Environment variable, POSIX shell:

```bash
export VIX_AGENT_B_DELIVERY="$PWD/local_checks/agent_b_delivery"
python code/agent_b/scripts/verify_delivery.py --output local_checks/agent_b_delivery_check
```

Windows CMD equivalent: `set VIX_AGENT_B_DELIVERY=%CD%\local_checks\agent_b_delivery`.
Windows PowerShell: `$env:VIX_AGENT_B_DELIVERY = "$PWD\local_checks\agent_b_delivery"`.

```bash
python code/verification/materialize_historical_layout.py agent-a-bundle --repo-root . --output-dir local_checks/agent_a_freeze_dir
```

Materializes Agent A's historical freeze directory (bundle/ plus records;
56 files, 0 hash mismatches) for the commands in category 2 below.

```bash
python code/reporting/build_readme_figures.py --project-root . --results-dir results
```

Regenerates the README figures (PNG + SVG) from `results/audit/`.

```bash
python code/agent_a/correction/correct_risk_bins.py
```

Re-executes Agent A's post-evaluation diagnostic correction (matplotlib
required) against the materialized freeze bundle, the curated evaluation
outputs and the retained **original** pre-correction risk-bin tables
(`results/agent_a/original_risk_bins/` — see its README; these are the
engine's bisect_right diagnostics, not the corrected tables). Outputs go
exclusively to a fresh `local_checks/agent_a_diagnostic_correction/`;
at packaging the fresh corrected tables were byte-identical to the
delivered `results/agent_a/diagnostics_corrected/` copies. To redirect,
set `VIX_AGENT_A_CORR_OUT`; to use a different freeze directory, set
`VIX_AGENT_A_FREEZE_DIR`.

## 2. Runnable; requires an additional environment or archived material

These commands work from a fresh clone but need the pinned historical
environment and/or researcher-held archived inputs. They were **not**
executed during this revision and must not be described as verified.

- **Agent A / Agent B / workflow development stages (fitting):**
  `build_common_sample.py`, `fit_and_predict.py --stage dev`,
  A's `develop_models.py`, B's `03_develop_models.py` etc. These fit models;
  running them is a new analysis, not a verification, and is excluded. A
  sandbox for them is built exactly like the audit sandbox above (copy the
  role's scripts into `local_checks/<role>_sandbox/src/...`, provide
  `analyst_inputs/` from `data/development/`, and run inside the pinned
  environment with fresh output paths).
- **Saved-model reapplication (no fitting)** —
  `python code/verification/apply_agent_b_frozen_models.py --repo-root .
  --output-dir local_checks/agent_b_models` requires B's pinned environment
  (`cd code/agent_b && uv sync --frozen`). It re-applies the saved pipelines
  to `data/test_features/test_features.csv` (released in this repository)
  and compares with the frozen probabilities (tolerance 1e-12). Not executed
  during packaging; the historical delivery's own reapplication record
  (max deviation ≈ 2.6e-15) is in B's frozen records in Git history.
- **Agent A's evaluation wrapper** —
  `code/agent_a/verification/evaluate_agent_a_frozen.py` (pinned A
  environment; it loads joblib models): materialize the historical freeze
  bundle first with
  `python code/verification/materialize_historical_layout.py agent-a-bundle
  --repo-root . --output-dir local_checks/agent_a_freeze_dir` (56 files,
  hashes verified at packaging), then set `VIX_AGENT_A_FREEZE_DIR`. Its
  prepared-data input now resolves by default to the recovered release
  record packaged at `data/test_features/data_access_manifest.json`
  (byte-identical copy of the researcher-held manifest, 2026-12-05;
  SHA-256 in SOURCES.csv); the `VIX_AGENT_A_PREPARED` override remains
  available. Outputs default to fresh `local_checks/` directories.
  Not executed here (pinned environment required). The **diagnostic
  correction** (`code/agent_a/correction/correct_risk_bins.py`, matplotlib
  only) is verified in category 1 and no longer belongs to this group.
- **Agent B's historical evaluation/model-application scripts**
  (`scripts/reproduce_evaluation.py`, `scripts/apply_frozen_models.py`,
  `scripts/verify_agent_b_independently.py`): runnable against a sandbox
  delivery built as above (set `VIX_AGENT_B_DELIVERY`), inside the pinned B
  environment; not executed here.
- **Workflow frozen-test stage** (`fit_and_predict.py` with test features):
  loads saved pipelines only; requires the pinned workflow environment; not
  executed here.

## 3. Historical scripts (retained unchanged; not directly runnable here)

- **Agent C's audit scripts** (`code/agent_c/audit_scripts/`,
  `code/agent_c/s1_scripts/`): the actual scripts that produced the delivered
  audit. Their historical absolute workspace path
  (`C:\Users\carol\vix-agent-c`) was replaced (2026-12-05) by a
  repository-relative root with an override: set `VIX_AUDIT_ROOT` to a
  directory containing the archived historical C workspace layout
  (`audit_ontology.json`, `results/audit/C_authorized_20261122_172107/…`,
  `results/audit/S1_supplement_20261127_124513/…`, `inputs/…`), documented in
  [`results/audit/audit_run_manifest.md`](../results/audit/audit_run_manifest.md);
  `VIX_AUDIT_ONTOLOGY` can point directly at the curated
  [`protocol/audit_ontology.json`](../protocol/audit_ontology.json). With the
  default (repository root) they fail with clear missing-file errors. Several
  required inputs (analyst workspaces, session databases) exist only in the
  archived materials. `a16_structured_records_v3.py` embeds the historical
  workspace directory string inside its generated record as historical
  provenance; that string is data, not a path lookup.
- **Agent A's original tools** (`code/agent_a/tools_original/`): frozen
  verifiers for A's original snapshot layout; the curated-layout equivalent
  is `code/verification/verify_agent_a_artifacts.py` (verified above).
- **Workflow's `verification/prepare_data_access.py`**: historical
  researcher tool that built the restricted analyst-input package; kept for
  provenance (its outputs correspond to the curated `data/development/`).
- **Agent B's `src_agent_b/05/06` regression-maintenance scripts**: executed
  historically inside B's sandboxed maintenance workspace; inputs come from
  the archived materials.

## Notes

- The audit/evaluation outputs of the historical runs are the delivered
  frozen results; the retained code documents exactly how they were
  produced. Re-running fitting stages would be new analysis, not
  verification, and is excluded from this revision's scope.
- Absolute machine paths survive only inside historical record *data*
  (e.g. `a16_structured_records_v3.py` embeds the historical workspace
  directory string in its output record) and in Git-history snapshots; no
  executed code path depends on them.
- `code/agent_b/.gitattributes` (`* -text`) preserves byte-exact checkouts
  for B's subtree; do not add `core.autocrlf=true` for that subtree.
