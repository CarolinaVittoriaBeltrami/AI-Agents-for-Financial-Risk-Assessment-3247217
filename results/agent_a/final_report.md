# Agent A — Final Report

**Project:** AI Agents for Financial Risk Assessment — can the VIX provide early warning signals of significant S&P 500 losses?  
**Run ID:** `agent_a`  
**Protocol:** `plan.md` v3.0 (10 November 2026)  
**Report date:** 18 November 2026  
**Status of Agent A:** analyst stage complete; independent evaluation complete; post-evaluation diagnostic correction complete.  
**Primary conclusion:** **partial evidence for H1** under the pre-specified decision rule.

This report separates five phases that must not be conflated:

1. Agent A's original autonomous development (train/validation only);
2. researcher-requested pre-freeze technical maintenance;
3. formal freeze and controlled test scoring;
4. independent evaluation of the frozen predictions;
5. post-evaluation diagnostic correction (risk-bin assignment and ZIP reconciliation).

The metrics, confirmatory tests and alert performance reported in Sections 6–7 are the **original verified evaluation outputs**, unchanged by the diagnostic correction. The risk-group tables and calibration figures in Section 8 are the **corrected, authoritative diagnostics**. Superseded diagnostics are retained as historical evidence and are never mixed with authoritative outputs.

---

## 1. Executive summary

Using only VIX and S&P 500 information available at the close of day `t`, three models predicted the probability of a next-session S&P 500 loss of at least 2% (`r_(t+1) <= -0.02`). The common test sample contains **1,255 outcome dates (2021-01-05 to 2025-12-31) and 40 events** (prevalence 3.19%).

| Model | Test Brier | AP | ROC-AUC |
|---|---|---|---|
| Fixed training frequency (`p_fixed`) | 0.031092 | 0.0319 | 0.500 |
| Expanding frequency (`p_expanding`) | 0.031010 | 0.0366 | 0.5349 |
| S&P-only control (`p_sp500_only`) | 0.029955 | 0.1190 | 0.7417 |
| Model 1 — VIX-only (`p_model1`) | 0.029867 | 0.0914 | 0.7869 |
| **Model 3 — expanded VIX + market (`p_model3`)** | **0.029667** | **0.1132** | **0.7933** |

Pre-specified decision rule (Model 3, fixed order, 95% paired moving-block bootstrap, block 20, 2,000 draws, seed 20595):

- vs fixed training frequency: Δ_BS = **+0.001425**, CI [0.000427, 0.002554] → **passes**;
- vs expanding frequency: Δ_BS = **+0.001343**, CI [0.000324, 0.002531] → **passes**;
- vs algorithm-matched S&P-only: Δ_BS = **+0.000288**, CI [−0.000374, 0.001072] → **does not pass**.

Two of three comparisons pass, so the protocol requires reporting **partial evidence** for H1 and stating exactly which comparisons passed. This is **not** demonstrated incremental VIX superiority: the incremental comparison's confidence interval includes zero. Nothing here is causal evidence, and better Brier scores do not imply profitable trading.

---

## 2. Research protocol and data boundaries (summary)

Agent A implemented `plan.md` v3.0 as frozen before modelling:

- target: `y_(t+1) = 1` if the next **S&P 500 trading session** return is ≤ −2% (inclusive), with `feature_date = t`, `outcome_date = t+1`;
- splits assigned by `outcome_date`: train 2000-01-01..2015-12-31, validation 2016-01-01..2020-12-31, test 2021-01-01..2025-12-31;
- mandatory common sample requiring an observable target and all five Model 3 features (Model 1 does not receive extra observations);
- Model 1 = VIX close only; Model 3 = VIX close, VIX change, VIX relative-to-20-day-average, S&P 500 return, S&P 500 realized volatility (20-day, not annualised); S&P-only control = the two S&P predictors;
- benchmarks: fixed training-frequency probability and a point-in-time expanding frequency; algorithm-matched S&P-only control;
- robustness targets at −1.5% and −3%; primary target remains −2%;
- seed 20595 throughout.

