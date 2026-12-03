# VIX Early-Warning Study — Agent A Submission

**Project:** AI Agents for Financial Risk Assessment (course 20595 Business Analytics, individual AI project)  
**Protocol:** `plan.md` v3.0  
**Run:** `agent_a` — completed autonomous analyst run, formal freeze, controlled test scoring, independent evaluation, post-evaluation diagnostic correction.  
**Primary conclusion:** **partial evidence for H1** (two of three pre-specified comparisons pass; the incremental S&P-only comparison does not).

> **Private, researcher-only repository.** It contains the analyst's session records and the historically blinded test predictions. Access must not be extended to future independent analysts (Agent B, Agent C, replication runs); doing so would compromise the independence design of the project.

## What this submission contains

| Path | Contents |
|---|---|
| `final_report.md` | Authoritative final report: phases, verified metrics, confirmatory tests, corrected diagnostics, errors, limitations |
| `README.md` | This file: contents, integrity checks, reproduction instructions |
| `protocol/` | `plan.md` v3.0, `AGENTS.md`, `clarifications.md`, the data dictionary and input contract, `data_provenance.json` |
| `data/analyst_inputs/` | Approved development inputs (train/validation features and labels, pre-2021 S&P 500 and VIX history) |
| `code/agent_a/` | Frozen analyst scripts (`audit_and_build.py`, `develop_models.py`, `fit_and_predict.py`, `model_lib.py`) — original bytes |
| `code/verification/` | Independent evaluator and validator (unmodified), the Agent A evaluation wrapper, and the archived evaluator reference copies |
| `code/correction/` | Post-evaluation correction and ZIP-reconciliation scripts |
| `environment/` | `pyproject.toml`, `uv.lock`, recorded versions |
| `artifacts/` | Nine frozen pipelines (joblib) and the four selected configurations |
| `predictions/frozen/` | Sealed test predictions without `y_true` (primary, −1.5%, −3%) |
| `predictions/evaluated/` | Audited per-date predictions joined with `y_true` |
| `validation/` | Validation predictions, metrics, bootstrap evidence, selection tables, validation risk bins and tie records per target |
| `evaluation/` | Test metrics, confirmatory tests, alert performance, manifests, console logs, runner record |
| `diagnostics_corrected/` | **Authoritative** corrected risk-bin tables, calibration figures, assignment comparisons, correction record, ZIP reconciliation |
| `historical/superseded_diagnostics/` | Superseded risk-bin tables and figures produced with the engine's `bisect_right` rule (kept for traceability) |
| `reports/` | The analyst's point-in-time report, the corrected Italian summary (v2); `reports/historical/` keeps the original Italian summary (v1) |
| `freeze/` | Hash manifest, bundle copy verification, freeze and prediction-freeze records, scoring report, bundle-path mapping |
| `maintenance/` | Pre-freeze maintenance report, hash snapshots before/after |
| `records/` | Live decision log, run manifest, recovered session transcript and export record |
| `tools/` | Verification and reproduction tools (standard library only) |

**Authoritative vs historical.** Test metrics and confirmatory tests come from the independent evaluation and are authoritative. Risk-group diagnostics and calibration figures are authoritative **only** in `diagnostics_corrected/`; the copies in `historical/superseded_diagnostics/` used a different tie rule at cut points and must not be read as the model's risk groups. The Italian summaries are retained as historical records; `final_report.md` supersedes their imprecise statements (see its Section 7).

## Integrity checks (no installation required)

Requires Python 3.12; the scripts use the standard library only. Run from the repository root:

```bash
python tools/verify_artifacts.py
python tools/reproduce_evaluation.py --output verification_run
python tools/verify_corrected_diagnostics.py --output verification_run
```

