# Methodological comparison — workflow, Agent A, Agent B

**Supplementary audit S1_supplement_20261127_124513 · 2026-11-27 · Agent C**
**Basis:** original analyst artifacts and frozen configurations (code, configs,
saved CSV/JSON outputs, decision logs), not prior summaries. This is a
post-hoc comparative assessment performed after test evaluation; it introduces
no retrospective requirements. Per authorization, it does not causally
attribute performance differences to any method, refit decision, LLM or
autonomy level, and it does not declare a winner.

Notation: **Base configurations** = distinct estimator/pipeline configurations
compared for selection. **Calibration alternatives** = post-hoc maps compared
for a given base configuration. **Fitting folds** = internal cross-fitting
performed to build an OOF calibration set. Budgets are reported in these
separate units; raw candidate counts are not equated across runs.

---

## 1. Algorithm families and reasons for selection

| | Workflow | Agent A | Agent B |
|---|---|---|---|
| Families searched | logistic only | logistic, random forest, gradient boosting | logistic, random forest, histogram gradient boosting |
| Grid (base configurations per feature set) | 6 C values | 28 = 4 LR + 6 RF × 2 (raw/Platt) + 6 GB × 2 (raw/Platt) | 24 = 8 LR (4 C × 2 class_weight) + 8 RF (2 depth × 2 leaf × 2 cw) + 8 HGB (2×2×2) |
| S&P-only control | same 6-value C grid (identical budget) | same 28-candidate grid (identical budget) | **family-restricted**: 8 candidates, same family as Model 3's selected configuration |
| Declared reason | supervised choice recorded in manifest (LR for all sets) | D-005 pre-registered grid; "may choose among LR/RF/GB" per plan.md §5 | grid declared before results inspected (`03_develop_models.py` L57–58, D-log) |

(a) What each did — as in the table. (b) **Compliance:** all three stay inside
plan.md §5's permitted families; the S&P-only control is algorithm-matched in
all three (workflow: same LR family and grid; A: same grid; B: same family,
restricted grid). (c) **Strengths/weaknesses:** the workflow's single-family
grid is the least optimistic but also the least explored; A's grid is the
broadest and includes calibration inside the candidate ranking; B's grid is
middle-sized with class-weight exploration (the only run to try
`class_weight`/`balanced_subsample`). (d) **Comparability:** search budgets
differ by design (6 vs 28 vs 24 base configurations for the VIX models); this
is a permissible difference under plan.md §5, and it affects the amount of
validation noise each run could fit (selection optimism), not the validity of
any single run's confirmatory comparison. (e) **Not established:** whether any
unsearched configuration would have performed better; the counterfactual
effect of budget size on test performance.

## 2. Hyperparameter search and tie-breaking

| | Workflow | Agent A | Agent B |
|---|---|---|---|
| Selection metric | min validation Brier among fits with status exactly "OK" | min validation Brier | min validation Brier |
| Tie-breaking | ties within 1e-12 → smallest C (`select_C`, L244–247); convergence-warning fits excluded | sort by val_brier, then declared family order (logistic < gb < rf, D-005), then tag | min Brier, then higher AP, then lower declared complexity (logistic 1 < hgb 2 < rf 3) |
| Calibration inside ranking | none (no calibration at all) | yes — raw and Platt variants are separate candidates ranked together | no — calibration is a separate subsequent stage (§3) |

(a) As in the table. (b) **Compliance:** selection uses training/validation
only in all three runs (code-verified: workflow fits on `Xtr, y_train`
(L420) and scores validation (L424); A fits on `X_tr` (L86) and predicts
validation (L87); B fits on `train` (L321–322)); no test information is
involved. (c) B's two-level tie-break (AP then complexity) is the most
articulate; the workflow's exclusion of convergence-warning fits is a
defensible robustness policy that was disclosed. (d) Tie-break rules affect
only which of near-equal candidates is frozen; with B's disclosed margin
structure (top candidates within ~0.001 Brier), tie-break choice can matter
but is not evidence of distortion. (e) **Not established:** whether a
different tie-break would have changed test outcomes.

## 3. Calibration candidates and selection

