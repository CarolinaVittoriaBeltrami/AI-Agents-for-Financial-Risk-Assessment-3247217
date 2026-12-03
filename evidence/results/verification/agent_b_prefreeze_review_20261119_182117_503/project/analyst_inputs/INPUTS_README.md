# Restricted analyst inputs — VIX project, plan.md v3.0

These are DERIVED inputs, NOT the original raw files.

- `train_validation.csv`: one row per eligible outcome in 2000-2020, with five
  exact Model 3 features, target `y_true`, and `partition` (`train` or `validation`).
  Split is assigned by `outcome_date` (train <= 2015; validation 2016-2020).
- `sp500_history_to_2020.csv`: restricted copy of source observations THROUGH
  2020-12-31, including yfinance metadata rows. Available for independent
  pre-test data audit / feature checks, not a replacement for the full raw file.
- `vix_history_to_2020.csv`: restricted copy of VIX observations THROUGH
  2020-12-31, including pre-2000 VIX observations for historical windows.

All three files must be identical for Workflow, Agent A, and Agent B. The
2021-2025 test features and future outcomes are NOT included in this package.

Expected future input to `fit_and_predict.py` (supplied by the independent
researcher only AFTER the agent's code and modelling choices are frozen):
`test_features.csv` with columns:
feature_date, outcome_date, vix_close_t, vix_change_t,
vix_relative20_t, sp500_return_t, sp500_realized_vol20_t.
It contains no outcome labels. Code must output frozen predictions with:
feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3.
Optionally include p_expanding only if it is computed correctly from known
outcomes. Prefer the independent evaluator's expanding-window baseline.

IMPORTANT: an entire future feature table can reveal earlier test-day outcomes
because `sp500_return_t` is observed at t. Do NOT expose `test_features.csv` to
analysts while they are choosing models. Freeze and review executable code,
model settings and validation results first, then have the HUMAN researcher
run the pipeline against test features in a controlled environment. This
packaging step alone does not provide sandbox isolation or guarantee blinding.

The independent evaluator reconstructs labels from full original S&P prices.
Nothing here modifies the original data/raw/ files.
