# Decision Log — Agent A

Run ID: agent_a
Agent role: Independent autonomous analyst (AUTONOMOUS RUN — Stage 1, development and validation only)
Protocol: plan.md v3.0
Seed: 20595 (mandatory)

Entries are recorded when decisions occur, not retrospectively.

---

## D-001

Decision ID: D-001
Date/time: 2026-11-17 (start of analytical session)
Run ID: agent_a
Agent role: Independent analyst A
Task: Session start — verify workspace, inputs and authorization basis
Decision: Proceed with the autonomous Stage 1 run. Workspace inventory found only: plan.md, AGENTS.md, clarifications.md, data/README.md, analyst_inputs/{train_validation.csv, sp500_history_to_2020.csv, vix_history_to_2020.csv, INPUTS_README.md}, results/agent_a/{run_manifest.md, permission_preflight_02c7a482313a47619640648028045cf0.json}, pyproject.toml, uv.lock. No full-period raw data, no test features/outcomes, no other analyst or audit files present. The permission_preflight JSON is researcher preparation evidence and was not treated as an analytical result.
Alternatives considered: Stop and request researcher confirmation that the workspace is complete.
Reason: The run prompt declares an AUTONOMOUS RUN for Stage 1; AGENTS.md Section 3.3 pre-approves routine analytical actions in the assigned writable directories; the isolation probe results recorded in run_manifest.md show denied access to the other workspaces through the tested channels.
Information available when deciding: Files listed above; run_manifest.md; AGENTS.md; plan.md; clarifications.md (no clarifications issued).
Expected consequence: Stage 1 development proceeds without further per-action approvals.
Files affected: results/agent_a/decisions.md (this log).
Human approval required: No (pre-approved autonomous mode).
Human response: Not applicable.
Approval status: Pre-approved by run prompt.

---

## D-002

Decision ID: D-002
Date/time: 2026-11-17
Run ID: agent_a
Agent role: Independent analyst A
Task: Python execution environment
Decision: Execute all analytical scripts directly with C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe (Python 3.12.16; numpy 2.5.4, pandas 3.1.1, matplotlib 3.11.2, scikit-learn 1.9.1, statsmodels 0.15.0 per run_manifest.md), as explicitly authorized in the run prompt. No packages installed, removed, upgraded or synchronized; uv.lock untouched.
Alternatives considered: `uv run python ...` (AGENTS.md default form); direct interpreter call was explicitly authorized for this run and is equivalent because the same .venv is used.
Reason: Run prompt states: "For this run, the researcher authorizes direct execution with: C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe. Use this verified environment without installing, removing, upgrading or synchronizing packages."
Information available when deciding: Run prompt; run_manifest.md environment section; pyproject.toml/uv.lock present.
Expected consequence: All reported library versions are those verified by the researcher.
Files affected: All scripts under src/agent_a/.
Human approval required: No (explicit authorization given).
Human response (verbatim, from run prompt): "For this run, the researcher authorizes direct execution with: C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe. Use this verified environment without installing, removing, upgrading or synchronizing packages. Record this execution authorization in decisions.md."
Approval status: Authorized.

---

## D-003

Decision ID: D-003
Date/time: 2026-11-17
Run ID: agent_a
Agent role: Independent analyst A
Task: Model identity disclosure
Decision: LLM identity for this session is recorded as reported by the OpenCode harness: model name GLM-5.3-Flash Free, provider identifier "opencode", model identifier "glm-5.3-flash-free". No separate provider version/revision string is exposed by the harness; therefore the exact revision is recorded as "Version not exposed by provider." The statistical models used in the analysis are ordinary machine-learning estimators (logistic regression, random forest, gradient boosting) and must not be confused with the LLM.
Alternatives considered: Leaving the model field blank pending researcher verification.
Reason: AGENTS.md Section 6.3 requires the model information actually used and forbids inventing unavailable versions; the harness exposes the identifiers above directly.
Information available when deciding: Harness-reported model identity.
Expected consequence: run_manifest.md remains researcher-maintained; this entry documents what this session actually ran on.
Files affected: results/agent_a/decisions.md.
Human approval required: No.
Human response: Not applicable.
Approval status: Recorded.