| | Workflow | Agent A | Agent B |
|---|---|---|---|
| Alternatives | none (declared, "approved choice") | raw vs Platt as candidate variants (36 Platt rows of 84 per threshold) | 3 methods (none / sigmoid / isotonic) compared in a separate stage |
| OOF construction | — | `CalibratedClassifierCV(sigmoid, cv=TimeSeriesSplit(5))` **fitted on training rows only** (model_lib L105–120); an ensemble of 5 fold-calibrators | `oof_predictions(train, …)` — expanding-window TimeSeriesSplit(5) **on train** (L145–164, L398); single-class folds skipped, probabilities left NaN |
| OOF size (train) | — | not recorded per candidate | 3,335 rows / 138 events (calibration_selection.csv) |
| Selection | — | by validation Brier within the candidate ranking | by validation Brier with 1e-12 tolerance (L419); chosen per model |
| Chosen (−2%) | — | raw RF for all three feature sets ("No Platt variant improved the winner's validation Brier") | none for M1 and SP-only; **isotonic for M3** (validation Brier 0.034531 vs none 0.034628) |

(a) As in the table. (b) **Compliance:** both OOF constructions are
chronological and training-data-only; plan.md §3 permits calibration decided on
train/validation with time-aware OOF. (c) **Strengths/weaknesses:** A's
CalibratedClassifierCV ensemble averages 5 models each trained on ~4/5 of the
training data — a variance-reduction side effect beyond calibration itself; B's
single train-fit + external calibrator keeps the base estimator trained on all
training rows, and its final *frozen* calibrator is refit on OOF over
train+validation for test scoring. Isotonic on rare events with ties can create
step artifacts (visible in B's compressed probability scale, disclosed in its
report §5). (d) **Comparability:** A's calibration selection is embedded in the
candidate ranking; B's is a separate stage — both consume the same validation
labels; neither uses test information. (e) **Not established:** whether A's
Platt ensemble or B's isotonic choice affects test probabilities beyond what
the recorded outputs show.

## 4. Training-only retention vs train-plus-validation refit

| | Workflow | Agent A | Agent B |
|---|---|---|---|
| Frozen estimator fit on | training rows only | training rows only | **train + validation** |
| Frozen calibrator fit on | — | training-only OOF (inside the candidate) | **OOF over train+validation** |
| Declared | model_config.json `final_fit: "training rows only; no train+validation refit (approved choice)"` | selected_config.json `final_refit_on_train_plus_validation: false` | pipeline_config.json `refit: "base pipeline refit on train+validation …; calibrator refit on expanding out-of-fold predictions over train+validation"` |
| Frozen-pipeline use | test scoring only | test scoring only | test scoring only (`fit_and_predict.py predict-frozen`) |

(a) As in the table. (b) **Compliance:** plan.md §3 requires any final
train+validation refit to be *declared and frozen before test scoring* — B does
so; A and the workflow declare the opposite and keep the validation-selected,
train-fitted pipelines. All compliant. (c) **Strengths/weaknesses:** B's refit
uses 5,263 instead of 4,004 training rows (more data, but the validation period
is no longer untouched for the frozen estimator); A/workflow keep a cleaner
"validation never entered any fit" property. Both are legitimate pre-specified
options. (d) **Comparability:** this is the largest procedural difference
between A and B; it is a permissible difference, **and it does not by itself
explain the test-outcome difference between the runs** — that would require a
controlled comparison that does not exist. (e) **Not established:** the
counterfactual performance of each run's frozen configuration under the other
run's refit policy.

## 5. Provenance of validation diagnostics before and after refit (S1-T1 resolution)

**Agent B, code-verified** (`03_develop_models.py`):

- L396–423: after model selection, each frozen-family pipeline is fitted with
  `pipe.fit(train[feats], y_tr)` (**train-only**); `p_va_base` is predicted on
  validation; each calibration method's calibrator is fitted on
  **train-only** OOF predictions (`oof_predictions(train…, L398)`) and applied
  to `p_va_base`; the best method by validation Brier becomes `val_preds`.
- L427–517: `validation_predictions.csv`, `validation_metrics.csv`,
  `validation_bootstrap.csv`, risk bins, alert thresholds and the reliability
  table are all computed **from these train-only-fit-based validation
  predictions**.
- L532–562: only afterwards are the final frozen artifacts built
  (`pipe.fit(full[feats], y_full)` on train+validation; calibrator refit on OOF
  over train+validation). **No code path evaluates the refit pipeline on
  validation**; the artifacts' `validation_brier` field (L558) stores the
  train-only-fit value.