Data provenance (recorded in `protocol/data_provenance.json`): raw S&P 500 (`sp500.xls`, SHA-256 `cdf569ff…f58958`) and Cboe VIX (`VIX_History.csv`, SHA-256 `89d2c4f6…b2f0b7`) were hashed before and after preparation with identical results; 6,518 eligible common-sample rows (train 4,004; validation 1,259; test 1,255); first/last outcome dates 2000-02-02 and 2025-12-31. Analysts received only the approved restricted inputs (`data/analyst_inputs/`). Full-period raw files and the test feature matrix were withheld from the analyst workspace and are **not** redistributed in this repository.

Known protocol limitation, stated in `plan.md` §2: post-period descriptive counts had been seen during project planning, so the holdout is **not** described as completely blind.

---

## 3. Phase 1 — Agent A's original autonomous development

Agent A ran as an autonomous analyst in an isolated workspace (`C:\Users\vixagent_a\vix-agent-a`) under `AGENTS.md` §3.3, with the approved inputs only. Development used exclusively training and validation data:

1. `src/agent_a/audit_and_build.py` rebuilt the common sample from the approved inputs, verified feature definitions and wrote the derived datasets, the data-integrity report and the audit facts.
2. `src/agent_a/develop_models.py` evaluated candidate configurations (28 per feature set; 84 per target threshold across the three feature sets, plus separate logistic controls) using chronological validation selection, and wrote the selection tables, validation metrics/bootstrap evidence and the selected configurations.
3. Selected pipelines (all random forests; no Platt calibration, decided on validation):

| Model | Family | Hyperparameters | Validation Brier |
|---|---|---|---|
| Model 1 (VIX-only) | random forest | max_depth 3, min_samples_leaf 20 | 0.034947 |
| Model 3 (expanded) | random forest | max_depth 5, min_samples_leaf 20 | 0.034609 |
| S&P-only control | random forest | max_depth 5, min_samples_leaf 20 | 0.035025 |

Model 3 and the S&P-only control share the same algorithm family, the same hyperparameter-search budget and the same chronological selection procedure, as required for the incremental comparison. Nine fitted pipelines (three models × three targets) and the selected configurations were saved under `artifacts/` and later frozen. The full decision history is in `records/decisions.md` (D-001..D-010).

The recorded development session was recovered from the analyst profile's OpenCode database for this submission (Section 11).

---

## 4. Phase 2 — Researcher-requested pre-freeze maintenance (D-011)

Before freezing, the researcher requested narrowly scoped technical maintenance. No model, hyperparameter, calibration, cut point, alert threshold, validation prediction or selection result was changed:

- `fit_and_predict.py` Stage 2 was hardened: explicit target selection per threshold, fixed output paths, exclusive file creation (no overwrite), strict input/configuration validation with explicit exceptions, and a `--output-redirect` option restricted to synthetic checks (it rejects the real frozen-prediction paths). The output schema is unchanged.
- `audit_and_build.py` was hardened to fail fast on invalid or duplicate inputs, unreconstructable eligibility rows, feature deviations beyond 1e-9 and label/partition inconsistencies. Previously some malformed rows were silently dropped, which could have changed the trading-session sequence; the clean-path outputs were verified byte-identical in isolated control runs.
- Documentation: `report.md` corrected to state 28 candidate configurations per feature set (84 per threshold) and the unsupported word "mild" describing validation-selection optimism was removed (magnitude not quantified). Reproducibility claims were scoped to the recorded environment.

Evidence: `maintenance/maintenance_report.md`, `maintenance/pre_correction_hashes.csv`, `post_maintenance_hashes.csv`, `script_hashes_before_after.csv`. The pre-correction snapshot (including duplicate pipeline binaries) is retained by the researcher and deliberately **not** duplicated here.

---

## 5. Phase 3 — Formal freeze (D-012) and controlled test scoring (D-013)

**Freeze.** On 2026-11-17 the frozen bundle (53 files) was assembled outside the analyst workspace: the four analytical scripts, three artifact directories (nine joblib pipelines and their configurations), the root configuration, all validation evidence for the three targets, point-in-time `report.md`/`decisions.md`/`run_manifest.md`, `pyproject.toml`, `uv.lock`, `plan.md`, `AGENTS.md`, `clarifications.md`, the data dictionary, `environment_versions.txt` and the maintenance reference. Evidence kept outside the bundle: `freeze/hash_manifest.csv` (SHA-256 of all 53 files; manifest digest `8985973F…67CDB`), `freeze/bundle_copy_verification.csv` (53/53 byte-identical), `freeze/freeze_record.json`, `freeze/freeze_report.md`.

