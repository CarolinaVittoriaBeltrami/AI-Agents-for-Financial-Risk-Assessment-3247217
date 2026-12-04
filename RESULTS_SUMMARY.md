# Results Summary

**Carolina Vittoria Beltrami | 20595 Business Analytics**

## Questions and evaluation

The financial question is whether VIX indicators improve next-session S&P 500 loss-probability forecasts. The agent-related question is whether the analysis and its conclusions can be traced and checked. These questions are evaluated separately: an unfavorable financial result is compatible with a correctly executed analysis.

The common test comprises 1,255 outcomes from 2021-2025, with 40 events at -2%, 82 at -1.5% and 11 at -3%. The metric is the Brier Score; lower is better. All comparisons use matched dates and the pre-specified paired moving-block bootstrap: 20-session overlapping blocks, 2,000 draws, seed 20595. Positive `Delta_BS = BS(benchmark) - BS(model)` favors the model; a PASS requires a strictly positive lower confidence bound as well as a positive estimate.

## Primary test: -2% losses

| Forecaster | Workflow Brier | Agent A Brier | Agent B Brier |
|---|---:|---:|---:|
| Fixed frequency | 0.03109167 | 0.03109167 | 0.03109167 |
| Expanding frequency | 0.03101003 | 0.03101003 | 0.03101003 |
| S&P-only | 0.03018101 | 0.02995526 | 0.03015983 |
| Model 1 | 0.03025387 | 0.02986666 | 0.03010555 |
| Model 3 | 0.03010620 | 0.02966676 | 0.03049968 |

Displayed figures are rounded. The saved metrics and full-precision predictions remain authoritative.

| Model 3 versus S&P-only | Delta_BS | 95% bootstrap interval | Decision |
|---|---:|---|---|
| Workflow | +0.00007481 | [-0.00063401, +0.00076595] | FAIL |
| Agent A | +0.00028850 | [-0.00037428, +0.00107180] | FAIL |
| Agent B | -0.00033985 | [-0.00151414, +0.00077808] | FAIL |

Workflow and A pass Model 3's comparisons against both frequency benchmarks but fail the incremental comparison. They therefore provide **partial evidence** under the protocol. B passes none of Model 3's three required comparisons, so H1 is **not supported** in that run. Model 1 in B passes only against the fixed benchmark; this does not establish Model 3's incremental VIX claim.

A's lower observed Model 3 Brier is descriptive. No direct paired comparison between runs is used to establish a winner, and the designs do not identify an autonomy or LLM effect.

## All seven comparisons and all thresholds

Each cell below counts the PASS rows among seven prescribed comparisons: Model 1, Model 3 and S&P-only each against fixed and expanding frequency, plus Model 3 against S&P-only.

| Loss threshold | Workflow | Agent A | Agent B |
|---|---:|---:|---:|
| -2%, primary | 6/7 | 4/7 | 1/7 |
| -1.5% | 5/7 | 4/7 | 0/7 |
| -3% | 3/7 | 0/7 | 0/7 |

Counts describe the saved comparison universe; they are not a replacement for the three-comparison H1 rule, an independent score of agent quality, or a multiplicity-adjusted collection of discoveries.

For Model 3's ordered H1 comparisons, the pattern is PASS/PASS/FAIL for workflow and A at -2% and -1.5%, and FAIL/FAIL/FAIL for B. At -3%, all three runs fail all three Model 3 comparisons. Nevertheless, the workflow has three other passing comparisons at -3%: Model 1 against both frequencies and S&P-only against the fixed frequency. The statement “no comparison passes at -3%” would therefore be incorrect.

B's Model 3 has negative Delta_BS intervals against all three benchmarks at -3%. Under the prescribed procedure, this supports deterioration for that fitted pipeline on this sample, rather than merely an imprecise positive improvement. The result is conditional on only 11 extreme events and does not generalize to all VIX models.

No incremental Model 3-versus-S&P-only comparison passes in any of the nine run-threshold datasets. Absolute Brier Scores should not be compared across event thresholds because event prevalence changes.

## Methodological comparison

The workflow uses a small logistic-regression search with no added calibration. A searches several families and calibration variants but retains training-only final fits. B uses a separate calibration stage and a declared training-plus-validation refit; its primary Model 3 is isotonic-calibrated. B's reported validation diagnostics were generated from training-only fits before that final refit, contrary to a criticism subsequently withdrawn by C. The three runs also differ in human involvement: the workflow was conducted stage by stage under the researcher's documented review and authorization, while A and B worked autonomously within authorized workspaces, with the researcher arranging their evaluations, maintenance and deliveries (see `submission/HUMAN_OVERSIGHT.md`).

Algorithm matching is present in all three runs. Search symmetry needs a more precise description: the workflow has six eligible configurations for each feature set; A computes 28 controls but restricts final control selection to Model 3's family; B searches eight matched-family base controls against 24 base candidates for Model 3. These different counting units do not by themselves establish equal computational budgets or a violation. Their performance effects were not isolated experimentally.

## Agent reliability and audit results

The project produced useful forecasting and audit artifacts, alongside defects that required correction. The error analysis documents input safeguards, metadata recovery, B's benchmark and F1 helper errors, A's risk-group interface mismatch, and C's false criticisms and transcription errors.

C's final retrospective matrix covers 13 bias categories across four components: 38 cells report no identifiable bias in the examined evidence, 13 are not assessable and one records suspected overconfidence by C. There is no supported bias attribution. No controlled framing, order, length or self-preference experiments were performed.

During preparation of the English documents, the original nine evaluation datasets were checked against C's final consolidated table. The 63 comparison rows agree; recomputation of 45 Brier Scores from saved evaluated predictions also agrees within numerical tolerance. This is AI-assisted post-hoc numerical verification, not a new fit, bootstrap rerun, proof of historical isolation or independent human verification.

The substantive conclusion is limited but consistent: the incremental predictive contribution of the specified VIX features is not confirmed, and reliable use of agents requires verifiable artifacts and scrutiny of the auditor as well as the analyst. No trading profitability or causal financial relationship is established.

## Evidence

Original test outputs are under `evidence/results/workflow_independent_evaluation/` and `evidence/results/verification/` in the completed repository. C's consolidated table is `evidence/audit/S1_supplement_20261127_124513/outputs/b05_saved_comparisons_table.csv`. The final comparison correction is `methodological_comparison_v3.md`; sections 1-7 and 9 of v2 remain the detailed methodological reference. The source map and error analysis identify the exact files and superseded claims.
