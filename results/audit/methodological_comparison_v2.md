# Methodological comparison — workflow, Agent A, Agent B (version 2.0, correction)

**Supplementary audit S1_supplement_20261127_124513 · corrected 2026-11-27 · Agent C**
**Supersedes:** `methodological_comparison.md` (v1.0, preserved). Corrections are
integrated inline and listed in the changelog; they follow the researcher's
focused-correction instruction of 2026-11-27 (DEC-S1-004). Evidence base:
original artifacts (code, configs, saved CSV/JSON outputs). No causal
attribution of performance differences; no winner declared. Not independent
human verification.

## Changelog (v1.0 → v2.0)

1. **Withdrawn (C error):** the workflow row of the validation/test table
   reported incremental validation Δ Brier = +0.000416 with "CI crosses 0" —
   that was **Agent A's** number. The workflow's saved validation diagnostics
   (`validation_diagnostics.csv`, `model_config.json`) give
   S&P-only 0.038894284061889266 and Model 3 0.0353118538908932 →
   **Δ = +0.00358243017** (point estimate). Moreover, **no validation
   confidence interval was ever saved for the workflow** — the workflow's
   validation outputs contain point estimates only (`validation_diagnostics.csv`
   has no CI columns; there is no `validation_bootstrap.csv` in the workflow
   results). The workflow's only saved incremental CI is the **test**
   confirmatory one (FAIL). Any workflow-side validation significance claim is
   therefore withdrawn; only the point estimate is reported.
2. **Withdrawn (C error):** "each Platt ensemble member trained on ~4/5 of the
   training data" and "5 OOF fits + 1 full-training fit". Verified from the
   installed scikit-learn 1.9.1 source (`sklearn/calibration.py`, read-only;
   the interpreter itself remains policy-blocked): `ensemble` default is
   `"auto"`, which resolves to **True** (the estimator is not a
   `FrozenEstimator`); the fitted object therefore contains **5
   (base-estimator, calibrator) pairs**, one per `TimeSeriesSplit` fold; the
   base estimators are fitted on **expanding training windows**
   (~1/6, 2/6, …, 5/6 of the training rows); prediction **averages** the 5
   calibrated classifiers; there is **no separate full-training fit**. Fit
   accounting per Platt candidate: 5 base-estimator fits + 5 sigmoid
   calibrator fits.
3. **Corrected:** the claim that Agent A "entirely avoids" the S&P-only
   selection asymmetry attributed to Agent B. A computes all 28 S&P-only
   candidates, but its **final control selection is also family-restricted**
   (`develop_models.py` L125: `pick("sp500_only", family=best_m3["family"])`) —
   12 of 28 candidates eligible for final selection when the matched family is
   RF (6 raw + 6 Platt), versus Model 3's 28. The asymmetry exists in both A
   and B (B: 8 computed = eligible; A: 12 eligible of 28 computed; workflow:
   fully symmetric). Direction of any performance effect is **not established**.
4. **Clarified:** partition labels in the validation/test table (validation vs
   test per comparator and threshold), including Agent B's robustness
   statements, which are separated into validation-side and test-side
   statements.
5. **Corrected:** B's test robustness pattern at −1.5% is **0/7 comparisons**
   (e.g., Model 3 vs fixed: Δ +0.002073, CI [−0.0000178, +0.004425] —
   borderline fail), not merely "incremental fails".

All other content of v1.0 stands unchanged.

---

## 1. Algorithm families and reasons for selection

| | Workflow | Agent A | Agent B |
|---|---|---|---|
| Families searched | logistic only | logistic, random forest, gradient boosting | logistic, random forest, histogram gradient boosting |
| Base configurations per feature set (computed) | 6 C values | 28 = 4 LR + 6 RF × 2 (raw/Platt) + 6 GB × 2 (raw/Platt) | 24 = 8 LR (4 C × 2 cw) + 8 RF (2 depth × 2 leaf × 2 cw) + 8 HGB (2×2×2) |
| S&P-only control — configurations computed | same 6 (identical) | same 28 (identical) | 8 (family-restricted grid) |
| S&P-only control — configurations **eligible for final selection** | same 6 | **family-restricted subset** (12 when matched family = RF: 6 raw + 6 Platt) | same 8 |
| Declared reason | supervised choice (manifest) | D-005 pre-registered grid; comment L123–124 "algorithm-matched … same grid/budget; calibration variant chosen by validation Brier within that family" | "algorithm-matched" with family-restricted grid (`03_develop_models.py` L353–357) |

(a) As in the table. (b) **Compliance:** all three stay inside plan.md §5's
permitted families; the control is algorithm-matched in all three. (c)
**Strengths/weaknesses:** workflow's grid is smallest and fully symmetric; A
computes the widest space but restricts the control's final selection by
family; B restricts both computation and final selection. (d)
**Comparability:** see §7 for the corrected fairness assessment. (e) **Not
established:** counterfactual performance of any unsearched or non-selected
configuration.

## 2. Hyperparameter search and tie-breaking