- `verify_artifacts.py` re-verifies all 53 frozen-bundle files against `freeze/hash_manifest.csv` (manifest digest `8985973F…67CDB`), the three frozen prediction hashes, the evaluator/validator hashes, and the 44 evaluation outputs against `evaluation/evaluation_completed.json`.
- `reproduce_evaluation.py` recomputes Brier, average precision, ROC-AUC, Δ_BS and the moving-block bootstrap intervals from `predictions/evaluated/` and asserts equality with `evaluation/<case>/metrics.csv` and `confirmatory_tests.csv`.
- `verify_corrected_diagnostics.py` recomputes the left-rule risk bins, tie counts, empty bins and assignment comparisons from the frozen predictions, frozen cut points and evaluated labels, and asserts equality with `diagnostics_corrected/`.

`tools/run_checks.py` runs all three in sequence. Fresh output directories are created; no source evidence is overwritten. `submission_manifest.csv` lists path, size and SHA-256 for every committed file.

## Reproducing the analysis environment

The frozen pipelines were produced with the exact pins in `environment/uv.lock` (Python 3.12.16, numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, joblib 1.6.0, matplotlib 3.11.2):

```bash
uv sync            # or: pip install -r requirements (derived from uv.lock)
```

Seed 20595 throughout. The frozen scripts keep their original internal structure and output paths; a separate portable launcher is not required to inspect them, and their relationship to the archived execution is documented in `freeze/freeze_record.json` and `freeze/scoring_report.md`.

## What can and cannot be reproduced

**Can be reproduced here:** every reported metric, confirmatory test, alert result and corrected risk-group table (from the published audited per-date predictions and frozen artifacts); every integrity hash.

**Cannot be reproduced here:**

- **Test prediction generation** — the test feature matrix (`test_features.csv`) was withheld from the analyst workspace by design and is not distributed. Regenerating predictions would require the researcher-held feature file and the frozen pipelines.
- **Independent label reconstruction** — requires the two raw sources (public datasets; their SHA-256 provenance hashes are in `protocol/data_provenance.json`, the files themselves are not redistributed).
- **Bit-for-bit retraining** across different library/hardware environments — the environment is pinned, but no universal bit-for-bit guarantee is claimed.

## Status

Agent A's analyst, evaluation and correction stages are complete. Agent B is not started. Agent C's independent audit has **not** been performed. Logging completeness across the whole project is improved by the recovered session records but remains unverified (see `final_report.md` §11), so full protocol compliance is not declared.

## Publication and access

- Repository: <https://github.com/CarolinaVittoriaBeltrami/vix-agent-a> — **private**, default branch `main`.
- Content commit (the 174 files listed in `submission_manifest.csv`): `3bbbfbb64d79cb3081a1540bfd5337a2885897a1`, tree `0c5e673ddf2df822bba824f08b9ade2f826ce95a`. It is preceded by an initialisation commit `238d5b21541f24ed28e4cedbab1a13d6b5bdf96d` containing only `.gitattributes`; GitHub's Git Data API refuses blob creation in a repository with no commits, so the first commit was created through the contents API. The same `.gitattributes` bytes belong to the submission tree.
- Later commits add only records (this section, the publication addendum in the decision log, the run manifest status and the regenerated manifest, including `submission_manifest.csv` itself); no analytical artifact is modified after the content commit.
- Publication used the GitHub REST API because no `git` or `gh` binary is installed on the preparation machine; no force-push or history rewrite was performed, and the unrelated `vix-workflow-supervised` repository was neither modified nor re-used.
- **Access restriction:** this repository must stay private and available only to the researcher. It contains historically blinded test predictions and the analyst's session records, so granting access to future independent analysts (Agent B, Agent C or any replication) would compromise the project's independence design.

## Data sources

- S&P 500 daily closes (`^GSPC`, yfinance export), SHA-256 `cdf569ff…f58958`.
- Cboe VIX daily closes, SHA-256 `89d2c4f6…b2f0b7`.

Neither is a measure of causality, and VIX is an implied-volatility index, not a probability of a loss.