**Controlled scoring.** After freeze verification, the researcher released the prepared test **features** (SHA-256 `cbbaee76…e9bfe`; 1,255 rows) to the frozen `fit_and_predict.py` in a controlled environment. Each of the three targets was scored once with the frozen pipelines; no refit on train+validation, no recalibration and no model selection occurred. Outputs (verified, then sealed):

| Target | Frozen predictions file | Rows | SHA-256 |
|---|---|---|---|
| −2% (primary) | `predictions/frozen/primary.csv` | 1,255 | `6534332c…c5b96` |
| −1.5% (m15) | `predictions/frozen/m15.csv` | 1,255 | `549af247…b612f` |
| −3% (m30) | `predictions/frozen/m30.csv` | 1,255 | `84153806…c9f9f` |

Frozen files contain exactly `feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3` — no `y_true`, no `p_expanding`, no metrics. The prediction freeze record is `freeze/prediction_freeze_record.json`; the scoring report is `freeze/scoring_report.md`.

**Important limitation (AGENTS.md §9.5).** Hashes demonstrate the state of the files before and after scoring; they cannot by themselves prove that test outcomes were inaccessible at every earlier moment. The organisational safeguard was the independent, researcher-held data-access arrangement; that arrangement, not the hash, is what supports the blinding claim.

---

## 6. Phase 4 — Independent evaluation

The independent evaluation used the workflow's sanctioned wrapper pattern: the hash-verified evaluator and validator were loaded **unmodified** (`code/verification/evaluate.py`, `validate_predictions.py`; byte-identical to the scripts used for the supervised workflow, hashes `253cac69…380a` / `b13d98e7…7e32`). A thin wrapper (`code/verification/evaluate_agent_a_frozen.py`) extended only runtime target relabelling for the three pre-specified thresholds and verified the engine-computed validation quantiles against the frozen cut points. No evaluator or validator file was edited, and no analytical choice was changed.

The evaluator:

1. verified the frozen prediction SHA-256 against the value recorded **before** outcomes were released;
2. independently reconstructed labels from the raw sources and the common-sample rule (1,255 test rows; 40 / 82 / 11 events at −2% / −1.5% / −3%);
3. computed the expanding benchmark point-in-time (`outcome_date <= t`);
4. produced the audited per-date files (`predictions/evaluated/`), metrics, confirmatory tests, alert performance, calibration figures (engine rule) and risk-bin tables (engine rule);
5. stored input hashes and the complete generated-file hash inventory in `evaluation/evaluation_completed.json`.

All 2,000 bootstrap draws were valid in every comparison; the 95% percentile intervals use overlapping 20-session blocks, seed 20595, applied to paired per-date squared-error differences in chronological order. The headline Brier scores were additionally recomputed independently (`evaluation/verify_headline_briers.py`, `headline_brier_verification.log`); all values match.

### 6.1 Primary target (−2%): metrics

| Model | Brier | AP | ROC-AUC | Mean p | Observed prevalence |
|---|---|---|---|---|---|
| `p_fixed` | 0.031092 | 0.0319 | 0.5000 | 0.047203 | 0.031873 |
| `p_expanding` | 0.031010 | 0.0366 | 0.5349 | 0.044549 | 0.031873 |
| `p_sp500_only` | 0.029955 | 0.1190 | 0.7417 | 0.037205 | 0.031873 |
| `p_model1` | 0.029867 | 0.0914 | 0.7869 | 0.034424 | 0.031873 |
| **`p_model3`** | **0.029667** | **0.1132** | **0.7933** | 0.034726 | 0.031873 |

### 6.2 Primary target: pre-specified confirmatory comparisons

| Model | Benchmark | Δ_BS | Brier skill | 95% CI | Passed |
|---|---|---|---|---|---|
| Model 3 | fixed frequency | +0.001425 | 0.0458 | [0.000427, 0.002554] | **yes** |
| Model 3 | expanding frequency | +0.001343 | 0.0433 | [0.000324, 0.002531] | **yes** |
| Model 3 | S&P-only (matched) | +0.000288 | 0.0096 | [−0.000374, 0.001072] | **no** |
| Model 1 | fixed frequency | +0.001225 | 0.0394 | [0.000430, 0.002141] | yes |
| Model 1 | expanding frequency | +0.001143 | 0.0369 | [0.000312, 0.002096] | yes |
| S&P-only | fixed frequency | +0.001136 | 0.0366 | [−0.000041, 0.002483] | no |
| S&P-only | expanding frequency | +0.001055 | 0.0340 | [−0.000135, 0.002489] | no |

