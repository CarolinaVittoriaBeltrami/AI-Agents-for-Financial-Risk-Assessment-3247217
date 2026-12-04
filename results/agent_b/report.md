# Agent B — Stage 1 Report (development and validation)

Run ID: `agent_b` · Role: Independent Analyst B · Protocol: `plan.md` v3.0
Stage: **1 only** — development, selection and validation. Test data untouched.
Status: **Analyst stage complete on validation; test prediction and evaluation not started.**

All numbers below come from saved files in `results/agent_b/` and are produced by
the scripts named in section 9. No number in this report is derived from test
features, test outcomes, raw full-period files or another analyst's work.

---

## 1. Question and what was actually estimated

Can VIX-based indicators improve probabilistic forecasts of a next-session
S&P 500 loss of at least 2%?

At the close of session `t` the analysis estimates
`P(r_(t+1) <= threshold)`, where `t+1` is the next S&P 500 session and returns
are close-to-close decimals. Three feature sets are estimated under one common
sample:

| Label | Predictors |
|---|---|
| Model 1 | `vix_close_t` |
| Model 3 | `vix_close_t`, `vix_change_t`, `vix_relative20_t`, `sp500_return_t`, `sp500_realized_vol20_t` |
| S&P-only | `sp500_return_t`, `sp500_realized_vol20_t` |

plus two frequency benchmarks: a constant training-frequency forecast (Baseline
A) and an expanding-frequency forecast (Baseline B).

## 2. Sample

Common sample: **5,263** rows, 2000-02-01 … 2020-12-30 feature dates.
Train **4,004** rows (outcome dates to 2015-12-31), validation **1,259** rows
(2016-01-01 … 2020-12-31). Validation events: **50** at -2%, **79** at -1.5%,
**22** at -3%. Full audit in `data_integrity_report.md`.

## 3. Method

Three permitted algorithm families were searched on a fixed grid of eight
configurations each (logistic regression with L2, random forest,
histogram gradient boosting). That gives **24 base candidates per threshold for
Model 1** and **24 base candidates per threshold for Model 3**. The S&P-only
control was not searched over the full grid: it was restricted to Model 3's
selected family, so it has **8 candidates per threshold** and is
algorithm-matched to Model 3. Selection used the validation Brier score only,
with ties broken by average precision and then by lower structural complexity.

Calibration was a separate, subsequent selection step and is not part of the
24/24/8 algorithm counts: `none`, Platt (sigmoid) and isotonic maps were fitted
on expanding-window out-of-fold training predictions and compared on the same
validation Brier rule. The frozen pipelines refit the selected configuration on
train + validation and refit the calibrator on out-of-fold predictions over
train + validation; every validation number reported here comes from the
**train-only** fit. Decisions are logged in `decisions.md` (D-001 … D-017).

Selected configurations (`development_summary.csv`, `pipeline_config.json`):

| Threshold | Model 1 | Model 3 | S&P-only | Calibration |
|---|---|---|---|---|
| -2.0% | RF, depth 6, leaf 20 | RF, depth 6, leaf 20 | RF, depth 6, leaf 5 | Model 3 isotonic; others none |
| -1.5% | RF, depth 6, leaf 20 | RF, depth 6, leaf 20 | RF, depth 6, leaf 5 | none |
| -3.0% | RF, depth 6, leaf 5 | HGB, 7 leaves, lr 0.10, L2 0 | HGB, 7 leaves, lr 0.05, L2 1.0 | none |

RF = random forest; HGB = histogram gradient boosting; `leaf` = `min_samples_leaf`.

## 4. Validation results — primary threshold (-2%)

From `validation_metrics.csv` (n = 1,259, 50 events, prevalence 0.0397):