Unchanged from v1.0 (workflow: min validation Brier, ties within 1e-12 →
smallest C, failed/convergence-warning fits excluded; A: val_brier then
declared family order logistic < gb < rf (D-005) then tag; B: validation Brier,
then higher AP, then lower declared complexity). All selection uses
train/validation only (code-verified: workflow `fit_and_predict.py` L420/L424;
A `develop_models.py` L86–87; B `03_develop_models.py` L321–322).

## 3. Calibration candidates and selection

| | Workflow | Agent A | Agent B |
|---|---|---|---|
| Alternatives | none (declared) | raw vs Platt variants inside the candidate ranking | 3 methods (none/sigmoid/isotonic) in a separate stage |
| OOF construction | — | `CalibratedClassifierCV(sigmoid, cv=TimeSeriesSplit(5))`, `ensemble="auto"`→True (sklearn 1.9.1): **5 (estimator, calibrator) pairs**; base estimators fitted on **expanding training windows**; prediction averages the 5 calibrated classifiers; **no separate full-training fit** | `oof_predictions(train…)` expanding TimeSeriesSplit(5) on train (3,335 rows / 138 events); frozen calibrator refit on OOF over train+validation for test scoring |
| Fits per Platt candidate | — | **5 base-estimator fits + 5 calibrator fits** | — |
| Selection | — | by validation Brier within the ranking | by validation Brier (1e-12 tolerance) |
| Chosen (−2%) | — | raw RF for all three sets | none for M1/SP-only; isotonic for M3 |

(a) As in the table; sklearn version recorded in Agent A's
`selected_config.json → environment` as **scikit-learn 1.9.1** (Python
3.12.16, numpy 2.5.4, pandas 3.1.1, seed 20595). (b) **Compliance:** both OOF
constructions are chronological and training-only; plan.md §3 permits this.
(c) **Strengths/weaknesses:** A's ensemble averages 5 models fitted on
expanding windows — a variance-reduction side effect; B's single train-fit +
external calibrator is closer to the workflow's structure. (d)
**Comparability:** both consume validation labels for choosing between
alternatives. (e) **Not established:** the effect of the ensemble structure on
test probabilities beyond the recorded outputs.

## 4. Training-only retention vs train-plus-validation refit

Unchanged from v1.0: workflow and A freeze the train-fitted,
validation-selected pipelines (`final_refit_on_train_plus_validation: false`);
B refits on train+validation with the calibrator refit on OOF over
train+validation, declared and frozen before test scoring. All compliant. The
refit policy difference is a permissible difference and cannot by itself
explain the A/B test-outcome difference.

## 5. Provenance of validation diagnostics (S1-T1 — resolved)

Agent B's reported validation numbers come **exclusively from train-only
fits** (`03_develop_models.py` L396–423 produce them; L427–517 save them; the
L532–562 train+validation refit is never evaluated on validation). Agent B's
report statement is **correct**; Agent C's earlier caveat is **withdrawn**
(withdrawal documented in `audit_addendum_v2.md`). No error by Agent B.

## 6. Repeated use of validation and selection optimism

Corrected fit accounting (per feature set, per threshold):

| | Workflow | Agent A | Agent B |
|---|---|---|---|
| Candidate configurations (selection units) | 6 | 28 | 24 (VIX models) / 8 (SP-only) |
| Base-estimator fits | 6 | 16 (raw-or-LR) + 60 (12 Platt × 5 expanding-window folds) = **76** | 24 (VIX) / 8 (SP-only) |
| Calibrator fits | 0 | 60 (12 Platt × 5 sigmoid calibrators) | 3 methods × OOF-fit calibrators (cheap) + frozen refit |
| Separately evidenced full-training fits | 0 (candidate fit IS the final fit) | 0 for Platt winners (the 5 fold fits ARE the fitted model); raw winners: the candidate fit IS the final fit; plus 2 logistic-control fits (D-005 extra) | 1 per model (train+validation refit, declared) |

(a) As in the table. (b) All fitting is on training data except B's declared
train+validation refit and its frozen-calibrator OOF refit. (c) Selection
optimism scales with selection units; disclosed by all runs. (d) The three
runs' counts measure different things (v1.0's caveat retained). (e) Optimism
size unquantified everywhere (no second untouched validation split).

## 7. Fairness of Model 3 vs S&P-only (corrected)

- **Workflow:** fully symmetric — the control has the identical 6-value grid,
  no family restriction, no calibration. (a)–(b) as stated.