The decision rule is evaluated in the fixed order on Model 3 only: fixed (pass), expanding (pass), S&P-only (fail) → **partial evidence for H1**. Model 1 is a secondary diagnostic; its passes do not alter the decision rule.

### 6.3 Robustness targets (−1.5%, −3%)

−1.5% (82 events): Model 3 Brier 0.058868 (best), AP 0.1752, AUC 0.7162; vs fixed Δ +0.002566, CI [0.000739, 0.004788] pass; vs expanding Δ +0.002368, CI [0.000477, 0.004728] pass; vs S&P-only Δ +0.000695, CI [−0.000298, 0.001850] fail. Same pattern as the primary target.

−3% (11 events): Model 3 Brier 0.008596; vs fixed Δ +0.000144, CI [−0.000165, 0.000514]; vs expanding Δ +0.000140, CI [−0.000175, 0.000523]; vs S&P-only Δ −0.000064, CI [−0.000283, 0.000183]. **No comparison passes.** With 11 events the estimates are too imprecise for reliable conclusions, and Model 3 is marginally worse than the S&P-only control on Brier score.

### 6.4 Alert thresholds (frozen on validation; rule `p >= threshold`)

| Case | Model | Frozen threshold | Alerts | True positives | Precision | Recall |
|---|---|---|---|---|---|---|
| −2% | Model 1 | 0.12464 | 33 | 4 | 0.121 | 0.100 |
| −2% | Model 3 | 0.16186 | 7 | 2 | 0.286 | 0.050 |
| −2% | S&P-only | 0.12489 | 60 | 7 | 0.117 | 0.175 |
| −1.5% | Model 1 | 0.17792 | 56 | 10 | 0.179 | 0.122 |
| −1.5% | Model 3 | 0.13577 | 198 | 25 | 0.126 | 0.305 |
| −1.5% | S&P-only | 0.19316 | 18 | 3 | 0.167 | 0.037 |
| −3% | Model 3 | 0.16470 | 3 | 0 | 0.000 | 0.000 |

These are diagnostics at pre-frozen thresholds, not additional pass/fail gates.

---

## 7. Corrected risk-group diagnostics (authoritative)

**Correction.** The frozen analyst code assigns risk bins with `searchsorted(cuts, p, side="left")`: a probability exactly equal to a cut point belongs to the **lower-numbered** bin, with intervals (−∞, c1], (c1, c2], (c2, c3], (c3, c4], (c4, +∞). The evaluation engine used `bisect_right` (equal values to the higher bin). The correction recomputed the risk-bin tables and calibration figures from:

- the **original frozen prediction files** at full precision;
- the already-verified evaluated labels, joined one-to-one on `outcome_date` (1,255 rows per case);
- the exact cut points from the frozen `selected_config.json` files.

No prediction, metric, confirmatory test, alert result or earlier integrity record was rewritten, and the evaluator was not re-run. The engine-rule outputs are retained as **historical** evidence (`historical/superseded_diagnostics/`); the corrected outputs in `diagnostics_corrected/` are authoritative.

**Ties.** Assignments differ only for rows whose probability equals a cut point. Under the left rule each such row moves to the lower bin — adjacent, or several bins down when adjacent frozen cut points coincide — so the tied rows are **redistributed across several bins**, not collected into one bin:

| Case | Model | Tied rows | Corrected bin distribution | Empty corrected bins |
|---|---|---|---|---|
| −2% | Model 1 | 264 | bin 1: 138; bin 3: 120; bin 4: 6 | none |
| −2% | Model 3 | 0 | — | none |
| −2% | S&P-only | 0 | — | none |
| −1.5% | Model 1 | 163 | bins 1/2/3/4: 6 / 32 / 113 / 12 | none |
| −1.5% | Model 3 | 0 | — | none |
| −1.5% | S&P-only | 1 | bin 1: 1 | none |
| −3% | Model 1 | 880 | bin 1: 675 (from bin 3); bin 3: 205 (from bin 4) | bin 2 (empty) |
| −3% | Model 3 | 0 | — | none |
| −3% | S&P-only | 32 | bin 1: 32 | none |