| Model | Brier | BSS vs fixed | BSS vs expanding | AP | ROC-AUC | Mean predicted |
|---|---|---|---|---|---|---|
| Fixed frequency (A) | 0.038193 | 0.000 | -0.000 | 0.0397 | 0.500 | 0.0472 |
| Expanding frequency (B) | 0.038187 | 0.000 | 0.000 | 0.0340 | 0.423 | 0.0445 |
| S&P-only | 0.034962 | 0.0846 | 0.0845 | 0.1865 | 0.8177 | 0.0371 |
| Model 1 | 0.035281 | 0.0762 | 0.0761 | 0.2056 | 0.8088 | 0.0319 |
| Model 3 | **0.034531** | **0.0959** | **0.0957** | 0.1943 | 0.8418 | 0.0324 |

Paired moving-block bootstrap, block length 20, 2,000 resamples, seed 20595
(`validation_bootstrap.csv`; all 2,000 draws usable, 0 failures):

| Comparison | ΔBS | 95% CI | CI lower > 0 |
|---|---|---|---|
| Model 1 vs fixed | 0.002912 | [0.000044, 0.007573] | yes |
| Model 1 vs expanding | 0.002907 | [-0.000019, 0.007637] | **no (borderline)** |
| Model 3 vs fixed | 0.003662 | [0.001148, 0.007557] | yes |
| Model 3 vs expanding | 0.003656 | [0.001100, 0.007688] | yes |
| S&P-only vs fixed | 0.003231 | [0.000599, 0.007544] | yes |
| S&P-only vs expanding | 0.003226 | [0.000530, 0.007661] | yes |
| **Model 3 vs S&P-only** | **0.000430** | **[-0.000463, 0.001424]** | **no** |

Interpretation restricted to validation: the VIX-containing models and the
S&P-only control all beat both frequency benchmarks on Brier score. The
incremental value of the three VIX predictors over the matched S&P-only model is
**not established on validation**: the point estimate is positive but the
interval crosses zero, and the gap is an order of magnitude smaller than the gap
to the benchmarks. Exploratory block lengths 10 and 40 give the same conclusion
(10: [-0.000556, 0.001466]; 40: [-0.000325, 0.001268]).

Average precision ranks the S&P-only model lower (0.1865) than Model 1 (0.2056),
so the Brier ranking and the ranking metric disagree by a small margin; Brier is
the pre-specified primary metric and the one used for all decisions.

## 5. Calibration diagnostics

`calibration_selection.csv`, `validation_reliability.csv`,
`calibration_validation.png`.

- All three models **under-predict** the observed event rate at the primary
  threshold: mean predicted 0.0319–0.0371 versus observed 0.0397. The shortfall
  is largest for Model 1.
- Calibration options were close: for Model 3, none 0.034628, isotonic 0.034531,
  Platt 0.034766; for the S&P-only model, none 0.034962, Platt 0.035258,
  isotonic 0.039719. Isotonic was chosen only for Model 3 at -2% and only
  because it improved validation Brier by 0.0001.
- At -1.5% and -3% no calibration option improved on the raw probabilities, and
  every sigmoid/isotonic alternative was worse.
- Reliability is monotone in the upper half but the probability scale is
  compressed: Model 3's top validation group (137 rows, mean predicted 0.150)
  has an observed rate of 0.182, while its bottom group (711 rows, mean predicted
  0.0094) has an observed rate of 0.0056. Tied probabilities collapse some
  quantile bins, so the reliability table has 5 groups for Model 3 and 9 for
  Model 1 rather than 10.

## 6. Risk groups and alert thresholds (frozen before test)

`risk_bins_frozen.json`, `risk_bins_validation.csv`,
`alert_threshold_frozen.json`.

Cut points are the 20th/40th/60th/80th percentiles of each model's validation
predicted probabilities. At the primary threshold:

| Model | Bin 1 | Bin 2 | Bin 3 | Bin 4 | Bin 5 | Empty bins |
|---|---|---|---|---|---|---|
| S&P-only | 0 / 251 | 1 / 253 | 5 / 251 | 17 / 252 | 27 / 252 | 0 |
| Model 1 | 2 / 252 | 0 / 247 | 6 / 254 | 12 / 254 | 30 / 252 | 0 |
| Model 3 | — | — | 4 / 711 | 9 / 265 | 37 / 283 | **2** |

(cells are events / rows). Model 3's 20th and 40th percentile cut points are
identical (0.009205) because the random-forest probabilities and the isotonic map
produce many ties, so bins 1 and 2 are empty on validation. This is reported, not
repaired: the protocol fixes the percentile definition, and empty or combined
bins are an explicitly anticipated outcome. The same collapse occurs for Model 1
at -3%; at -1.5% no bins collapse.

Frozen alert thresholds (max validation F1, tie-break recall), with validation
performance at the threshold:

| Threshold | Model | Threshold | Precision | Recall | Flagged |
|---|---|---|---|---|---|
| -2.0% | S&P-only | 0.1283 | 0.321 | 0.360 | 56 |
| -2.0% | Model 1 | 0.1436 | 0.236 | 0.340 | 72 |
| -2.0% | Model 3 | 0.1778 | 0.302 | 0.320 | 53 |
| -1.5% | Model 3 | 0.1346 | 0.237 | 0.595 | 198 |
| -3.0% | Model 3 | 0.1629 | 0.391 | 0.409 | 23 |

F1 is computed from the actual `p >= threshold` classification, with all tied
probabilities entered as one group, so the reported F1 is attainable by the
stated rule. For Model 3 at -2% the flagged set has 16 true positives, 37 false
positives and 34 false negatives, i.e. F1 = 32/103 = 0.3107
(`alert_threshold_frozen.json`). Selection still maximised F1, then recall, then
the threshold itself; the tie-safe evaluation changed no selected threshold.

## 7. Robustness thresholds

Full pipelines were re-run independently for each label; nothing was carried
over from the primary run.

**-1.5%** (79 validation events, prevalence 0.0627; `thresholds/thr_1p5/`):

| Model | Brier | AP | ROC-AUC |
|---|---|---|---|
| Fixed frequency | 0.059280 | 0.0627 | 0.500 |
| Expanding frequency | 0.059180 | 0.0535 | 0.403 |
| S&P-only | 0.053955 | 0.2240 | 0.775 |
| Model 1 | 0.053332 | 0.2557 | 0.796 |
| Model 3 | **0.052263** | 0.2681 | 0.830 |

Block-20 bootstrap: Model 3 vs fixed 0.007017 [0.003354, 0.012457]; Model 3 vs
expanding 0.006917 [0.003071, 0.012615]; **Model 3 vs S&P-only 0.001692
[0.000277, 0.003171]** — the only threshold at which the incremental-VIX interval
excludes zero on validation.

**-3.0%** (22 validation events, prevalence 0.0175; `thresholds/thr_3p0/`):

| Model | Brier | AP | ROC-AUC |
|---|---|---|---|
| Fixed frequency | 0.017171 | 0.0175 | 0.500 |
| Expanding frequency | 0.017174 | 0.0184 | 0.498 |
| S&P-only | 0.015796 | 0.1914 | 0.813 |
| Model 1 | 0.015453 | 0.2119 | 0.786 |
| Model 3 | **0.014530** | 0.3178 | 0.859 |

Every block-20 interval at -3% crosses zero (Model 3 vs fixed 0.002641
[-0.000690, 0.008535]; Model 3 vs S&P-only 0.001266 [-0.000953, 0.005215]).
With 22 events the comparison is uninformative rather than negative, exactly the
sparsity caveat in the protocol. The -3% point estimates are the most favourable
of the three thresholds; that must not be read as the strongest evidence.

## 8. What this does and does not show

Supported by validation evidence:

- VIX-containing feature sets and the S&P-only control all improve on constant
  and expanding frequency benchmarks at -2% and -1.5%.