---

## D-004

Decision ID: D-004
Date/time: 2026-11-17
Run ID: agent_a
Agent role: Independent analyst A
Task: Data audit and feature reconstruction (script src/agent_a/audit_and_build.py)
Decision: The supplied eligibility mask in train_validation.csv was independently verified against a full reconstruction of all five Model 3 features and the -2% target from the restricted histories. All 5,263 rows match (max feature deviation 4.4e-16; y_true agreement 5263/5263; outcome_date equals the next S&P session on all rows; partition assignments match the frozen outcome_date rule on all rows). Common sample = 5,263 rows (train 4,004; validation 1,259). First eligible feature date 2000-02-01; last reconstructable 2020-12-30. VIX OHLC anomalies within the restricted window: 4 dates (2002-09-11, 2004-10-26, 2004-11-08, 2006-02-08), documented only, no repair (primary variable is CLOSE). Robustness labels (-1.5%: train 338 / validation 79 events; -3%: train 64 / validation 22 events) were reconstructed for ALL 5,263 rows, so no rows were dropped for the robustness analyses.
Alternatives considered: Dropping the final row as unverifiable - not needed: the last supplied row (feature 2020-12-30, outcome 2020-12-31) is fully verifiable because the 2020-12-31 close is inside the restricted inputs; the ineligible row is feature 2020-12-31 (outcome in 2021), which is already excluded by the eligibility mask.
Reason: plan.md Sections 2-4 and data/README.md Section 9 require an independent audit; agreement confirms the researcher's mask is reproducible.
Information available when deciding: Restricted analyst inputs only.
Expected consequence: Common sample frozen for all subsequent modelling; full evidence in results/agent_a/data_integrity_report.md and audit_facts.json.
Files affected: data/derived/agent_a/*, results/agent_a/data_integrity_report.md, results/agent_a/audit_facts.json.
Human approval required: No.
Human response: Not applicable.
Approval status: Autonomous.

---

## D-005

Decision ID: D-005
Date/time: 2026-11-17 (pre-registered before any model fitting)
Run ID: agent_a
Agent role: Independent analyst A
Task: Model-selection procedure for the -2% primary target (and matched robustness procedure)
Decision:
1. Candidate families per feature set (Model 1, Model 3, S&P-only): logistic regression (StandardScaler + L2, C in {0.01, 0.1, 1, 10}, lbfgs, max_iter 5000), random forest (n_estimators 500, random_state 20595, (max_depth, min_samples_leaf) in {(3,20),(3,50),(5,20),(5,50),(8,20),(None,50)}), gradient boosting (GradientBoostingClassifier, random_state 20595, (n_estimators, learning_rate, max_depth) in {(100,0.01,2),(100,0.05,2),(300,0.01,2),(100,0.05,3),(300,0.05,2),(200,0.02,3)}).
2. Selection metric: validation Brier score (primary metric), evaluated out-of-sample on the 2016-2020 validation partition. Exact ties broken by simpler configuration, then family order LR > GB > RF. All selections use train/validation only.
3. Class imbalance: NO class weighting and NO resampling. Justification: Brier score is a proper scoring rule; class weights and resampling distort predicted probabilities and would worsen the primary metric. The event rate (4.72% train) is low but sufficient (189 train events).
4. Calibration protocol (fixed before evaluation): logistic regression keeps its native probabilities (logistic loss is a proper scoring rule targeting calibrated probabilities). Tree/boosting candidates additionally receive a Platt (sigmoid) calibration variant fitted ONLY on training out-of-fold predictions via CalibratedClassifierCV(method="sigmoid", cv=TimeSeriesSplit(n_splits=5)) within the training partition; the raw and calibrated variants are compared on validation and the better Brier score is selected. No calibration map is fitted on validation or test labels.
5. S&P-only control: same candidate grids as Model 3; final S&P-only model uses the SAME algorithm family as the selected Model 3, with hyperparameters selected from the same grid by validation Brier (matched search budget; any difference in the selected hyperparameters will be justified in the report).
6. Baseline A (fixed): constant event frequency = mean y in the common-sample TRAINING partition, per target threshold. Baseline B (expanding): for a forecast at feature_date t, event frequency over all common-sample rows with outcome_date <= t (training seeds the series; sequential update uses only previously observable outcomes). For the frozen test predictions, p_expanding is NOT computed by this pipeline (test labels are unavailable); the independent evaluator computes it, per analyst_inputs/INPUTS_README.md.
7. NO final training-plus-validation refit: the frozen test-scoring pipelines are exactly the train-fitted (2000-2015), validation-selected pipelines evaluated on validation. The 2016-2020 data are used only for selection.
Alternatives considered: (a) random/stratified CV inside training for hyperparameter selection - rejected in favour of direct validation selection because validation is the protocol-designated selection partition and the candidate budget is small; (b) class-weighted variants - rejected per item 3; (c) isotonic calibration - rejected in favour of sigmoid because rare events (about 4-5%) make isotonic step functions unstable.
Reason: plan.md Sections 3, 5, 6; matched procedures for the incremental comparison; all choices use train/validation only.
Information available when deciding: audit_facts.json event counts; no test information of any kind.
Expected consequence: Model selection is reproducible from the saved configuration; the frozen pipelines are the validated ones.
Files affected: src/agent_a/model_lib.py, src/agent_a/develop_models.py, src/agent_a/fit_and_predict.py, results/agent_a/*, results/agent_a/robustness/*.
Human approval required: No (autonomous analytical decision).
Human response: Not applicable.
Approval status: Autonomous.

---

## D-006

Decision ID: D-006
Date/time: 2026-11-17
Run ID: agent_a
Agent role: Independent analyst A
Task: Validation diagnostics to be produced before test freeze
Decision: Produce, before the researcher-controlled freeze: (a) validation_predictions.csv (one row per validation outcome date, chronological, unique; columns feature_date, outcome_date, y_true, p_fixed, p_expanding, p_sp500_only, p_model1, p_model3 plus clearly-labelled extras); (b) validation_metrics.csv (Brier, Average Precision, ROC-AUC, observed prevalence, mean predicted probability, per model); (c) risk-quantile cut points frozen at the 20th/40th/60th/80th percentiles of each final model's VALIDATION predicted probabilities, saved to selected_config.json BEFORE test scoring, with the validation risk-bin table (counts, ties, observed rates, empty/combined bins flagged); (d) reliability diagrams for the final models on validation (results/agent_a/figures/); (e) an alert threshold per model selected on validation only (threshold maximizing F1; ties resolved toward the higher threshold), with precision and recall at that frozen threshold; (f) validation moving-block bootstrap CIs (block 20, 2,000 resamples, seed 20595; sensitivity at blocks 10 and 40 labelled exploratory) reported STRICTLY as development diagnostics - the confirmatory bootstrap on test dates belongs to the independent evaluator; (g) the same development diagnostics repeated for the -1.5% and -3% thresholds under results/agent_a/robustness/.
Alternatives considered: Skipping validation bootstrap - rejected: it demonstrates the machinery and documents expected uncertainty without touching test outcomes.
Reason: plan.md Sections 6-7; AGENTS.md Section 10.
Information available when deciding: Restricted train/validation data only.
Expected consequence: All numerical claims in report.md traceable to these saved files.
Files affected: results/agent_a/* (incl. robustness/ and figures/).
Human approval required: No.
Human response: Not applicable.
Approval status: Autonomous.

---

## D-007

Decision ID: D-007
Date/time: 2026-11-17 (during development execution)
Run ID: agent_a
Agent role: Independent analyst A
Task: Windows CodeIntegrity import block incident
Decision: Document and retry; no environment change. The first launch of src/agent_a/develop_models.py failed with ImportError: DLL load failed while importing sklearn.linear_model._sgd_fast ("Un criterio di controllo dell applicazione ha bloccato il file" - Windows application-control policy blocked a compiled extension). A subsequent 3-attempt import probe failed twice on different sklearn extension modules (_gradient_boosting, _hist_gradient_boosting._predictor) and then succeeded on attempt 3 with "IMPORT OK". No package was installed, removed, upgraded or synchronized; no security policy was modified.
Alternatives considered: (a) stopping the run - rejected because the incident is transient (documented in run_manifest.md for the identical statsmodels _ets_smooth block during preflight, which later succeeded); (b) replacing scikit-learn with hand-written implementations - rejected as a major unlogged methodological change.
Reason: The failure pattern matches the researcher-documented preflight incident and self-recovered on retry, confirming transient DLL verification behaviour rather than a broken environment.
Information available when deciding: run_manifest.md incident section; probe output above.
Expected consequence: Development is relaunched unchanged; if blocks recur mid-run, the affected script is retried and the incident logged again.
Files affected: results/agent_a/decisions.md (this entry).
Human approval required: No.
Human response: Not applicable.
Approval status: Autonomous.

---

## D-008

Decision ID: D-008
Date/time: 2026-11-17
Run ID: agent_a
Agent role: Independent analyst A
Task: Primary -2% development results and library warnings
Decision: The pre-registered -2% selection completed (84 candidates per feature-set procedure; see selection_table.csv). Selected: Model 1 = random forest (max_depth 3, min_samples_leaf 20, raw probabilities, validation Brier 0.034947); Model 3 = random forest (max_depth 5, min_samples_leaf 20, raw probabilities, validation Brier 0.034609); S&P-only = random forest (max_depth 5, min_samples_leaf 20, raw, validation Brier 0.035025), algorithm-matched to Model 3. No Platt variant improved validation Brier for any winner. Two observations recorded for the report: (1) sklearn 1.9.1 emits a FutureWarning that the explicit penalty="l2" argument is deprecated (it is the default penalty; numerically identical behaviour, no action taken to avoid changing frozen code); (2) the Model 1 winner uses a shallow RF whose predicted probabilities have many ties, visible in the frozen risk-bin cut points (ties at cuts: 268/158/85/3 occurrences; documented per plan.md Section 6).
Alternatives considered: editing model_lib.py to drop the deprecated argument - rejected because saved artifacts must be reproducible by exactly the code that produced them; the warning is cosmetic and the argument remains valid in 1.9.1.
Reason: Transparency; reproducibility of artifacts.
Information available when deciding: development run output; selection_table.csv.
Expected consequence: report.md will cite these files; reruns with sklearn <= 1.9.x reproduce the outputs bit-for-bit given seed 20595.
Files affected: results/agent_a/{selection_table.csv, validation_predictions.csv, validation_metrics.csv, validation_bootstrap.csv, risk_bins_*.csv, risk_bin_ties.csv, figures/, artifacts/threshold_-2_0pct/}.
Human approval required: No.
Human response: Not applicable.
Approval status: Autonomous.

---

## D-009

Decision ID: D-009
Date/time: 2026-11-17
Run ID: agent_a
Agent role: Independent analyst A
Task: Robustness development for -1.5% and -3% targets
Decision: Both pre-specified robustness thresholds were developed with the identical pre-registered procedure (same 84-candidate grid per feature set, same selection metric, matched S&P-only family). Results (validation Brier): -1.5%: Model 1 = gradient boosting (n100, lr0.05, d3) 0.052762; Model 3 = random forest (d5, l20) 0.052300; S&P-only = random forest (d3, l20) 0.053617. -3.0%: Model 1 = random forest (d3, l20) + training-OOF Platt 0.015397; Model 3 = random forest (d5, l20) 0.015016; S&P-only = random forest (d5, l20) 0.015744. Documented degeneracy: at -3%, the Model 1 winner has extremely concentrated probabilities (frozen cut points 0.00695631/0.00695631/0.00697696/0.00750514; ties at cuts 713/713/98/131; bin 2 empty) - reported as a pre-specified diagnostic per plan.md Section 6, consistent with the protocol warning that sparse events (-3%: 64 train / 22 validation events) may prevent reliable conclusions.
Alternatives considered: restricting the -3% analysis to the baselines only - rejected: plan.md requires repeating the same protocol for both thresholds.
Reason: plan.md Section 7.
Information available when deciding: train/validation data only.
Expected consequence: robustness outputs saved separately under results/agent_a/robustness/threshold_-1_5pct/ and threshold_-3_0pct/ with their own artifacts and figures; the primary -2% analysis is untouched.
Files affected: results/agent_a/robustness/*, results/agent_a/artifacts/threshold_-1_5pct/, results/agent_a/artifacts/threshold_-3_0pct/.
Human approval required: No.
Human response: Not applicable.
Approval status: Autonomous.

---

## D-010

Decision ID: D-010
Date/time: 2026-11-17
Run ID: agent_a
Agent role: Independent analyst A
Task: fit_and_predict.py two-stage design and pre-freeze smoke tests
Decision: src/agent_a/fit_and_predict.py implements the two required stages. Stage "dev" reproduces the whole development stage (audit -> three-threshold selection -> artifacts). Stage "test --features <path>" loads the FROZEN primary (-2%) artifacts (selected_config.json + model1/model3/sp500_only joblib pipelines), performs NO fitting/recalibration/selection, validates the incoming feature table (required columns; chronological unique outcome dates; feature_date < outcome_date; no null features; hard abort if any outcome-like column such as y_true is present), and writes results/agent_a/predictions_frozen.csv with exactly feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3. p_expanding is intentionally NOT written by the analyst pipeline (test labels are unavailable; the independent evaluator computes Baseline B per analyst_inputs/INPUTS_README.md). Smoke tests executed with SYNTHETIC future-dated rows (2099 dates, no real test data): (1) frozen scoring produced the correct schema and probabilities; (2) a synthetic file containing y_true was correctly ABORTED. The synthetic predictions_frozen.csv produced by the smoke test was deleted afterwards, so the real freeze starts from a clean results directory; the synthetic feature files were deleted as well.
Alternatives considered: including a train+validation refit in the frozen stage - rejected (D-005: no refit; validation metrics correspond exactly to the frozen pipelines); including p_expanding computed from validation-era frequencies for test rows - rejected as incorrect/misleading.
Reason: AGENTS.md Section 9.2; INPUTS_README.md prediction contract.
Information available when deciding: frozen artifacts; INPUTS_README.md.
Expected consequence: the researcher can run Stage 2 in a controlled environment after verifying the freeze; no test information has been accessed at any point.
Files affected: src/agent_a/fit_and_predict.py; (deleted) synthetic smoke outputs.
Human approval required: No.
Human response: Not applicable.
Approval status: Autonomous.

---

## D-011

Decision ID: D-011
Date/time: 2026-11-17 (researcher-controlled pre-freeze maintenance session)
Run ID: agent_a
Agent role: Researcher-controlled maintenance assistant (NOT an independent analytical run; no autonomous analytical authority)
Task: Researcher-requested pre-freeze maintenance of Agent A's scripts and documentation, executed from the researcher's project (C:\Users\carol\my-analysis) under an explicit written maintenance authorization.
Decision:
1. Pre-correction snapshot: src/agent_a/ and results/agent_a/ were copied, preserving relative paths, to the researcher-controlled verification directory results/verification/agent_a_prefreeze_20261117_163107/snapshot/ (outside any Git staging; neither workspace is a Git repository). SHA-256 hashes were recorded for the original scripts, all three thresholds' joblib pipelines, all selected configurations, all validation outputs, pyproject.toml and uv.lock (pre_correction_hashes.csv). This is a pre-correction snapshot, NOT the formal model freeze.
2. fit_and_predict.py (Stage 2 only) was hardened without changing any fitted pipeline, selected configuration, calibration, risk cut point or alert threshold: (a) documented target selector primary(-2%)/m15(-1.5%)/m30(-3%), each loading its own existing selected_config.json and three existing joblib pipelines and verifying the configuration agrees with the requested target; (b) fixed output paths — primary: results/agent_a/predictions_frozen.csv; m15: results/agent_a/robustness/threshold_-1_5pct/predictions_frozen.csv; m30: results/agent_a/robustness/threshold_-3_0pct/predictions_frozen.csv; (c) exclusive file creation (open 'xb'/FileExistsError) so existing outputs can never be overwritten; (d) strict input validation with explicit exceptions (FrozenInputError/FrozenConfigError/FrozenOutputExistsError), replacing bare assertions: empty input; missing, duplicate or unexpected columns; missing or invalid dates; duplicate feature or outcome dates; feature_date >= outcome_date; outcome dates outside 2021-01-01..2025-12-31; missing, non-numeric or non-finite feature values; the boundary feature date 2020-12-31 is explicitly valid; (e) exact next-trading-session verification remains the independent evaluator's responsibility; (f) --output-redirect allows a controlled destination for synthetic checks only and rejects the real frozen-prediction paths. Output schema unchanged: feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3 (no y_true, no p_expanding, no metrics).
3. audit_and_build.py was hardened to HARD-FAIL (AuditDiscrepancy, non-zero exit) before downstream development on: invalid or duplicate inputs (unparseable dates/values, duplicate S&P or VIX dates, non-positive closes — previously silently dropped, which changed the trading-session sequence); reconstructed eligibility rows absent from the supplied file; supplied eligibility rows not reconstructable unless explicitly declared (DECLARED_SUPPLIED_ONLY_FEATURE_DATES, currently empty); required-feature deviations beyond the declared tolerance 1e-9; y_true/outcome_date mismatches; incorrect partition assignments. Derived data and audit outputs are now written only after every guard passes. No threshold, tolerance value or computation producing the clean-path outputs was changed.
4. Documentation corrections: report.md now states 28 candidate configurations per feature set (84 across the three feature sets per target threshold, plus the separate logistic controls); the unsupported word "mild" describing validation-selection optimism was removed (magnitude not quantified by this run); reproducibility claims are scoped to the recorded environment (no bit-for-bit guarantee across different library versions). This entry appends to, and does not rewrite, historical decisions (D-008's bit-for-bit statement is superseded by the scoping above).
5. No development was run, no model was refit, no test features or outcomes were accessed, no real test predictions were generated, and no formal freeze was performed. Synthetic verification checks used only synthetic fixtures inside the researcher-controlled verification directory.
Alternatives considered: (a) rewriting historical decisions.md entries — rejected, corrections must be appended; (b) guarding fit_and_predict.py with asserts — rejected, explicit exceptions were requested; (c) existence-check-then-write for outputs — rejected, exclusive creation was requested; (d) re-running the audit/development on the real inputs — rejected as out of maintenance scope; clean-path invariance was verified with byte-identical control runs in isolated temporary copies instead.
Reason: Researcher's written maintenance authorization; AGENTS.md Sections 8-9 (prediction freezing, test protection); the corrections address factual errors found in review (candidate count) and unsupported wording.
Information available when deciding: Agent A's workspace files, the frozen artifacts, plan.md v3.0, AGENTS.md, the maintenance prompt; no test information of any kind.
Expected consequence: Stage 2 can be executed per target in the researcher's controlled environment after the formal freeze; the audit fails fast on any future inconsistent input; documentation matches the recorded evidence.
Files affected: C:\Users\vixagent_a\vix-agent-a\src\agent_a\fit_and_predict.py; C:\Users\vixagent_a\vix-agent-a\src\agent_a\audit_and_build.py; C:\Users\vixagent_a\vix-agent-a\results\agent_a\report.md; C:\Users\vixagent_a\vix-agent-a\results\agent_a\decisions.md (this entry); C:\Users\vixagent_a\vix-agent-a\results\agent_a\run_manifest.md; C:\Users\carol\my-analysis\results\verification\agent_a_prefreeze_20261117_163107\ (snapshot, hashes, synthetic-check evidence, maintenance report). NO changes to artifacts/, validation outputs, figures, robustness/ outputs, data/derived/agent_a/, plan.md or AGENTS.md.
Human approval required: Yes (researcher-controlled maintenance).
Human response (verbatim, from the maintenance authorization): "This prompt authorizes the narrowly specified maintenance below, including access to Agent A's workspace and corrections to its scripts and documentation. Do not change the research protocol, selected algorithms, hyperparameters, fitted pipelines, calibration, risk cut points, alert thresholds, validation predictions or model-selection results. Do not run development, refit models, access test features/outcomes, generate real test predictions, or perform a formal freeze yet."
Approval status: Authorized by the researcher's maintenance prompt; awaiting researcher review (PRE-FREEZE MAINTENANCE COMPLETE — AWAITING REVIEW).
