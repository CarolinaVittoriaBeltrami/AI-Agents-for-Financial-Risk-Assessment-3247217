# Report — Agent A, Stage 1 (Development and Validation)

**Run ID:** agent_a · **Protocol:** plan.md v3.0 · **Date:** 2026-11-17
**Execution:** AUTONOMOUS RUN, supervised-mode restrictions observed where applicable.
**LLM:** GLM-5.3-Flash Free (provider `opencode`, id `glm-5.3-flash-free`; exact revision not exposed by the harness — recorded in decisions.md D-003). The statistical models below are scikit-learn estimators, not the LLM.
**Python:** 3.12.16 via `C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe`; numpy 2.5.4, pandas 3.1.1, matplotlib 3.11.2, scikit-learn 1.9.1 (see `selected_config.json` → `environment`). Seed **20595** everywhere.
**Status: STAGE 1 COMPLETE — AWAITING RESEARCHER FREEZE.** No test data was accessed, requested or reconstructed. No test prediction was generated outside the smoke test with synthetic 2099-dated rows (deleted afterwards, D-010).

---

## 1. Scope and question

Can VIX-based indicators improve out-of-sample probabilistic forecasts of a next-session S&P 500 loss of at least 2% (`y_true = 1` iff `r_(t+1) <= -0.02`, inclusive), (i) versus event-frequency benchmarks and (ii) incrementally versus an algorithm-matched S&P-only model (plan.md H1)? This stage covers **development and validation only**; the confirmatory decision rule is evaluated by the independent researcher-controlled evaluator on 2021–2025 test outcomes.

## 2. Data audit and verification (evidence: `data_integrity_report.md`, `audit_facts.json`; script `src/agent_a/audit_and_build.py`)

- Restricted S&P input: **5,284** rows, 2000-01-03 → 2020-12-31, 0 duplicates, 0 missing, strictly increasing. 3-line header verified; `Price` column = dates; `Close` used.
- Restricted VIX input: **7,809** rows, 1990-01-02 → 2020-12-31, 0 duplicates, 0 missing; **2,524 pre-2000 rows used only as historical window inputs** (permitted by plan.md §2). 47 OHLC ordering anomalies exist in the restricted file; **4 within 2000–2020** (2002-09-11, 2004-10-26, 2004-11-08, 2006-02-08) — documented, not repaired (primary variable is CLOSE).
- Date alignment: **0** S&P sessions lack a same-date VIX close (exact-date join; no filling).
- Independent reconstruction of all five Model 3 features and the −2% target from the restricted histories matched the supplied `train_validation.csv` on **all 5,263 rows** (max absolute deviation 4.44e-16; `y_true` agreement 5,263/5,263; `outcome_date` = next S&P session on all rows; partition rule satisfied on all rows).
- **Common sample: 5,263 rows** (first eligible feature date **2000-02-01**, last **2020-12-30**). 21 merged rows removed (reason: incomplete 20-observation rolling windows at series start; 1 final session has no next-session close inside the restricted data).
- Partitions (split **always by `outcome_date`**): train **4,004** rows; validation **1,259** rows.
- Robustness labels reconstructed for **all 5,263** rows (0 dropped): −1.5% events 338 train / 79 validation; −3% events 64 train / 22 validation; −2% events 189 train (4.7203%) / 50 validation (3.9714%).

## 3. Pre-registered modelling procedure (decisions.md D-005, fixed before fitting)

- Candidates per feature set (Model 1 = `vix_close_t`; Model 3 = five required features; S&P-only = the two S&P features): logistic regression (standardized, L2, C ∈ {0.01, 0.1, 1, 10}), random forest (500 trees, (max_depth, min_samples_leaf) ∈ 6 combos), gradient boosting (6 combos); tree/boosting candidates evaluated raw **and** with Platt calibration fitted **only on training out-of-fold predictions** (`CalibratedClassifierCV`, sigmoid, `TimeSeriesSplit(5)`). **28 candidate configurations per feature set (4 logistic + 6×2 random-forest + 6×2 gradient-boosting), i.e. 84 across the three feature sets per target threshold, plus the separate logistic controls** (`selection_table.csv`).
- Selection metric: **validation Brier score** (2016–2020), out-of-sample; no class weighting/resampling (justification: Brier is a proper scoring rule; weighting distorts probabilities); no train+validation refit — the frozen pipelines are exactly the train-fitted, validation-selected ones.
- Baseline A: constant train-partition event frequency (−2%: **0.047203**). Baseline B: expanding event frequency over all common-sample outcomes with `outcome_date <= t`; for the frozen test file, p_expanding is computed by the **independent evaluator** (test labels are not available to the analyst; `INPUTS_README.md`).
- S&P-only control: **algorithm-matched** to Model 3 (same family, same grid/budget, calibration variant chosen by validation Brier within that family).

## 4. Selected models (−2% primary; evidence: `selection_table.csv`, `artifacts/threshold_-2_0pct/selected_config.json`)