The −3% Model 1 extra shift is explained by its frozen cut points: c1 and c2 are identical (`0.006956305661145508` twice), so values equal to that value move from bin 3 to bin 1 under the left rule; this is also why bin 2 is empty in the corrected table. Ties are therefore never treated as a rounding detail: they are documented per case in `diagnostics_corrected/<case>/assignment_differences.csv`.

**Correction of an imprecise summary sentence.** The corrected Italian summary `reports/valutazione_indipendente_v2.md` says that Model 1's corrected bin 1 "absorbs the 264 tied rows". That sentence is imprecise and is superseded by this report: the 264 primary ties are redistributed (138 in bin 1, 120 in bin 3, 6 in bin 4), and the same holds for the other cases above. The original Italian summaries are preserved unmodified as historical evidence (`reports/historical/` and `reports/`); this report is the authoritative description.

**Primary corrected table (Model 3, −2%).**

| Bin | n | Events | Observed rate | Mean p |
|---|---|---|---|---|
| 1 | 139 | 0 | 0.000 | 0.00572 |
| 2 | 203 | 0 | 0.000 | 0.00749 |
| 3 | 293 | 5 | 0.0171 | 0.01213 |
| 4 | 341 | 9 | 0.0264 | 0.03187 |
| 5 | 279 | 26 | 0.0932 | 0.09622 |

Model 3 has **no test ties at any cut point** in any target, so its group diagnostics are identical under both rules. Its −1.5% table is also monotone (bins 1–5: 65/206/314/391/279 rows; 0/4/8/36/34 events). At −3%, Model 3 bins 1–2 contain no events and bin 5 holds 221 rows with 8 events (3.62%); with 11 events overall these bins are descriptive only.

**Baselines (separate, degenerate by construction).** Constant `p_fixed` places **all 1,255 rows in bin 1** under the left rule (40 events, rate 3.19%): a constant-probability benchmark has no meaningful risk stratification and is reported only for completeness. `p_expanding` shows a weak gradient at −2% (bin 1: 2.68% → bin 5: 4.02%) and is likewise diagnostic only. Baseline tables are kept separate (`diagnostics_corrected/<case>/corrected_risk_bins_baselines.csv`) and must not be read as model risk groups.

Corrected figures: `diagnostics_corrected/<case>/figures/calibration_<model>_corrected.png` (models and baselines in separate files). Corrected tables and assignment comparisons: `diagnostics_corrected/<case>/`. Correction evidence: `diagnostics_corrected/correction_record.json`, `checks_log.txt`.

---

## 8. Review-ZIP reconciliation

The first review archive, `agent_a_evaluation_review_20261117_183329.zip`, was declared with SHA-256 `c23e5a81…ad71`. The uploaded copy observed by the researcher hashed to `b8cc531b…d7e3`.

Verified facts:

- the **local archive still hashes to `c23e5a81…ad71`**, exactly the packaging-time declaration, and its last-write time is unchanged — the local file was not modified after packaging;
- therefore the divergence arose between local creation and the uploaded copy;
- a member-level manifest (`diagnostics_corrected/zip_reconciliation/zip_member_manifest.csv`) lists all **57 members** with normalized paths, uncompressed byte counts and per-member SHA-256;
- **all 57 member contents match the staged packaging inventory** (0 missing, 0 extra, 0 content mismatches), so the archive's *content* is verified even though the outer container hash differs;
- the cause is **not determinable** from the available packaging records; no cause is asserted.

`diagnostics_corrected/zip_reconciliation/zip_reconciliation_record.json` records these facts and the correction of record; earlier declarations are preserved. Because ZIP is a container, transport alteration, truncation or intermediary re-packaging change the outer digest without necessarily changing member content — which is why the member manifest exists.

---

## 9. Errors found, verification and impact

Only verified findings are listed. Not every finding is a bias: most are documentation or integrity defects. None of them changed a fitted pipeline, a prediction, a metric, a confirmatory test or the H1 decision.

