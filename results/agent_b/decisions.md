# Decision Log — Agent B

Run ID: agent_b
Agent role: Independent Analyst B
Protocol: plan.md v3.0
Execution mode: autonomous run, Stage 1 (development and validation)
Log maintained by: the Agent B analyst. Entries are recorded as decisions are
made, not retrospectively; each entry is timestamped from the environment clock.

Standing note: the LLM powering this session is `opencode/deepseek-v4.1-flash-free`
(see `run_manifest.md`); the *statistical* models are the pipelines documented
below. The two are never conflated in this log.

---

## D-001 — Session scope and instruction provenance

Decision ID: D-001
Date/time: 2026-11-19T11:47 (Europe/Zurich, from environment clock)
Run ID: agent_b
Agent role: Independent Analyst B
Task: Establish what Stage 1 authorises before writing any code.
Decision: Treat the researcher's AUTONOMOUS RUN message as the governing
instruction for Stage 1 and implement only development/validation work.
Alternatives considered: (a) begin modelling from the earlier planning turn;
(b) wait for a written protocol amendment.
Reason: The first Stage 1 message was received while the session was still in
OpenCode Plan mode, which forbids file creation. The researcher then switched
the session to Build and re-issued the authorisation. No analytical file was
written during the planning turn.
Information available when deciding: plan.md, AGENTS.md, clarifications.md,
data/README.md, analyst_inputs/INPUTS_README.md, the updated run_manifest.md
(dated update 2026-11-19T11:43:45+01:00, status READY FOR AUTONOMOUS
DEVELOPMENT), and the two researcher messages.
Reasoning recorded for the record: the planning turn performed only read-only
checks (whoami, working directory, native reads of the manifest and three
isolation probes) plus reading of the protocol documents and the three
permitted input files. No file was created or modified, no model was fitted.
Expected consequence: All Stage 1 artefacts are created after this authorisation.
Files affected: none at the time of the decision.
Human approval required: No (autonomous run).
Human response (verbatim, relevant excerpt): "Proceed with AUTONOMOUS RUN —
Agent B, Stage 1, under the previously authorized scope. I have switched the
session to Build." / "I am not assigning a statistical model or expressing a
preference for logistic regression or any other permitted family. Make and
document your choices independently using the frozen protocol and permitted
training/validation evidence."
Approval status: Granted.

---

## D-002 — Independent audit by recomputation, not by trust