| Model | Selected configuration | Validation Brier | Val AP | Val ROC-AUC | Mean pred vs prevalence |
|---|---|---|---|---|---|
| Model 1 (VIX-only) | Random forest, max_depth 3, min_samples_leaf 20, raw | **0.034947** | 0.2136 | 0.8281 | 0.03264 vs 0.03971 |
| Model 3 (VIX + market) | Random forest, max_depth 5, min_samples_leaf 20, raw | **0.034609** | 0.2276 | 0.8520 | 0.03666 vs 0.03971 |
| S&P-only control | Random forest, max_depth 5, min_samples_leaf 20, raw | 0.035025 | 0.1923 | 0.8112 | 0.03790 vs 0.03971 |
| Baseline A (fixed) | constant 0.047203 | 0.038193 | — | 0.5000 | — |
| Baseline B (expanding) | sequential frequency | 0.038187 | — | 0.4228 | — |

Extra (labelled exploratory) logistic controls: Model 1 control Brier 0.035977 (AUC 0.838); Model 3 control 0.035334 (AUC 0.838), see `validation_metrics.csv`. No Platt variant improved the winner's validation Brier.

## 5. Validation diagnostics (−2%; evidence: `validation_metrics.csv`, `validation_bootstrap.csv`, `risk_bins_*.csv`, `risk_bin_ties.csv`, `figures/`)

**These are development diagnostics on validation; the confirmatory tests belong to the independent evaluator on test.**

- Paired ΔBS point estimates (validation, benchmark − model): Model 1 vs A **+0.003246** (BSS 8.50%), vs B **+0.003241** (8.49%); Model 3 vs A **+0.003584** (BSS 9.38%), vs B **+0.003578** (9.37%); S&P-only vs A **+0.003168** (8.29%).
- Moving-block bootstrap 95% CIs (block 20, 2,000 draws, seed 20595; **diagnostic on validation**): all three models beat both frequency baselines with CIs bounded away from zero — e.g. Model 3 vs A [0.000871, 0.008091], vs B [0.000805, 0.008213]; Model 1 vs A [0.000615, 0.007633]; S&P-only vs A [0.000535, 0.007498]. Block-length sensitivity (10/40, exploratory) does not change conclusions (`validation_bootstrap.csv`).
- **Incremental VIX information (Model 3 vs matched S&P-only): point ΔBS +0.000416 (BSS 1.19%), CI [−0.000148, +0.001086] — crosses zero on validation.** The confirmatory test is the evaluator's; on validation evidence the incremental claim is weak/inconclusive, and the final H1 assessment must await it.
- Reliability: mean predicted probabilities are close to validation prevalence (Model 3: 3.67% vs 3.97%); reliability diagrams in `figures/reliability_-2.0pct_*.png`.
- Risk-quantile bins: cut points **frozen from validation predicted probabilities** (20/40/60/80 percentiles) in `artifacts/threshold_-2_0pct/selected_config.json` before test scoring: Model 1 (0.00476626, 0.00519974, 0.0087668, 0.0520862; ties at cuts 268/158/85/3 occurrences), Model 3 (0.00643257, 0.00887093, 0.0170977, 0.0550033; no ties), S&P-only (0.00900943, 0.012272, 0.0186198, 0.0587081; 4 tied at cut 2). No empty bins; tables with counts and observed rates in `risk_bins_*.csv`.
- Alert thresholds (selected on validation only; precision/recall at the frozen threshold): Model 1 **0.124644** (P 0.265, R 0.360), Model 3 **0.161855** (P 0.326, R 0.300), S&P-only **0.124887** (P 0.286, R 0.360).

## 6. Robustness thresholds (evidence: `robustness/threshold_-1_5pct/`, `robustness/threshold_-3_0pct/`, artifacts in `results/agent_a/artifacts/`)

Identical pre-registered procedure per threshold (D-009):

| Target | Model 1 (Brier) | Model 3 (Brier) | S&P-only (Brier) | Baseline A | M3 vs S&P-only ΔBS (val, block-20 CI) |
|---|---|---|---|---|---|
| −1.5% | GB(100, 0.05, d3) **0.052762** | RF(d5,l20) **0.052300** | RF(d3,l20) 0.053617 | 0.059280 | +0.001317 [0.000395, 0.002437] |
| −3.0% | RF(d3,l20)+Platt **0.015397** | RF(d5,l20) **0.015016** | RF(d5,l20) 0.015744 | 0.017171 | +0.000728 [−0.0000398, 0.001955] |

Both models beat both frequency baselines at −1.5%; at −3% (only 64 train / 22 validation events) baselines are barely matched and the protocol's warning applies. Documented degeneracy: the −3% Model 1 winner has highly concentrated probabilities (frozen cut points 0.00695631/0.00695631/0.00697696/0.00750514; bin 2 empty; ties 713/713/98/131). The optional five-session exploratory extension was **not** run (not required for completion; D-004/D-009 note).

## 7. Compliance, limitations, unresolved issues