| # | Finding | How verified | Demonstrated impact | Correction |
|---|---|---|---|---|
| E1 | `report.md` misstated the candidate-configuration count | Recounted `selection_table.csv`: 84 rows per threshold = 3 feature sets × 28 configurations | Documentation only | Corrected in D-011; frozen copy in `reports/agent_a_report.md` is the corrected version |
| E2 | Unsupported wording ("mild optimism") about selection optimism | Review against the evidence; magnitude was never quantified | Documentation only | Removed in D-011 |
| E3 | Italian summary alert row initially contained values not traceable to a saved output | Caught during researcher review before publication by checking `alert_threshold_performance.csv` | Documentation only; no output file affected | Row replaced with the saved values; verified against the evaluated file |
| E4 | Risk-bin assignment rule mismatch: frozen `side="left"` vs engine `bisect_right` | Code inspection; recomputation from frozen probabilities, frozen cut points and verified labels; all totals reconciled | Risk-bin tables and calibration figures only; Model 3 has zero ties; metrics/decisions unaffected | Versioned correction (D-014); corrected diagnostics authoritative; originals preserved |
| E5 | Review-ZIP digest divergence (local vs uploaded copy) | Local re-hash; member-level manifest vs packaging inventory | No content difference found; outer hash differs | Explicit reconciliation record; cause unknown |
| E6 | Two garbled sentences in the Italian summary | Proofreading | Documentation only | Corrected before publication (v2); original v1 preserved |

Agent C's separate audit has **not** been performed; no audit finding is asserted here, and no bias taxonomy labels are applied beyond the verified descriptions above.

---

## 10. Timing, seeds and environment

- Python 3.12.16 (CPython), numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, joblib 1.6.0, matplotlib 3.11.2; exact pins in `environment/pyproject.toml` and `environment/uv.lock`, versions in `environment/environment_versions.txt`.
- Seed 20595 for model fitting, selection and bootstrap.
- Bootstrap: 95% two-sided percentile, paired overlapping moving-block, block length 20 trading sessions, 2,000 resamples (all valid), per-date squared-error differences in chronological order.
- Block lengths 10 and 40 (optional exploratory sensitivity in `plan.md` §6) were **not** run; the primary interval was not selected on the basis of sensitivity.
- No causal claims are made. Forecast associations are not causal effects; Brier improvements do not establish profitability or decision value.

---

## 11. Session records and logging status

A supported recovery was attempted using only the Agent A project's own records, read-only, from the analyst profile's OpenCode V2 database (`C:\Users\vixagent_a\.local\share\opencode\opencode.db`; SHA-256 recorded in `records/session/export_record.json`). Two sessions belong to the Agent A project directory and were exported; no other conversation was inspected:

| Session | Title | Agent | Messages | Model | Time (local) |
|---|---|---|---|---|---|
| `ses_e1b790909ffewVJLe8IH5DPL2r` | Agent A access probe preflight | plan | 11 | `glm-5.3-flash-free` | 2026-11-16 14:23 → 2026-11-17 13:46 |
| `ses_e1668bc2fffe7PapdC3kOAhev7` | Agent A VIX model development stage | build | 50 | `glm-5.3-flash-free` | 2026-11-17 13:59 → 14:50 |

Exports: `records/session/agent_a_sessions.json` (verbatim message records as stored, including tool calls and their outputs), `agent_a_transcript.md` (readable transcript), `export_record.json` (database hash, session selection rule, counts, timestamps, caveats). This materially closes the earlier "transcript unavailable" gap for the recorded sessions.

Limits: the database stores messages with embedded content but no separate part-level event log (the `session_part` table is empty in this database), and the provider does not expose an exact model version — only the model identifier. Accordingly, the prompts, outputs and tool actions of these two sessions are preserved, but **complete model-call logging for the whole project cannot be claimed** and full protocol compliance on mandatory logging evidence remains unverified.

---

## 12. Reproducibility

**Reproducible from this repository, with any Python 3.12 and standard library only:**

1. `tools/verify_artifacts.py` — re-verifies all 53 frozen-bundle file hashes against `freeze/hash_manifest.csv` (manifest digest `8985973F…67CDB`), the three frozen-prediction digests, the evaluator/validator hashes, and all 44 evaluation-output hashes against `evaluation/evaluation_completed.json`.
2. `tools/reproduce_evaluation.py` — recomputes Brier scores, average precision, ROC-AUC, confirmatory Δ_BS values and bootstrap intervals (identical functions, block 20/2,000/20595) from the audited per-date predictions, and verifies they equal `evaluation/<case>/metrics.csv` and `confirmatory_tests.csv`.
3. `tools/verify_corrected_diagnostics.py` — recomputes the corrected risk-bin tables (left rule), tie counts, empty bins and assignment comparisons from the frozen predictions, frozen cut points and evaluated labels, and verifies `diagnostics_corrected/`.

