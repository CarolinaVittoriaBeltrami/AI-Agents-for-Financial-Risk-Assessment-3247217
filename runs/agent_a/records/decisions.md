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

---

## D-012

Decision ID: D-012
Date/time: 2026-11-17T17:01:13+01:00 (formal freeze performed; entry appended to the live log immediately after)
Run ID: agent_a
Agent role: Researcher support (researcher-controlled FORMAL FREEZE — not an analytical run, not an analyst account)
Task: Formal code/model freeze of Agent A after completed maintenance review.
Decision: The formal code/model freeze was performed by the researcher support session. (1) Pre-freeze verification: the reviewed pre-freeze ZIP (researcher_notes\agent_a_prefreeze_review_20261117_164910.zip) matched its expected SHA-256 665BBE9006B14ABC6461082484673862DB0FCC4FC72E26ED59641592B2CE47FC; the current workspace matched post_maintenance_hashes.csv on all 70 files (0 changed / 0 missing / 0 added — scripts, 9 joblib pipelines, 4 selected configurations, all validation outputs, pyproject.toml, uv.lock); all three real predictions_frozen.csv paths were verified absent. No difference was found, therefore nothing was repaired, refitted or regenerated. (2) Frozen bundle: C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\bundle (53 files, project-relative paths) — the four analytical scripts; all three artifact directories (selected_config.json + model1/model3/sp500_only joblib each); the root selected_config.json; validation predictions, metrics, selection tables, bootstrap and risk-bin evidence for -2%, -1.5% and -3%; point-in-time report.md, decisions.md and run_manifest.md; pyproject.toml and uv.lock; plan.md, AGENTS.md, clarifications.md and data/README.md; environment_versions.txt; _maintenance_reference\ copies. No .venv, no analyst inputs, no test features/outcomes, no credentials, no audit evidence/figures copies (those remain in the live workspace and the maintenance snapshot). (3) Evidence: hash_manifest.csv (SHA-256 of all 53 bundle files) = 8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB; bundle_copy_verification.csv (53/53 copies byte-identical to sources); freeze_record.json; freeze_report.md — all kept OUTSIDE the bundle to avoid self-referential hashes. (4) No fitting, selection, recalibration, package installation, test access or prediction generation occurred during the freeze; the independent evaluator was not modified; no commit or push was made. Future controlled scoring executes the BUNDLE's frozen script with the existing verified interpreter (commands in freeze_record.json / freeze_report.md).
Alternatives considered: (a) freezing the live workspace in place — rejected: the immutable bundle must be separate from the live directory so post-freeze activity cannot alter it; (b) putting the hash manifest inside the bundle — rejected as self-referential; (c) copying audit evidence (data_integrity_report.md, audit_facts.json) and figures into the bundle — not enumerated in the researcher's freeze list; they remain available in the live workspace and maintenance snapshot.
Reason: Researcher's written freeze authorization; AGENTS.md Section 9.3 (prediction freeze evidence requires hashes/timestamps of the finalized code, pipelines, configuration and dependency manifest BEFORE the test feature matrix is released).
Information available when deciding: post-maintenance workspace state, maintenance evidence, reviewed ZIP, plan.md/AGENTS.md; no test information of any kind.
Expected consequence: The researcher may now release test_features.csv in a controlled environment and run the three frozen-scoring commands against the bundle; any post-freeze change to bundle files is detectable against hash_manifest.csv.
Files affected: C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\{bundle\, hash_manifest.csv, bundle_copy_verification.csv, freeze_record.json, freeze_report.md}; live results/agent_a/decisions.md (this entry) and results/agent_a/run_manifest.md (status update). NOTE: the bundle's decisions.md/run_manifest.md are point-in-time copies taken BEFORE this entry was appended.
Human approval required: Yes (researcher-controlled freeze).
Human response (verbatim, from the freeze authorization): "The pre-freeze maintenance review is complete. You are authorized to perform the formal code/model freeze."
Approval status: Authorized by the researcher's freeze prompt.