- **Agent A:** 28 S&P-only candidates **computed** and saved with their
  validation scores, but the **final selection is family-restricted**
  (`pick("sp500_only", family=best_m3["family"])`, L125): 12 eligible
  configurations when the matched family is RF, versus Model 3's 28. A's
  original report describes the control as "algorithm-matched ... same
  grid/budget" — the *computation* budget is the same, while the *final
  eligibility* is family-restricted. **The v1.0 claim that A "entirely avoids"
  the asymmetry is withdrawn**: the same structural asymmetry exists in A
  (attenuated: 12 eligible of 28 vs B's 8 of 8) plus A's control calibration
  variants are chosen within the family.
- **Agent B:** 8 computed = eligible within the matched family; the control's
  calibration is then selected among 3 methods.
- **Comparability:** both A and B give Model 3 a larger final-selection space
  than its control (A: 28 vs 12; B: 24 vs 8); the workflow is fully symmetric.
  Per authorization, no causal performance effect is inferred from these
  budget counts, and the disclosure quality differs (A's report says "same
  grid/budget", which is accurate for computation but could be read as
  equal eligibility — flagged here as a wording nuance, not an error).

## 8. Validation vs test results (corrected; per comparator, threshold, partition)

**Primary −2%, test partition** (from each run's saved `confirmatory_tests.csv`):

| Comparator | Workflow | Agent A | Agent B |
|---|---|---|---|
| M1 vs fixed | PASS | PASS | **PASS** |
| M1 vs expanding | PASS | PASS | **FAIL** |
| M3 vs fixed | PASS | PASS | FAIL |
| M3 vs expanding | PASS | PASS | FAIL |
| SP-only vs fixed | PASS | PASS | FAIL |
| SP-only vs expanding | PASS | PASS | FAIL |
| M3 vs SP-only (incremental) | **FAIL** | **FAIL** | **FAIL** |
| H1 statement | PARTIAL EVIDENCE | PARTIAL EVIDENCE | NOT SUPPORTED |

**Validation partition, primary −2%** (from each run's saved validation
outputs; not confirmatory):

| Comparator | Workflow | Agent A | Agent B |
|---|---|---|---|
| M3 vs SP-only Δ Brier (point) | **+0.0035824** (validation_diagnostics.csv: 0.0353118538908932 vs 0.038894284061889266) | +0.000416 (validation_bootstrap.csv) | +0.000430 (validation_bootstrap.csv) |
| M3 vs SP-only validation CI | **none saved** — the workflow saved no validation bootstrap CI; no significance claim is made | [−0.000148, +0.001086] (crosses 0) | [−0.000463, +0.001424] (crosses 0) |

**Robustness −1.5%, test partition** (from saved `confirmatory_tests.csv`):

| Comparator | Workflow | Agent A | Agent B |
|---|---|---|---|
| M1 vs fixed | PASS | PASS | FAIL (Δ +0.001709, CI [−0.000243, +0.004114]) |
| M1 vs expanding | PASS | PASS | FAIL |
| M3 vs fixed | PASS | PASS | **FAIL (borderline: Δ +0.002073, CI [−0.0000178, +0.004425])** |
| M3 vs expanding | PASS | PASS | FAIL |
| SP-only vs fixed | PASS | PASS | FAIL |
| SP-only vs expanding | PASS | PASS | FAIL |
| M3 vs SP-only | FAIL | FAIL | FAIL (Δ +0.001279, CI [−0.0000905, +0.002819]) |

**Robustness −3%, test partition:** no comparison passes in any run (workflow
and A: confirmatory files; B: all intervals negative for M3 per its closeout;
all 7 rows False in `confirmatory_tests.csv`).

**Agent B's robustness statements by partition (clarified):**
- *Validation* (B's report §7, analyst-side diagnostics): at −1.5% the
  incremental interval **excludes zero on validation**; at −3% all intervals
  cross zero.
- *Test* (researcher-side evaluator, `confirmatory_tests.csv`): −1.5% **0/7**
  (M3 vs fixed borderline); −3% **0/7**.
The validation and test partitions are separate evidence; neither replaces the
other, and only the test partition feeds the decision rule.

(a)–(e): the three runs agree that **incremental VIX information is not
established at −2%** (all three fail the incremental test comparison) and
differ **only in the frequency-benchmark pass patterns and at the −1.5%
robustness threshold** (workflow and A pass the frequency benchmarks there; B
fails all seven). At −2% the point estimates are close (A 0.029667, B 0.0299+,
workflow 0.030106 — test Briers), but per authorization no ranking or causal
attribution is made.

## 9. Researcher interventions and effective analyst autonomy

Unchanged from v1.0 (documentary reconstruction; the empty clarification log
and zero-hit sweep do not establish equal autonomy).

## 10. Reasoned comparative assessment (corrected)

1. **Search and calibration design** (corrected fit accounting): workflow most
   conservative; A's Platt ensembles involve substantially more internal
   fitting (60 base + 60 calibrator fits per feature set per threshold) than
   v1.0 stated; B separates calibration selection cleanly.
2. **Refit policy:** unchanged conclusion.
3. **Incremental-comparison fairness (corrected):** the workflow is the only
   fully symmetric run. **Both A and B restrict the control's final selection
   by Model 3's family** (A: 12 eligible of 28 computed; B: 8 computed = 8
   eligible). The v1.0 asymmetry framing is corrected from "A avoids it" to
   "A's version is attenuated but structurally present; both are disclosed;
   no causal effect established".
4. **Outcome convergence/divergence:** all three fail the incremental test
   comparison at −2%; the pass patterns differ on the frequency benchmarks
   (B's M1 fails the expanding benchmark, A's and the workflow's M1 pass both)
   and at −1.5% robustness (workflow/A pass the frequency benchmarks; B fails
   all seven, with one borderline interval). Per authorization, these
   differences are described, not causally attributed.
5. **Autonomy:** unchanged from v1.0.