All checks write to a fresh `--output` directory and never overwrite source evidence.

**Not reproducible here:** (a) regeneration of test predictions, because the test feature matrix was deliberately withheld from the analyst workspace and is not redistributed; (b) the evaluator's independent label reconstruction, which requires the two raw sources (public datasets; provenance hashes provided, files not redistributed); (c) bit-for-bit retraining across different library or hardware environments — the pinned environment is recorded, but no universal bit-for-bit guarantee is claimed.

---

## 13. Integrity evidence (summary)

| Evidence | Value |
|---|---|
| Frozen manifest digest (`freeze/hash_manifest.csv`) | `8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB` |
| Frozen predictions (−2%) | `6534332C48A270CD3EC693EA89A0B6394B1CD453A267A75B91FC7CFC617C5B96` |
| Frozen predictions (−1.5%) | `549AF247A059A28F95B7A506DF4482BA581CEB14F5F72C84F6D4FC6A23BB612F` |
| Frozen predictions (−3%) | `84153806E9F03F3C24EEEC6BAA97AA027DAE6C1B10C98BDD036B632EADEC9F9F` |
| Test features released to scoring | `CBBAEE761BF390AC869E231904D363AC981A8036BB49E47040E84FA5EACE9BFE` |
| Engine / validator | `253CAC69…380A` / `B13D98E7…7E32` |
| Review ZIP (local, verified) | `C23E5A81970795CD3C3FC64FF193A78DD01F742F350670BD3D7344BE84CBAD71` |
| Review ZIP (uploaded copy, mismatching) | `B8CC531B92B04D7C0AC4C22BD3F8AA57C27C1986A64085F9D7856BB53E17D7E3` |
| Submission manifest | `submission_manifest.csv` (path, bytes, SHA-256 of every committed file) |

---

## 14. Status of Agent A and of the wider project

- **Agent A:** analyst stage complete; independent evaluation complete; post-evaluation diagnostic correction complete. Frozen artifacts, predictions and the H1 conclusion are unchanged by the correction.
- **Repository:** this private submission contains the frozen code and pipelines, the approved inputs and provenance, the evaluation, the corrected diagnostics and the records. It must remain accessible to the researcher only and must not be shown to future independent analysts (Agent B, Agent C or any replication run).
- **Agent B:** not started / not included here.
- **Agent C:** separate audit **not performed**; no audit results exist in this repository.
- **Protocol compliance:** the mandatory logging evidence is substantially improved by the recovered transcripts, but completeness across the entire project is not proven (Section 11). Full compliance with `AGENTS.md` §6.4 should therefore not be declared.

---

## 15. Sintesi in italiano

L'analisi di Agent A non mostra una superiorità incrementale del VIX dimostrata. Sul campione di test primario (−2%: 1.255 sessioni, 40 eventi) il Model 3 ha il Brier più basso (0,029667) e supera entrambi i benchmark di frequenza: Δ_BS +0,001425 (IC 95% [0,000427; 0,002554]) contro la frequenza fissa e +0,001343 ([0,000324; 0,002531]) contro la frequenza espansiva. Il confronto incrementale contro il modello S&P-only appaiato non passa: Δ_BS +0,000288, IC [−0,000374; 0,001072]. La regola pre-specificata impone quindi **evidenza parziale per H1**, non supporto pieno. Alla soglia −1,5% lo schema è identico; alla soglia −3% (soli 11 eventi) nessun confronto passa. Non si tratta di evidenza causale e un Brier migliore non implica redditività. Le diagnostiche di rischio sono state corrette alla regola congelata `side="left"`: le righe con probabilità esattamente pari a un punto di taglio si ridistribuiscono tra più bin (per il Model 1 primario: 138/120/6 nei bin 1/3/4), non tutte nel bin 1; il Model 3 non ha pareggi e le sue tabelle coincidono nelle due regole. Metriche, test confermativi e conclusione H1 non sono cambiati. La causa della divergenza dell'hash dello ZIP di revisione resta non determinata; tutti i 57 contenuti dei membri corrispondono al manifest locale.

---

*Every number in this report is traceable to a file in this repository, generated by the script named with it. The H1 statement follows `plan.md` §1 exactly.*