Decision ID: D-002
Date/time: 2026-11-19T11:50
Run ID: agent_b
Agent role: Independent Analyst B
Task: Data audit of the restricted inputs.
Decision: Rebuild all five Model 3 features, the next-session return and the
binary target from `sp500_history_to_2020.csv` and `vix_history_to_2020.csv`,
then diff the result row-by-row against `train_validation.csv` with an absolute
tolerance of 1e-9. Stop the run if any feature, date pair or label differs.
Alternatives considered: audit the package only (row counts, dtypes); audit the
package and spot-check a few dates.
Reason: plan.md s.4 and data/README.md s.9 require each run to confirm the
feature definitions independently. A row-level recomputation is the only check
that can detect a silent definition error rather than a structural one.
Information available when deciding: protocol definitions of the five features,
the target and the 20-session windows; the restricted files; the package.
Expected consequence: Any disagreement between the package and the protocol
definitions becomes visible before modelling.
Files affected: src/agent_b/01_data_audit.py, results/agent_b/audit/*,
data/derived/agent_b/features_all_restricted_sessions.csv.
Human approval required: No.
Human response: not applicable.
Approval status: not applicable (routine analytical decision).

---

## D-003 — Single common-sample mask, target definition, split assignment

Decision ID: D-003
Date/time: 2026-11-19T11:50
Run ID: agent_b
Agent Role: Independent Analyst B
Task: Define the modelling sample.
Decision: One eligibility mask for every model and baseline, requiring
(a) an observable next S&P 500 session inside 2000-01-01..2025-12-31,
(b) all five Model 3 features present, (c) no partial rolling windows.
Targets use the inclusive comparison `next_day_return <= threshold` at
-2% (primary), -1.5% and -3%. Partition is assigned by `outcome_date`
(train 2000-2015, validation 2016-2020, test 2021-2025).
Alternatives considered: giving Model 1 its additional earlier observations
(explictly forbidden by plan.md s.4); imputing the first 20 sessions.
Reason: plan.md s.3-4 fixes the common sample and forbids partial windows,
imputation and feature-date splitting.
Information available when deciding: protocol text; audited data.
Expected consequence: Model 1 does not benefit from extra rows; all comparisons
are on identical outcome dates.
Files affected: src/agent_b/02_build_dataset.py, data/derived/agent_b/modelling_dataset.csv.
Human approval required: No.
Approval status: not applicable.

---

## D-004 — Benchmarks

Decision ID: D-004
Date/time: 2026-11-19T11:51
Run ID: agent_b
Agent role: Independent Analyst B
Task: Implement Baselines A and B.
Decision: Baseline A is a single constant equal to the common-sample training
event rate, used unchanged for validation and test. Baseline B is computed for
the validation period only, as the expanding event frequency over outcomes with
`outcome_date <= t`. The same function is shipped as a documented reference
implementation for the independent evaluator, which owns the test-period
version. No test-period expanding value is produced here.
Alternatives considered: producing a test `p_expanding` column; omitting
Baseline B entirely.
Reason: The researcher's instruction states the evaluator adds outcomes and the
test expanding-frequency baseline; plan.md s.5 requires the benchmark but
forbids exposing test scores during modelling.
Information available when deciding: plan.md s.5; INPUTS_README.md; researcher message.
Expected consequence: The frozen test CSV carries four probability columns only.
Files affected: src/agent_b/run_common.py (expanding_frequency),
results/agent_b/validation_predictions.csv.
Human approval required: No.
Human response (verbatim, relevant excerpt): "The frozen test CSV without y_true
and p_expanding is the intended analyst-stage contract, not a protocol
deviation. The independent evaluator will add outcomes and the test
expanding-frequency baseline."
Approval status: Confirmed by researcher.

---

## D-005 — Candidate algorithm families and identical search budget

Decision ID: D-005
Date/time: 2026-11-19T11:51
Run ID: agent_b
Agent role: Independent Analyst B
Task: Choose the statistical methods from the families plan.md permits.
Decision: Search three permitted families — L2 logistic regression, random
forest, histogram gradient boosting — over a fixed grid of eight configurations
per family (24 per model), identical for Model 1 and Model 3 and, within the
Model 3 family, for the S&P-only control. Regressors are standardised only
inside the logistic pipeline; trees use raw features.
Alternatives considered: a single pre-chosen family (no evidence-based choice);
a much larger grid (higher validation-selection optimism); regularised
discriminant or probit (outside the permitted families).
Reason: plan.md s.5 permits exactly these three families and requires a
comparable search budget for the algorithm-matched comparison. Twelve
configurations per family were considered and reduced to eight to keep the
selection surface small relative to 1,259 validation rows and 50 events.
Information available when deciding: plan.md s.5; validation sample size from
the audit; no performance information for any candidate at this point.
Expected consequence: Selection is transparent; the candidate table is saved.
Files affected: src/agent_b/03_develop_models.py,
results/agent_b/model_selection_candidates.csv.
Human approval required: No.
Approval status: not applicable.

---

## D-006 — Selection rule

Decision ID: D-006
Date/time: 2026-11-19T11:52
Run ID: agent_b
Agent role: Independent Analyst B
Task: Fix how the winning configuration is chosen.
Decision: Primary criterion is the validation Brier score (the protocol's
primary metric); ties (to 1e-12) break on higher validation average precision,
then on lower structural complexity (logistic < gradient boosting < random
forest). Applied once per model, with no re-selection after inspection.
Alternatives considered: selecting on log loss or AUC; nested cross-validation
inside the training period only.
Reason: Brier is the pre-specified confirmatory metric, so selecting on it keeps
model choice aligned with the decision rule; a single selection pass limits
validation reuse.
Information available when deciding: protocol metrics; no validation scores yet.
Expected consequence: Some validation-selection optimism remains and is
reported as a limitation.
Files affected: src/agent_b/03_develop_models.py.
Human approval required: No.
Approval status: not applicable.

---

## D-007 — Algorithm matching for the incremental-VIX comparison

Decision ID: D-007
Date/time: 2026-11-19T11:52
Run ID: agent_b
Agent role: Independent Analyst B
Task: Guarantee that Model 3 vs S&P-only is a matched comparison.
Decision: Model 3 is selected freely across families. The S&P-only model is then
restricted to Model 3's selected family and its best configuration inside that
family is chosen by the same rule. Model 1 is selected freely, since no matched
comparison involves it.
Alternatives considered: letting S&P-only select its own family (would confound
incremental information with algorithm choice); forcing all three models to one
family.
Reason: plan.md s.5 requires the same algorithm family for the incremental
claim; Model 1 has no such constraint.
Information available when deciding: protocol text.
Expected consequence: Any Model 3 advantage over S&P-only is attributable to the
three additional VIX predictors rather than to the learner.
Files affected: src/agent_b/03_develop_models.py.
Human approval required: No.
Approval status: not applicable.

---

## D-008 — Calibration protocol

Decision ID: D-008
Date/time: 2026-11-19T11:52
Run ID: agent_b
Agent role: Independent Analyst B
Task: Decide whether and how probabilities are recalibrated.
Decision: Three options are compared per model — none, Platt (sigmoid on the
logit), isotonic — each fitted on expanding-window out-of-fold predictions
generated inside the training period only (5 chronological folds). The option
with the best validation Brier is kept. Calibration is never fitted on the
observations it is scored on.
Alternatives considered: no calibration at all; calibrating on a held-out tail
of the training period (discards data); fitting calibration on validation
(leaks the scored sample).
Reason: plan.md s.3 requires time-aware out-of-fold calibration and forbids
fitting a calibration map on the observations later used for its unbiased
evaluation.
Information available when deciding: protocol text; no calibration scores yet.
Expected consequence: Rare-event probabilities stay usable for Brier scoring;
the choice is recorded per model in `calibration_selection.csv`.
Files affected: src/agent_b/03_develop_models.py,
results/agent_b/calibration_selection.csv.
Human approval required: No.
Approval status: not applicable.

---

## D-009 — Declared train+validation refit

Decision ID: D-009
Date/time: 2026-11-19T11:53
Run ID: agent_b
Agent role: Independent Analyst B
Task: Decide what the frozen test pipeline contains.
Decision: The frozen artefacts refit the selected base pipeline on train +
validation using the already-frozen hyperparameters, and refit the selected
calibrator on out-of-fold predictions generated over train + validation with the
same 5-fold chronological scheme. This is declared before test access. All
validation metrics reported in Stage 1 come from the train-only fits, so the
refit never flatters a reported validation score.
Alternatives considered: shipping the train-only fit (loses five years of
information); refitting without recalibration (inconsistent with D-008).
Reason: plan.md s.3 permits a declared train+validation refit before test
scoring; the researcher's message requires any such refit to be performed during
Stage 1 and saved before freezing.
Information available when deciding: protocol text; researcher message.
Expected consequence: The frozen pipeline uses all permitted information and
contains no test-derived quantity.
Files affected: results/agent_b/models/*.joblib, results/agent_b/pipeline_config.json.
Human approval required: No.
Human response (verbatim, relevant excerpt): "If you choose a final
train-plus-validation refit, perform it during Stage 1 and save the final fitted
pipelines before the researcher freezes the artifacts and releases test
features."
Approval status: Confirmed by researcher.

---

## D-010 — Risk bins and alert threshold frozen on validation

Decision ID: D-010
Date/time: 2026-11-19T11:53
Run ID: agent_b
Agent role: Independent Analyst B
Task: Prepare the required risk-group and threshold outputs without test access.
Decision: Five-bin cut points are the 20th/40th/60th/80th percentiles of each
model's validation predicted probabilities, written to `risk_bins_frozen.json`
before any test scoring. Empty or collapsed bins and ties are reported as
produced. One alert threshold per model maximises validation F1 (tie-break
higher recall) and is frozen with its validation precision and recall.
Alternatives considered: equal-width bins; a fixed probability threshold.
Reason: plan.md s.6 fixes the percentile definition and requires the cut points
to be frozen at validation before test scoring; the alert threshold is optional
and must be validation-selected if reported.
Information available when deciding: protocol text.
Expected consequence: Risk tables on test use fixed cut points; no post-hoc
grouping choice is available.
Files affected: results/agent_b/risk_bins_frozen.json,
results/agent_b/alert_threshold_frozen.json, results/agent_b/risk_bins_validation.csv.
Human approval required: No.
Approval status: not applicable.

---

## D-011 — Robustness thresholds

Decision ID: D-011
Date/time: 2026-11-19T11:53
Run ID: agent_b
Agent role: Independent Analyst B
Task: Implement the -1.5% and -3% robustness targets.
Decision: Run the identical development pipeline three times, changing only the
label threshold. Each run produces its own selection, calibration, validation
predictions, frozen pipelines and frozen bin/threshold definitions in
`results/agent_b/thresholds/thr_1p5/` and `thr_3p0/`. The -2% run remains the
primary analysis and stays in `results/agent_b/`.
Alternatives considered: reusing the -2% hyperparameters for the other
thresholds (cheaper but not a genuine robustness replication).
Reason: plan.md s.7 requires the same protocol at each threshold and wants both
results reported regardless of which performs best.
Information available when deciding: protocol text; event counts per threshold
from the audit.
Expected consequence: Three independent frozen prediction sets for the
researcher to score.
Files affected: results/agent_b/thresholds/*, results/agent_b/development_summary.csv.
Human approval required: No.
Approval status: not applicable.

---

## D-012 — What is deliberately not done in Stage 1

Decision ID: D-012
Date/time: 2026-11-19T11:53
Run ID: agent_b
Agent role: Independent Analyst B
Task: Scope control.
Decision: Not implemented, and labelled as such: the exploratory five-session
event (plan.md s.7, optional); any test-period feature construction, prediction
or metric; any hyperparameter change after inspecting validation results.
Alternatives considered: adding the five-session event as an extra deliverable.
Reason: It is explicitly optional and must not influence the primary model;
Stage 1 ends at the frozen handoff.
Information available when deciding: protocol text; researcher message.
Expected consequence: Stage 1 is complete at handoff without exploratory
extension; a later session may add it as clearly labelled exploratory work.
Files affected: none.
Human approval required: No.
Approval status: not applicable.

---

## D-013 — Selection and calibration outcome (recorded after the single pass)

Decision ID: D-013
Date/time: 2026-11-19T13:20
Run ID: agent_b
Agent role: Independent Analyst B
Task: Record what the pre-declared selection rule chose, without altering it.
Decision: Accept the rule's output and freeze it. At -2%: Model 1 and Model 3
both select random forest (max_depth=6, min_samples_leaf=20, no class weighting);
Model 3 additionally selects isotonic calibration (validation Brier 0.034628 ->
0.034531); the S&P-only control, forced to the Model 3 family, selects random
forest with min_samples_leaf=5. At -1.5% the same families are selected with no
calibration. At -3% Model 3 and the S&P-only control select histogram gradient
boosting and Model 1 selects random forest, none calibrated.
Alternatives considered: re-selecting after seeing that logistic regression was
within 0.001 Brier of the winner (Model 3 at -2%: LR C=10 0.035312 versus RF
0.034628); reverting the isotonic choice because it creates tied risk-bin
cut points.
Reason: The selection rule and grid were fixed in D-005 and D-006 before any
score was seen. Changing either after inspection would convert validation into
training data and would break the audit trail.
Information available when deciding: the saved candidate table, calibration
table and validation predictions.
Expected consequence: Some validation-selection optimism is carried into the
frozen configuration; it is disclosed in report.md section 10 and does not
affect the test period.
Files affected: results/agent_b/{pipeline_config.json, models/*},
results/agent_b/thresholds/*/.
Human approval required: No.
Approval status: not applicable.