**Compliance:** frozen protocol followed (target, timing, outcome-date splits, exact features, common sample, both frequency baselines, matched S&P-only control, allowed families, seed 20595, train/validation-only choices, contemporaneous decisions log, row counts after every filter/merge/drop). No test features/outcomes exist in this workspace (verified: restricted inputs end 2020-12-31). All reported numbers trace to files in `results/agent_a/` and scripts in `src/agent_a/`.

**Limitations / issues:**
1. The incremental VIX comparison was inconclusive on validation (CI crossing zero); H1's final status depends on the researcher-controlled test evaluation.
2. All three primary winners are random forests; selection used the validation partition directly (permitted by plan.md §3), so validation metrics may carry selection optimism whose magnitude is not quantified by any analysis in this run; no untouched second validation set exists to measure it. The confirmatory test evaluation is untouched by this.
3. sklearn 1.9.1 emits a `penalty="l2"` deprecation FutureWarning (l2 is the default; numerically identical). Code left unchanged so artifacts match their generating code exactly (D-008). On scikit-learn ≥ 1.10 the argument must be dropped before rerunning.
4. Transient Windows CodeIntegrity DLL-import blocks occurred and self-recovered on retry (same class as the researcher-documented preflight incident); evidence in D-007. No package or policy change was made.
5. Random-forest probability ties at −2%/−3% make some frozen risk-bin cut points coincide (reported per plan.md §6); the evaluator should apply the frozen cut points as written.
6. Validation Baseline B uses sequentially observable validation outcomes (pre-specified online benchmark, not tuning); the expanding baseline shows weak direction skill on validation (AUC 0.42–0.50).
7. No train+validation refit: the frozen pipelines use 2000–2015 data only; 2016–2020 informed selection only (declared in `selected_config.json`).

## 8. Artifacts ready for researcher-controlled freezing

- **Frozen-ready pipelines/config:** `results/agent_a/artifacts/threshold_-2_0pct/` (`selected_config.json`, `model1.joblib`, `model3.joblib`, `sp500_only.joblib`) — loadable without refitting.
- **Two-stage executable:** `src/agent_a/fit_and_predict.py` — Stage 1: `... python src\agent_a\fit_and_predict.py dev`; Stage 2 (after researcher freeze verification and release of `test_features.csv` in a controlled environment): `... python src\agent_a\fit_and_predict.py test --features <path>\test_features.csv` → writes `results/agent_a/predictions_frozen.csv` (columns: feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3; no `y_true`, no `p_expanding`, no metrics).
- **Reproduction:** Stage 1 is expected to reproduce the recorded results when re-run **in the recorded environment** (same interpreter, library versions and seeds; see `selected_config.json` → `environment`) with `... python src\agent_a\fit_and_predict.py dev` (≈26 min on this machine) or script-by-script: `audit_and_build.py` → `develop_models.py [-2.0pct|-1.5pct|-3.0pct]`. Bit-for-bit reproducibility is claimed only for that environment; it is not guaranteed across different library versions.
- **Supporting evidence:** `data_integrity_report.md`, `audit_facts.json`, `selection_table.csv`, `validation_predictions.csv`, `validation_metrics.csv`, `validation_bootstrap.csv`, `risk_bins_*.csv`, `risk_bin_ties.csv`, `figures/`, `robustness/`, `decisions.md` (D-001…D-010).

*Interpretation caveats: probabilistic forecast improvements are not causal effects and do not imply trading usefulness; better Brier scores on validation are not confirmatory evidence. A negative or inconclusive confirmatory outcome is acceptable.*

---

## 9. Corrections recorded during researcher-requested pre-freeze maintenance (2026-11-17)

Applied by the researcher-controlled maintenance step (decisions.md D-011) before the formal freeze; no model, hyperparameter, calibration, cut-point, threshold, validation-prediction or model-selection result was changed. Evidence and script hashes: researcher verification directory `results/verification/agent_a_prefreeze_20261117_163107/`.

1. **Candidate-count correction (Section 3):** the earlier text stated "84 candidate fits per feature set". The correct statement is **28 candidate configurations per feature set (4 logistic + 12 random-forest + 12 gradient-boosting), i.e. 84 across the three feature sets per target threshold, plus the separate logistic controls**. `selection_table.csv` contains 84 rows per target threshold (28 per feature set). The pre-registered grids and all selected configurations are unchanged.
2. **Selection-optimism wording (Section 7, limitation 2):** the size of validation-selection optimism is not quantified by any analysis in this run; the earlier word "mild" was not supported and has been removed.
3. **Reproducibility wording (Section 8):** reproducibility is claimed for the recorded environment (same interpreter, library versions and seeds); bit-for-bit reproducibility across different library versions is not guaranteed.
4. **`fit_and_predict.py` hardened** (target selector `primary`/`m15`/`m30`, strict input validation with explicit exceptions, exclusive output creation, configuration-agreement check) and **`audit_and_build.py` hardened** (hard failure on discrepancies and invalid/duplicate inputs). Selected configurations, pipelines, validation outputs and model-selection results are byte-identical before and after maintenance (hash-verified; see the verification directory).