**Conclusion:** Agent B's report statement — "every validation number reported
here comes from the train-only fit" — is **correct**. Agent C's earlier caveat
(v1 report §C6; carried into v2/v3: "post-refit validation diagnostics are
partially in-sample") was **incorrect for Agent B's reported validation
diagnostics**: the train+validation refit exists, is declared and frozen, but
no reported validation diagnostic comes from it. The correct residual caveat is
narrower: *calibration-option selection* (and, for all runs, hyperparameter
selection) consumes the validation labels, so validation diagnostics carry
selection optimism; this was already disclosed by B itself. The earlier C
statement was an unverified inference from `pipeline_config.json` wording — an
**error of Agent C (documentation), now corrected**; it does not implicate any
error by Agent B, and the workflow/A statements ("training-only StandardScaler",
"training-only Platt") are confirmed by their code (S1-T2: workflow scaler
inside pipeline fitted on train rows only, model_config `preprocessing`;
A's Platt wrapper `CalibratedClassifierCV` fitted only within `fit(X_tr, y_tr)`).

**Targeted reproduction:** not feasible — the only interpreter with sklearn on
this machine (`C:\Users\carol\vix-workflow\.venv\Scripts\python.exe`) is blocked
by application-control policy (os error 4551), and installing packages is
prohibited. The reconciliation therefore rests on code-level and data-level
evidence (saved OOF counts consistent with the documented folds), which is
sufficient to locate the pipeline stages involved.

## 6. Repeated use of validation and selection optimism

- Workflow: 6 candidates per feature set; no calibration alternatives.
- Agent A: 28 candidates per feature set (16 raw-or-LR fits + 12 Platt
  candidates, each internally 5 OOF folds + 1 fit on train ≈ 88 estimator fits
  per feature set per threshold); Platt-vs-raw chosen inside the ranking.
- Agent B: 24 base candidates per VIX model + 8 for the family-restricted
  S&P-only control; 3 calibration alternatives per selected model; frozen
  refit consumes validation once more (as data, not as a diagnostic).
- All three runs disclose selection optimism (workflow: "validation results
  support selection and are not an independent final performance assessment";
  A: limitation 2, corrected wording; B: limitation 1 with margin structure).
- **Comparability:** optimism scales roughly with the number of selection
  units; the validation *diagnostics* are therefore not directly comparable as
  unbiased estimates across runs. The **confirmatory test comparisons** are
  untouched by this optimism. No run used a second untouched validation split,
  so optimism size is unquantified everywhere (A states this explicitly).

## 7. Fairness of Model 3 vs S&P-only (incremental-VIX comparison)

| | Workflow | Agent A | Agent B |
|---|---|---|---|
| S&P-only budget | identical C grid | identical 28-candidate grid | 8 candidates (family-restricted) vs 24 for Model 3 |
| Calibration treatment of the control | none (same as models) | Platt variants available to both (control's variant chosen by validation Brier within its family) | control restricted to Model 3's selected calibration? No — control's own calibration selected among 3 methods (none chosen) |

(a) As in the table. (b) **Compliance:** plan.md §5 requires "the same
algorithm family, comparable hyperparameter-search budget, chronological
selection/calibration procedure and matched prediction dates". Workflow and A
satisfy this literally (equal budgets). B satisfies the family, procedure and
date-matching requirements; its budget is smaller for the control (8 vs 24)
and it justifies the restriction ("algorithm-matched"). This is a **disclosed,
defensible reading** of "comparable", but it is the one dimension where A is
closer to the protocol's letter. (c) **Implication:** B's Model 3 had three
times the selection units of its control, so B's incremental comparison gives
Model 3 slightly more opportunity to fit validation noise than its control
received — a mild pro-Model-3 asymmetry in the *selection stage*. Note the
direction on test: both frozen models were evaluated on test, where Model 3's
larger search cannot directly help it; the asymmetry concerns the selection
procedure's fairness, not the test computation. A's equal-budget design avoids
this concern entirely. (d) **Comparability:** A-vs-B budget differences are
permissible differences, not violations. (e) **Not established:** whether B's
incremental conclusion (Model 3 vs S&P-only: not established at −2%) would
change under an equal-budget control; no controlled experiment exists and none
is authorized.

## 8. Validation vs test results, robustness, uncertainty, interpretation

| | Validation → test (Model 3, −2%) | Incremental (M3 vs SP-only) | Robustness |
|---|---|---|---|
| Workflow | val Brier 0.035312 → test 0.030106 | val Δ +0.000416, CI crosses 0 → **test PASS/PASS/FAIL (partial evidence)** | −1.5% same pattern; −3% none pass |
| Agent A | val 0.034609 → test 0.029667 | val Δ +0.000416, CI [−0.000148, +0.001086] crosses 0 → **test PASS/PASS/FAIL (partial evidence)** | −1.5% two passes/incremental fails; −3% none pass |
| Agent B | val 0.034531 (isotonic) → test (Model 3 passes 0/3; H1 not supported) | val Δ +0.000430, CI crosses 0 → **test: 0/3** | −1.5%: incremental interval excludes zero on validation; −3% all intervals cross zero |

(a) The three runs reach **the same validation-side conclusion** (incremental
VIX information not established at −2%) and **convergent directional test
results for the frequency benchmarks**, but differ on the incremental test
outcome at −2%: A and the workflow pass the two frequency comparisons and fail
the incremental one (partial evidence); B's Model 3 fails all three. (b) All
statements match their pre-specified decision rules (verified in the original
audit). (c) Interpretation quality: all three hedge identically (no causal
claims, no trading claims); B's report additionally quantifies its own
validation margin structure. (d) **Comparability:** test outcomes differ
between A and B despite identical samples and near-identical validation
figures; the procedural differences (families searched, refit policy, LLM,
calibration) are confounded with each other, so **no causal attribution of the
outcome difference to any single factor is possible** from this record. (e)
**Not established:** any counterfactual (same procedure, other model; same
model, other procedure).

## 9. Researcher interventions and effective analyst autonomy

Documented interventions (from decisions.md files, maintenance reports and
hash-verification records — not from the empty clarification register or a
zero-hit keyword search):

| Stage | Workflow | Agent A | Agent B |
|---|---|---|---|
| Setup/model choice | supervised throughout | researcher-configured environment; LLM fixed by availability | researcher-configured; **model change GLM→DeepSeek** (documented reason: GLM absent) |
| Development | supervised (approvals logged) | autonomous Stage 1 (2026-11-17) | autonomous Stage 1 (2026-11-19) |
| Pre-freeze maintenance | n/a (corrections during supervised development) | **researcher-controlled session** executed the maintenance (D-011): hardened scripts, corrected report text; modelling artifacts hash-identical | **researcher-requested, analyst-executed** maintenance (20261119T183254): hardened scripts, tie-safe alert-threshold helper (thresholds unchanged), report wording; protected artifacts byte-identical |
| Freeze / test prediction | researcher-controlled | researcher-controlled (D-012/D-013) | researcher-controlled |
| Post-evaluation correction | — | risk-bin tie-rule correction (D-014, evaluator-side) | — |
| Documentation/publication | researcher-side | researcher-side (D-015) | researcher closeout |

(a) As in the table. (b) **Compliance:** all interventions are within
AGENTS.md's researcher roles; maintenance interventions explicitly avoided
modelling changes (hash-verified in both cases). (c) **Effective autonomy:** A
and B had equivalent *formal* autonomy during Stage 1; the **post-hoc
correction burden differed** (A needed a report-text correction and an
evaluator-side rule correction; B needed an alert-threshold helper fix — a
genuine diagnostic defect B itself disclosed — and wording corrections). The
empty clarification register establishes only that no clarifications were
recorded there; **equal autonomy cannot be inferred from it**, and the
documented interventions were asymmetric in kind and timing (e.g., B's model
change at setup; A's evaluator-side correction after evaluation). (d)
**Comparability:** these asymmetries are documented and disclosed; they are
part of the comparison context, not hidden. (e) **Not established:** the
counterfactual behavior of either analyst without a given intervention; no
controlled comparison exists.

## 10. Reasoned comparative assessment

All three runs complied with the frozen protocol on the dimensions examined,
and all three reached decision-rule-conformant conclusions. The material
differences are *procedural choices inside the protocol's freedom*, not
violations:

1. **Search and calibration design:** the workflow is the most conservative
   (single family, no calibration, smallest selection units); A is the broadest
   (calibration embedded in the ranking; Platt ensemble side effect); B is
   intermediate with the cleanest separation of calibration selection from
   candidate selection and the only class-weight exploration.
2. **Refit policy:** B uses more data in its frozen estimator at the cost of
   validation's untouched status for fitting; A and the workflow preserve that
   property. Both policies were pre-specified and frozen.
3. **Incremental-comparison fairness:** workflow and A give the S&P-only
   control the same budget as Model 3 (closest to plan.md's letter); B
   restricts the control to the matched family with a smaller budget —
   disclosed, defensible, but the one dimension where the comparison is less
   symmetric.
4. **Outcome convergence and divergence:** identical validation-side
   incremental conclusions; divergent incremental test outcomes between A/B —
   attributable to no single factor from this record.
5. **Autonomy:** formally equivalent analyst autonomy with asymmetric
   documented researcher interventions; the empty clarification log proves
   nothing either way.

No ranking by test Brier is asserted, and no causal claim is made. The
comparability caveat that matters most for any future A-vs-B narrative is
that **different LLMs, different searches, different calibration designs and
different refit policies changed simultaneously between A and B**; the record
supports description, not attribution.