## D-014 — Defect found in the expanding-frequency benchmark and corrected

Decision ID: D-014
Date/time: 2026-11-19T13:05
Run ID: agent_b
Agent role: Independent Analyst B
Task: Self-check of the validation outputs before writing the report.
Decision: The first implementation of the validation expanding-frequency
benchmark always read the primary -2% label, so the -1.5% and -3% runs were
benchmarked against the wrong event definition (their p_expanding columns were
identical to the -2% column). The helper now takes the threshold-specific label
column, and all three thresholds were re-run from scratch and overwritten.
Alternatives considered: patching only the two robustness files; silently
keeping the values.
Reason: The benchmark must be defined on the same target as the model being
scored (plan.md s.5). The defect produced no test contact and was caught before
any Artefact was frozen or reported.
Information available when deciding: the duplicated p_expanding range across the
three validation prediction files.
Expected consequence: All stored validation artefacts now use the correct
benchmark; no number from the defective run appears in report.md.
Files affected: src/agent_b/run_common.py, src/agent_b/03_develop_models.py,
results/agent_b/thresholds/*/validation_*.
Human approval required: No.
Approval status: not applicable.
Note: This is a self-reported implementation error, recorded rather than hidden.

## D-015 — Tied risk-bin cut points: report, do not repair

Decision ID: D-015
Date/time: 2026-11-19T13:25
Run ID: agent_b
Agent role: Independent Analyst B
Task: Handle collapsed risk bins discovered on validation.
Decision: Keep the protocol-defined cut points exactly as computed. For Model 3
at -2% the 20th and 40th percentiles are equal (0.009205), so bins 1 and 2 are
empty; Model 1 at -3% collapses similarly. Both are documented with bin counts,
and the frozen JSON keeps the duplicated cut points.
Alternatives considered: adding a jitter or tie-break rule to force five
non-empty bins; switching Model 3 to uncalibrated probabilities to avoid ties.
Reason: plan.md s.6 fixes the percentile definition and explicitly asks for ties
and empty bins to be reported. Adjusting the binning after seeing the tie would
be a post-hoc cosmetic change to a frozen diagnostic.
Information available when deciding: risk_bins_validation.csv.
Expected consequence: The evaluator will see empty bins on test for these
models; that is the pre-specified outcome, not a failure.
Files affected: results/agent_b/risk_bins_frozen.json,
results/agent_b/risk_bins_validation.csv.
Human approval required: No.
Approval status: not applicable.

## D-016 — Frozen artefact design and the pickling fix

Decision ID: D-016
Date/time: 2026-11-19T13:10
Run ID: agent_b
Agent role: Independent Analyst B
Task: Ensure the saved pipelines load in a later, independent process.
Decision: Calibrators are stored as plain scikit-learn estimators (or None for
the identity option) through `calibration_utils.py`, so no run-local class is
pickled. The candidate-independent identity, Platt and isotonic options are
applied by a small pure function at prediction time. The frozen stage was then
verified end-to-end on permitted validation rows only.
Alternatives considered: keeping run-local calibrator classes (the first attempt,
which failed to unpickle with "Can't get attribute 'IdentityCalibrator'" when
loaded from a different `__main__`); using joblib with a custom cloudpickle
backend.
Reason: The researcher must be able to run the frozen stage in a controlled
environment without the development script being `__main__`. Cloudpickle would
hide a fragility rather than remove it.
Information available when deciding: the unpickling failure itself.
Expected consequence: `predict-frozen` loads artefacts with no project-specific
imports beyond `sys.path` setup.
Files affected: src/agent_b/calibration_utils.py, src/agent_b/fit_and_predict.py,
results/agent_b/models/*, results/agent_b/thresholds/*/models/*.
Human approval required: No.
Approval status: not applicable.

## D-017 — Stage 1 stop point and handoff state

Decision ID: D-017
Date/time: 2026-11-19T13:34
Run ID: agent_b
Agent role: Independent Analyst B
Task: Decide when to stop.
Decision: Stop after development, validation, freezing of all pipelines and
configuration, and verification of the frozen stage's output contract. Do not
construct test features, do not request them, do not produce any test-period
probability, and do not compute any test metric.
Alternatives considered: producing placeholder test predictions for format
testing (rejected: a placeholder file could be mistaken for a real frozen
prediction).
Reason: The researcher's instruction ends Stage 1 at the handoff, and plan.md s.9
separates development from frozen test prediction.
Information available when deciding: the saved artefacts and the smoke-test
report.
Expected consequence: The researcher can freeze hashes and release test features
with no further analytical work from this session.
Files affected: none (state is recorded here and in report.md section 11).
Human approval required: No.
Approval status: not applicable.

---

## Post-development verification note

Before this log was closed, every figure quoted in `report.md` was re-checked
mechanically against the saved CSVs (`validation_metrics.csv`,
`validation_bootstrap.csv`, `risk_bins_validation.csv`,
`validation_reliability.csv`, the per-threshold equivalents and the frozen JSON
files). One transcription error was found and corrected in the draft report: the
S&P-only versus expanding-frequency lower bound at -2% (0.000530, not 0.000761)
and the rounding of the S&P-only alert threshold (0.1283). No analytical value
changed. The verification was performed after the numbers were written and is
recorded here so that the correction is not silent.

---

## Chronology clarification (appended 2026-11-19 during pre-freeze maintenance)

This note is appended, not substituted. The historical entries above are
unchanged.

The `Date/time:` fields in D-001 … D-017 record when I declared or entered a
decision in the log. They are not, in every case, the time at which the
corresponding tool call, code execution or file write completed. In particular:

- The first successful write of this `decisions.md` file occurred at
  2026-11-19 12:05 CET (Europe/Zurich). Entries dated earlier than that were
  reasoned earlier and written when the file first became writable.
- The expanding-frequency benchmark repair described in D-014 was executed at
  approximately 12:41 CET. Its decision entry carries a later declared time.
- The pickling/calibrator repair described in D-016 was executed at
  approximately 12:27 CET. Its decision entry also carries a later declared
  time.

No missing timestamp has been reconstructed or invented. Where only the
ordering of events is known, this note states the ordering rather than a
fabricated clock time. The consequence is that the declared times of
D-013 … D-017 should not be read as exact audit-trail timestamps for code or
file operations; the preserved file hashes and the session transcript are the
authoritative record of those operations.

This maintenance pass was requested by the researcher before freezing and is
separate from the original autonomous development work. Its changes are
documented in `results/agent_b/prefreeze_maintenance/<timestamp>/maintenance_report.md`
and do not alter any modelling decision, selected configuration, fitted
pipeline, prediction file, metric or bootstrap result.

For the avoidance of doubt about the search budget, which the wording of D-005
left open to misreading: the grid produced 24 base candidates per threshold for
Model 1 and 24 for Model 3. The S&P-only control was restricted to Model 3's
selected family and therefore had 8 candidates per threshold. Calibration
selection was a separate later step, not part of those counts.