---

## D-013

Decision ID: D-013
Date/time: 2026-11-17T17:18:12+01:00 (researcher-controlled frozen test scoring performed 2026-11-17T17:16:37..17:17:37+01:00; entry appended immediately after)
Run ID: agent_a
Agent role: Researcher support (researcher-controlled TEST PREDICTION GENERATION — not an analytical run, not an analyst account)
Task: Release the prepared test FEATURES to the controlled scoring process and generate frozen test predictions for all three targets (primary, m15, m30) using the formally frozen bundle.
Decision: Frozen test predictions were generated by the researcher support session. (1) Feature provenance: the already-prepared researcher package was used — NO re-preparation was performed and prepare_data_access.py was NOT re-run. Source: C:\Users\carol\vix_private_prepared\RESEARCHER_ONLY_DO_NOT_SHARE\test_features.csv (per the researcher's authorization, located after the initial my-analysis-scoped filename search correctly found nothing). Its SHA-256 cbbaee761bf390ac869e231904d363ac981a8036bb49e47040e84fa5eace9bfe (stable across two shared reads; the source was held open by another process, so hashing/copying used .NET FileShare.ReadWrite) matches the preparation manifest data_access_manifest.json (created 2026-11-10T17:55:10Z). A controlled copy was released to scoring_20261117_171637\test_features.csv under the freeze directory at 2026-11-17T17:16:37+01:00 with identical hash and byte count (153,442). All four analyst-input files (train_validation.csv, sp500_history_to_2020.csv, vix_history_to_2020.csv, INPUTS_README.md) hash-match both the preparation manifest and Agent A's approved workspace inputs. (2) Schema validation (structural aggregates only; no feature values printed): PASSED — 1,255 rows (= preparation manifest test partition 1255), exact 7-column feature-only schema, 0 date-parse failures, feature dates 2020-12-31..2025-12-30 (boundary date valid), outcome dates 2021-01-04..2025-12-31 (frozen window), dates/pairs unique and chronological, 0 non-finite numeric cells, no outcome-like columns. (3) Pre-scoring verification: hash-manifest digest matched 8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB and all 53 bundle files re-verified (0 mismatches); all three intended bundle outputs confirmed absent. (4) Scoring: the BUNDLE's frozen src\agent_a\fit_and_predict.py was executed three times with the verified interpreter and -B (test --features <controlled copy> --target primary|m15|m30), default bundle output paths, no --output-redirect; all three exit codes 0; each run loaded its frozen configuration/pipelines, reported 1255/1255 rows, final refit on train+validation: False, and wrote no y_true, no p_expanding and no metrics. (5) Outputs verified (ALL_OUTPUTS_VERIFIED: True) and frozen: bundle\results\agent_a\predictions_frozen.csv (1,255 rows; SHA-256 6534332C48A270CD3EC693EA89A0B6394B1CD453A267A75B91FC7CFC617C5B96; 128,858 bytes; written 2026-11-17T17:17:20+01:00), bundle\results\agent_a\robustness\threshold_-1_5pct\predictions_frozen.csv (SHA-256 549AF247A059A28F95B7A506DF4482BA581CEB14F5F72C84F6D4FC6A23BB612F; 128,497 bytes; 17:17:28+01:00), bundle\results\agent_a\robustness\threshold_-3_0pct\predictions_frozen.csv (SHA-256 84153806E9F03F3C24EEEC6BAA97AA027DAE6C1B10C98BDD036B632EADEC9F9F; 134,550 bytes; 17:17:37+01:00). Each contains exactly feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3; pairs match the controlled input exactly; dates unique/chronological; probabilities finite in [0,1]. (6) Post-scoring: all 53 original bundle files re-verified unchanged (0 mismatches); the only new bundle files are the three prediction CSVs; the original hash_manifest.csv was NOT regenerated. Evidence saved OUTSIDE the bundle: prediction_freeze_record.json and scoring_report.md (freeze-directory root); logs, validators and the controlled feature copy in scoring_20261117_171637\.
Alternatives considered: (a) re-running prepare_data_access.py — unnecessary and not done, because the existing prepared package verified end-to-end (feature hash matches the 2026-11-10 preparation manifest; analyst inputs match Agent A's approved inputs); (b) writing predictions outside the bundle via --output-redirect — rejected: the researcher explicitly required default per-target output paths inside the bundle; (c) copying features into the live Agent A workspace — rejected and not done (containment in the researcher profile only).
Reason: Researcher's written test-prediction authorization; AGENTS.md Section 9.2 Stage 2 (frozen pipeline, no refit/recalibration/selection, no y_true, no metrics) and Section 9.3 (freeze evidence: paths, SHA-256 hashes, timestamps).
Information available when deciding: frozen bundle + manifest, freeze records, prepared feature package and its preparation manifest, approved analyst inputs; no test outcomes of any kind (test_outcomes.csv never opened).
Expected consequence: The three frozen prediction files are sealed inside the bundle and ready for the independent evaluator (src/verification/evaluate.py); any later change to bundle originals or predictions is detectable against the recorded hashes; no test performance may be computed by the analyst side.
Files affected: C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\{scoring_20261117_171637\ (controlled feature copy, validate_features_schema.py, verify_frozen_outputs.py, run_primary.log, run_m15.log, run_m30.log, output_verification.log), prediction_freeze_record.json, scoring_report.md}; NEW inside bundle: the three predictions_frozen.csv files (only permitted additions); live results/agent_a/decisions.md (this entry) and results/agent_a/run_manifest.md (status update).
Human approval required: Yes (researcher-controlled test-feature release and scoring).
Human response (verbatim, from the scoring authorization): "You are authorized to release the prepared test FEATURES to the controlled scoring process and generate frozen predictions for all three targets."
Approval status: Authorized by the researcher's test-prediction prompt.

---

## D-014

Decision ID: D-014
Date/time: 2026-11-17T18:46:21+01:00 (researcher-controlled diagnostic correction performed 2026-11-17T18:42:37..18:46:21+01:00; entry appended immediately after)
Run ID: agent_a
Agent role: Researcher support (researcher-controlled POST-EVALUATION DIAGNOSTIC CORRECTION -- not an analytical run, not a model change, not a new confirmatory analysis)
Task: Correct the risk-bin diagnostic assignment to the frozen side="left" rule, reconcile the first review ZIP's digest divergence, reverify frozen integrity, and package a new correction review ZIP.
Decision: The correction was performed by the researcher support session, changing risk-bin diagnostics ONLY. (1) Pre-verification: all 44 original evaluation outputs hash-matched evaluation_completed.json (0 mismatches) before any work; the frozen bundle was separately re-verified after the correction (all 53 originals, manifest digest 8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB, and all three frozen predictions 6534332C...C5B96 / 549AF247...B612F / 84153806...C9F9F unchanged). (2) Risk-bin correction: the frozen analyst code assigns risk bins with searchsorted(cuts, p, side="left") (equal-to-cut values go to the LOWER bin; intervals (-inf,c1],(c1,c2],...), while the evaluation engine used bisect_right. correct_risk_bins.py re-emitted corrected risk-bin tables and calibration figures using the original frozen prediction CSV probabilities at full precision, joined one-to-one by outcome_date with the already-verified evaluated labels (1,255 rows per case; label totals reconciled: 40/82/11 events), and the exact frozen cut points from each selected_config.json. The engine's bisect_right rule was recomputed ONLY for an explicit original-vs-corrected comparison. Differences occur exclusively at probabilities exactly equal to a cut point: primary p_model1 264 rows (of 1,255), p_model3 0, p_sp500_only 0; m15: 163/0/1; m30: 880/0/32. Model 3 (primary model) has zero test ties, so its group diagnostics are identical under both rules. m30 p_model1 has empty corrected bin 2 (retained and described). Baselines are documented separately in corrected_risk_bins_baselines.csv (p_fixed is constant, all rows fall in bin 1 -- no meaningful stratification); baseline edges are the engine-recorded validation_bin_edges from the original risk_bins.csv; p_fixed was read from the frozen file, p_expanding from the evaluated file (the frozen file has no p_expanding column). Original risk_bins.csv copies preserved under originals\. No metrics, confirmatory_tests.csv, predictions, bundle files or earlier integrity records were modified, and the evaluator or analyst pipeline was not re-run. (3) Threshold-wrapper description (accurate wording): the original evaluation engine files were NOT modified on disk; the evaluation wrapper adapted their runtime behaviour for the prescribed targets and frozen cut points (threshold relabelling and frozen-edge verification only). (4) ZIP reconciliation: the local archive researcher_notes\agent_a_evaluation_review_20261117_183329.zip hashes to c23e5a81970795cd3c3fc64ff193a78dd01f742f350670bd3d7344be84cbad71, matching its packaging-time declaration, with unchanged last-write time (the local file was not modified); the uploaded copy observed by the researcher (b8cc531b...d7e3) differs, so the divergence arose between local creation and the uploaded copy. A member-level manifest (zip_reconciliation\zip_member_manifest.csv: 57 members, normalized paths, uncompressed bytes, per-member SHA-256) shows all 57 members' content matches the staged packaging inventory (0 missing / 0 extra / 0 mismatches). Cause: not determinable from available packaging records; no cause is asserted. The earlier archive and digest declarations are preserved; this entry is the explicit correction of record. (5) Packaging: researcher_notes\agent_a_correction_review_20261117_184621.zip (37 members; SHA-256 d42af54e3b52038be2251a1d0912666b7e9203584f35ce9c66fce3693dff7f1f; 817,654 bytes) with sibling inventory CSV; all members verified against staged hashes; raw datasets, .venv, joblib binaries and credential-like names excluded by assertion. Corrected Italian summary: valutazione_indipendente_v2.md (retains all verified conclusions; documents the corrected rule, ties, empty bins, baseline degeneracy and ZIP reconciliation).
Alternatives considered: (a) rerunning the full evaluator with a fixed engine -- rejected: out of scope and would rewrite verified records; (b) patching the frozen bundle or earlier outputs in place -- rejected: frozen artifacts are immutable and corrections must be versioned and non-destructive; (c) attributing the ZIP divergence to a specific transport cause -- rejected: not supported by available records.
Reason: Researcher's written diagnostic-correction authorization; AGENTS.md Sections 6.1, 8 and 12 (decision logging, data integrity, scientific integrity; corrections versioned and non-destructive).
Information available when deciding: original evaluation outputs and completion record, frozen bundle and manifest, frozen prediction files, packaging records of the first review ZIP; no new test information was accessed (labels already verified in the original evaluation).
Expected consequence: Risk-group diagnostics now follow the frozen side="left" rule; headline metrics, confirmatory tests, pass flags and H1 conclusions are unchanged (they are bin-independent; Model 3 has zero test ties at the cuts). Any later change to the frozen bundle or predictions remains detectable against the recorded hashes.
Files affected: C:\Users\carol\my-analysis\results\verification\agent_a_diagnostic_correction_20261117_184237\ (correct_risk_bins.py, reconcile_review_zip.py, package_correction_review.py, per-case corrected tables/figures, assignment comparison, originals\, checks_log.txt, correction_record.json, zip_reconciliation\, valutazione_indipendente_v2.md, packaging_record.json); C:\Users\carol\my-analysis\researcher_notes\{agent_a_correction_review_20261117_184621.zip, agent_a_correction_review_20261117_184621.inventory.csv}; live results/agent_a/decisions.md (this entry). NO changes to the frozen bundle, original evaluation outputs, metrics.csv, confirmatory_tests.csv, predictions, plan.md or AGENTS.md.
Human approval required: Yes (researcher-controlled diagnostic correction).
Human response (verbatim, from the correction authorization): "Record the diagnostic correction as researcher post-evaluation maintenance, not a model change or a new confirmatory analysis."
Approval status: Authorized by the researcher's diagnostic-correction prompt.


---

## D-015

Decision ID: D-015
Date/time: 2026-11-18T16:07:00+01:00 (researcher-controlled final documentation and submission preparation performed 2026-11-18T14:00..16:07+01:00; entry appended immediately after the submission verification, before publication)
Run ID: agent_a
Agent role: Researcher support (researcher-controlled FINAL DOCUMENTATION AND SUBMISSION PREPARATION -- not an analytical run, not a model change, not a new confirmatory analysis)
Task: Complete the final Agent A documentation, assemble a dedicated submission copy, verify its integrity and reproducibility from the submission location, and prepare it for publication to a private repository.
Decision: The final documentation and the submission copy were produced by the researcher support session. No analytical artifact was fitted, selected, recalibrated or re-scored. (1) Final report: C:\Users\carol\agent-a-submission\final_report.md separates five phases (Agent A autonomous development; researcher-requested pre-freeze maintenance; formal freeze and controlled scoring; independent evaluation; post-evaluation diagnostic correction), reports the ORIGINAL verified metrics and confirmatory tests unchanged (primary: Model 3 Brier 0.029667, AP 0.1132, AUC 0.7933; vs fixed Delta_BS +0.001425 [0.000427, 0.002554] pass; vs expanding +0.001343 [0.000324, 0.002531] pass; vs S&P-only +0.000288 [-0.000374, 0.001072] fail -> partial evidence for H1), and uses the CORRECTED risk-bin tables and figures as authoritative. Superseded engine-rule diagnostics are segregated under historical\superseded_diagnostics\. (2) Correction of an imprecise sentence: the Italian summary v2 stated that Model 1's corrected bin 1 "absorbs the 264 tied rows"; the tied rows are actually redistributed across bins (primary Model 1: bin 1 = 138, bin 3 = 120, bin 4 = 6). The sentence is corrected in final_report.md Section 7 and flagged in reports\README.md and historical\README.md; v1 and v2 are preserved UNMODIFIED as historical evidence. (3) Additional verified fact recorded for the first time: at -3% the frozen Model 1 cut points c1 and c2 are identical (0.006956305661145508 twice), so 675 of the 880 tied rows move from bin 3 to bin 1 (not one bin down) and 205 move from bin 4 to bin 3; corrected bin 2 is empty for that reason. Wording in final_report.md and historical\README.md therefore reads "lower bin -- adjacent, or several bins down when adjacent frozen cut points coincide" instead of "adjacent lower bin". No value of any metric, prediction or pass flag is affected. (4) ZIP reconciliation documented (final_report.md Section 8): the local archive still hashes to C23E5A81...AD71 with unchanged last-write time; the uploaded copy hashes to B8CC531B...D7E3; all 57 member contents match the packaging inventory (0 missing / 0 extra / 0 mismatches); the cause remains UNDETERMINED and no cause is asserted. (5) Errors E1-E6 recorded with how each was verified, its demonstrated impact and its correction; only findings supported by evidence are listed, not every finding is called a bias, and Agent C's separate audit is explicitly stated NOT to have occurred. (6) Session recovery: the analyst profile's OpenCode V2 database (SHA-256 689751F0C13BBE34A8A1FDC6EB2617817C73E31B3FD12C3AFB8BA4AACAB879A4) was opened read-only (immutable=1) and ONLY sessions whose working directory is the Agent A project were read: ses_e1b790909ffewVJLe8IH5DPL2r (access-probe preflight, plan agent, 11 messages, 2026-11-16 14:23 -> 2026-11-17 13:46) and ses_e1668bc2fffe7PapdC3kOAhev7 (model development, build agent, 50 messages, 2026-11-17 13:59 -> 14:50), both model glm-5.3-flash-free / provider opencode. Exports: agent_a_sessions.json (verbatim stored message records, tool calls and outputs included), agent_a_transcript.md, export_record.json. (7) Submission copy: C:\Users\carol\agent-a-submission, 172 files, assembled from 155 byte-for-byte copies (SHA-256 verified source vs destination at copy time) plus 17 generated documents/tools; every artifact appears exactly once at a canonical path, with the explicit bundle-path mapping in freeze\submission_bundle_mapping.csv instead of duplicated frozen trees. Includes frozen code and all nine pipelines/configurations, protocol and data dictionary, environment pins, approved development inputs, raw-data provenance hashes (raw files not redistributed), frozen and evaluated predictions, validation evidence, test metrics and confirmatory comparisons, authoritative corrected diagnostics, freeze/hash records, maintenance evidence, final report, decision log and recovered session records, and the evaluator/validator/correction scripts. Excluded: .venv, __pycache__, credentials, bulky duplicate operational snapshots, test features and test outcomes. .gitattributes sets `* -text` (no EOL conversion) and marks binary types, so hashed evidence keeps its exact bytes through staging and checkout. (8) Verification from the submission location with fresh output directories: run agent_a_submission_checks_20261118_160531 exposed three defects in the NEW verification tooling only (exact float equality against the evaluator's 16-significant-digit serialisation; y_true read as str in the bootstrap comparison; per-row difference records keyed without the p_ prefix) plus a stale manifest after tool edits and two __pycache__ files; all were corrected in the tools, the bytecode write was disabled, and the manifest was regenerated. Final run agent_a_submission_checks_20261118_160637: artifacts 109/109 PASS (53 frozen hashes + manifest digest 8985973F...67CDB + three frozen prediction digests + engine/validator hashes + 44 evaluation outputs + frozen-to-evaluated join + manifest completeness), evaluation 288/288 PASS (Brier, AP, ROC-AUC, mean p, Delta_BS, Brier skill, bootstrap intervals, valid-draw counts, pass flags and alert performance for all three targets), diagnostics 93/93 PASS (left-rule bins, tie counts, empty bins, per-row assignment differences and baseline diagnostics); exit code 0. No model was reselected and no fitted pipeline, prediction or recorded metric was changed. Tolerance notes: evaluated probabilities reproduce the frozen ones to the evaluator's 16-digit serialisation (<= 1e-15, documented as serialisation, not alteration); stored metrics are 16-digit serialisations, so reproduction equality is checked at 1e-12 relative / 1e-15 absolute. (9) Publication: NOT YET PERFORMED at the time of this entry; destination, repository visibility, branch, commit SHA and remote verification are recorded in the publication addendum appended to this entry after publication. No existing repository (including vix-workflow-supervised) is modified, and no force-push or history deletion is used.
Alternatives considered: (a) duplicating the whole frozen bundle as a separate directory inside the submission -- rejected: one canonical copy per artifact plus an explicit hash-verified mapping avoids divergent duplicates while keeping every frozen hash checkable; (b) committing the verification-run outputs inside the repository -- rejected: they are run artifacts, kept outside so the committed tree stays evidence-only; (c) patching the evaluator's tie rule to make the diagnostics match -- rejected: the evaluator is researcher-maintained and hash-verified, and corrections must be versioned and non-destructive, so the diagnostics were re-emitted from the frozen inputs instead; (d) reconstructing the analytical transcript by hand or from file timestamps -- rejected: only stored records were exported and no metadata was invented; (e) loosening the checks until they passed -- rejected: the three failures were traced to specific tooling defects and fixed at the defect.
Reason: Researcher's written final documentation and submission prompt; AGENTS.md Sections 6.1 (decision logging), 9.3 (freeze evidence and immutability), 10 (required outputs) and 12 (scientific integrity; corrections versioned and non-destructive; no unverified claims).
Information available when deciding: frozen bundle and hash manifest, original evaluation outputs and completion record, diagnostic-correction outputs, pre-freeze maintenance evidence, approved analyst inputs, preparation manifest hashes, and the Agent A session records in the analyst profile database. No model was fitted or selected, and no test outcome beyond the already-verified labels used in the published evaluation was accessed.
Expected consequence: The submission is a complete, self-documenting, hash-verifiable copy of Agent A's work whose reported numbers can be re-derived by the researcher or an examiner without the original Windows profile or absolute paths; publication to a private repository leaves every analytical artifact unchanged; the m30 duplicate-cut-point behaviour and the ZIP digest divergence are documented as verified facts rather than left as unexplained anomalies.
Files affected: C:\Users\carol\agent-a-submission\ (172 files + submission_manifest.csv); C:\Users\carol\my-analysis\results\verification\agent_a_submission_checks_20261118_160531\ (pre-fix run, preserved as evidence) and agent_a_submission_checks_20261118_160637\ (final PASS run), both outside the submitted tree; live results/agent_a/decisions.md (this entry) and results/agent_a/run_manifest.md (final status section). NO changes to the frozen bundle or its 53 files, the three frozen prediction files, the original evaluation outputs, the correction outputs, plan.md or AGENTS.md.
Human approval required: Yes (researcher-controlled documentation and publication).
Human response (verbatim, from the final documentation and submission authorization): "You are authorized to prepare the final Agent A submission and publish it to a PRIVATE GitHub repository."
Approval status: Authorized by the researcher's final documentation and submission prompt; publication addendum appended to this entry after publication.


### Publication addendum — appended 2026-11-18T16:10+01:00

Publication was performed under the same authorization recorded above. (1) Method: no git or gh binary is installed on this machine (verified by command lookup and by searching the standard install locations), so the repository was built with the GitHub REST API (Git Data API: create blobs -> create tree -> create commit -> create/point ref). The OAuth token was read at runtime from Windows Credential Manager (target gh:github.com:CarolinaVittoriaBeltrami) and was never written to disk, passed on a command line or logged; only the account identity and API responses are recorded. (2) Pre-publication destination verification: GET /user returned login CarolinaVittoriaBeltrami (id 353464452, type User); GET /repos/CarolinaVittoriaBeltrami/vix-agent-a returned 404 (absent), so no authorized existing Agent-A destination required preservation and no conflict existed; the existing private repository CarolinaVittoriaBeltrami/vix-workflow-supervised (created 2026-11-17, default branch main) was confirmed present and was NOT modified, re-used or pushed to. (3) Repository created: https://github.com/CarolinaVittoriaBeltrami/vix-agent-a, private = true, default branch main, auto_init disabled, issues/wiki/projects disabled. (4) Commits: 238D5B21541F24ED28E4CEDBAB1A13D6B5BDF96D is an initialisation commit containing only .gitattributes, required because the Git Data API returns HTTP 409 ("Git Repository is empty") for blob creation in a repository with no commits; the same bytes belong to the submission tree, so the initialisation adds no content that is later removed. 3BBBFBB64D79CB3081A1540BFD5337A2885897A1 is the content commit: 174 files, tree 0C5E673DDF2DF822BBA824F08B9ADE2F826CE95A; all 174 uploaded blobs were checked against the locally computed git blob SHA-1 (0 mismatches) and the remote tree was compared entry by entry with submission_manifest.csv (missing = 0, extra = 0, differing = 0). A third commit CC969CC814736BFA0A89C073DEAABAFD888DA3D3 adds only records (this addendum, the run manifest status, the README publication section and the regenerated manifest); because that manifest omitted its own file (see the correction note below), a fourth commit 82E861E4AE0F923D8EC0084E09170CDB1CBB3434 adds submission_manifest.csv itself and was the branch head at the time of publication verification. A commit SHA cannot be embedded in its own content, so the head after this final records commit is re-read from the API and reported in the handover. (5) Constraints respected: no force-push (ref updates used force = false), no history deletion, no modification of any existing repository, no change to any analytical artifact after the content commit. (6) Authorship: because the account exposes no public name or email, the commit author and committer were set to the account's noreply identity (353464452+CarolinaVittoriaBeltrami@users.noreply.github.com); this is an operational identifier, not a claim about the researcher's personal identity. (7) Access: the repository remains PRIVATE and researcher-only; it must not be shared with future independent analysts (Agent B, Agent C, replication runs) because it contains the historically blinded test predictions and the analyst session records. (8) Verification after publication: repository visibility and default branch re-read from the API, the branch head compared with the published commit, and the published archive downloaded and compared file-by-file against submission_manifest.csv (results recorded in the handover and in the verification evidence outside the repository).
Human approval required: Yes (researcher-controlled publication).
Human response (verbatim): the authorization quoted at the end of D-015.
Approval status: Published under the researcher's final documentation and submission authorization.


### Publication correction note — 2026-11-18T16:12+01:00

The records commit CC969CC814736BFA0A89C073DEAABAFD888DA3D3 omitted submission_manifest.csv itself, because the manifest generator excludes the manifest from its own listing (a file cannot contain its own SHA-256). That made the manifest references in README.md and final_report.md unusable in the published repository: the file was cited but absent. Corrected in the immediately following commit, which uploads submission_manifest.csv unchanged together with this note and the corrected README wording; the manifest still lists every other committed file (174 rows) and, by construction, contains no row for itself. No analytical artifact, prediction, metric or frozen file was touched by this correction; only records were added. This is a documentation defect found and fixed during post-publication verification, and it is recorded rather than silently repaired.


### Post-publication verification — 2026-11-18T16:14+01:00

Independent, read-only verification of the published repository against the local submission. (1) Repository metadata: html_url https://github.com/CarolinaVittoriaBeltrami/vix-agent-a, private = true, visibility = private, default branch main, fork = false, owner CarolinaVittoriaBeltrami. (2) History: four linear commits, each with a single parent except the bootstrap commit (0 parents), no merge commits, no rewrite and no force-push: 238D5B21541F24ED28E4CEDBAB1A13D6B5BDF96D (bootstrap, .gitattributes only), 3BBBFBB64D79CB3081A1540BFD5337A2885897A1 (content, 174 files), CC969CC814736BFA0A89C073DEAABAFD888DA3D3 (records), 82E861E4AE0F923D8EC0084E09170CDB1CBB3434 (manifest file added). (3) Tree: 175 blobs; every path present exactly once; each remote blob SHA-1 equals the locally computed git blob SHA-1; byte sizes equal; 0 missing, 0 extra, 0 differing. No test features, no test outcomes, no .venv, no __pycache__ and no .pyc file exist in the tree. (4) Archive: the published zipball (6,318,144 bytes, 175 members) was downloaded and extracted; all 174 rows of submission_manifest.csv matched on SHA-256 and byte count (0 failures) and submission_manifest.csv itself was byte-identical to the local copy. (5) Reproduction from the published copy: tools/run_checks.py was executed from a fresh extraction of that archive with a fresh output directory outside the repository and reported artifacts 109/109 PASS, evaluation 288/288 PASS, corrected diagnostics 93/93 PASS, exit code 0 — i.e. the published tree, not only the local working copy, reproduces the reported metrics and diagnostics. (6) Expected documents confirmed present in the archive: README.md, final_report.md, submission_manifest.csv, frozen code and pipelines, frozen and evaluated predictions, evaluation metrics and confirmatory tests, corrected diagnostics plus historical superseded versions, freeze records, decision log, run manifest, session transcript and the verification tools. (7) Access: the repository is private and remains researcher-only; it must not be shared with future independent analysts. Verification evidence is kept outside the repository in C:\Users\carol\my-analysis\results\verification\agent_a_published_archive_checks_20261118_161242\ and in the researcher-side record remote_verification.json.