- Model 3 has the lowest Brier score of all candidates at every threshold.

Not supported by validation evidence:

- Incremental VIX information beyond S&P-only predictors at the primary -2%
  threshold: positive point estimate, interval crossing zero.
- Any claim that better Brier scores imply profitable trading: no transaction
  costs, execution prices or portfolio rules are modelled.
- Any causal interpretation of VIX: this is predictive association only.

**No statement about H1 is made here.** The pre-specified decision rule runs on
the 2021–2025 test period, which has not been scored. "Partial evidence" or
"supported" can only be assigned after the independent evaluation.

## 9. Artefacts and how to reproduce

| Script | Command | Produces |
|---|---|---|
| `src/agent_b/01_data_audit.py` | `uv run python src/agent_b/01_data_audit.py` | `results/agent_b/audit/*`, `data/derived/agent_b/features_all_restricted_sessions.csv` |
| `src/agent_b/02_build_dataset.py` | `uv run python src/agent_b/02_build_dataset.py` | `data/derived/agent_b/modelling_dataset.csv`, `partition_counts.csv` |
| `src/agent_b/03_develop_models.py` | `uv run python src/agent_b/03_develop_models.py` | validation predictions, metrics, bootstrap, risk bins, alert thresholds, calibration plot, fitted pipelines, `development_summary.csv` |
| `src/agent_b/04_frozen_stage_smoke_test.py` | `uv run python src/agent_b/04_frozen_stage_smoke_test.py` | mechanics check of the frozen stage on permitted validation rows |
| `src/agent_b/fit_and_predict.py` | `uv run python src/agent_b/fit_and_predict.py develop` | reruns 01→03 |
| `src/agent_b/fit_and_predict.py` | `uv run python src/agent_b/fit_and_predict.py predict-frozen --features <file> --threshold -0.02 --out <file>` | frozen predictions |

Shared modules: `run_common.py` (protocol constants, feature builders, benchmarks,
bootstrap, metrics), `calibration_utils.py` (calibration with plain sklearn
objects so artefacts load without run-specific classes). Seed 20595; environment
pinned by `uv.lock` (Python 3.12.16, scikit-learn 1.9.1, pandas 3.1.1,
NumPy 2.5.4).

Frozen artefacts per threshold: `models/{model1,model3,sp500_only}.joblib`,
`pipeline_config.json`, `risk_bins_frozen.json`, `alert_threshold_frozen.json`,
`validation_predictions.csv`.

## 10. Limitations

1. **Selection optimism.** 24 candidates per VIX model (8 for the S&P-only
   control) were compared on one 1,259-row
   validation set. The winning configuration is partly fitted to that sample, and
   the margins between the top candidates are small (Model 3 at -2%: RF 0.034628
   versus logistic regression at C=10 0.035312). The test period is unaffected by
   this optimism, but validation comparisons are.
2. **One chronological split.** No rolling-origin evaluation of validation
   performance was performed; year-by-year stability is not reported.
3. **Rare events.** 50 validation events at the primary threshold, 22 at -3%.
   Brier score differences are small in absolute terms and inference is limited.
4. **Probability level, not decisions.** Under-prediction of the base rate
   persists, and no cost-sensitive threshold was optimised for profit.
5. **Model family choice is not decisive.** Three families scored within
   ~0.001 Brier of each other, so "random forest wins" is a narrow statement
   about this validation sample, not evidence about the family in general.
6. **Blinding.** Test outcomes were never present in this workspace, but the
   restriction is an access arrangement documented in `run_manifest.md`, not a
   formal sandbox proof, and it is not a claim of complete blinding.

## 11. Stage status

- Analyst stage, development and validation: **complete**.
- Test prediction: **not generated** (no test features exist in this workspace).
- Independent evaluation: **not started** and not claimed.

Handoff details, including the exact command to run in the controlled
environment, are in the final message of this session and in
`pipeline_config.json`.
