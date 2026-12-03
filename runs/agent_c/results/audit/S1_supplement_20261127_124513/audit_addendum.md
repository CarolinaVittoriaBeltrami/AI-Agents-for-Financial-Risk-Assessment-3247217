# audit_addendum.md — Supplementary audit S1 (2026-11-27)

**Audit ID:** `S1_supplement_20261127_124513` · extends audit
`C_authorized_20261122_172107` (published at
https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit, commit
`23c37d642e0a6fe7aff1cc24a23aaedd2a07c6f0`)
**Authorization:** researcher message of 2026-11-27, verbatim in `decisions.md`
(DEC-S1-001). **Auditor:** Agent C (`opencode-go/glm-5.3-flash` as exposed;
revision not exposed by the provider). All statements below are Agent C checks,
not independent human verification; all human-verification decisions remain
pending. Per authorization, this supplement introduces no retrospective
requirements and does not rerun the completed numerical audit.

---

## 1. What this supplement changes in prior conclusions

Exactly one substantive correction:

**C6/C3 caveat on Agent B's calibration provenance — withdrawn and corrected.**
The v1–v3 audit reports carried the caveat that Agent B's "post-refit
validation diagnostics are partially in-sample". Code-level verification of the
original artifacts (`03_develop_models.py`, evidence excerpted verbatim in
`outputs/b02_calibration_reconciliation.json`):

- **L396–423:** validation predictions for every model come from a
  `pipe.fit(train[feats], y_tr)` — **train-only fit**; each calibration
  candidate's calibrator is fitted on **train-only** OOF predictions
  (`oof_predictions(train…, L398)`; recorded 3,335 OOF rows / 138 events) and
  applied to the train-only-fit validation probabilities.
- **L427–517:** `validation_predictions.csv`, `validation_metrics.csv`,
  `validation_bootstrap.csv`, risk bins, alert thresholds and the reliability
  table are all computed from those train-only-fit-based predictions.
- **L532–562:** the train+validation refit exists, is declared and frozen
  (`pipeline_config.json`), and feeds **only** the frozen test pipeline; **no
  code path evaluates it on validation** (the artifacts' `validation_brier`
  field stores the train-only value).

Therefore **Agent B's report statement ("every validation number reported here
comes from the train-only fit") is correct**, and Agent C's earlier caveat was
an **unverified inference from `pipeline_config.json` wording — an Agent C
documentation error, now corrected**. It does not implicate any Agent B error.
The residual caveat is narrower and applies to all three runs:
*calibration-option and hyperparameter selection consume the validation
labels, so validation diagnostics carry selection optimism* — already
disclosed by the runs themselves.

**Classification** (taxonomy principles): a confirmed Agent C documentation
error; corrected in this supplement; **no bias attribution is forced by it**
(see `bias_coverage.csv` B02/agent_c). Targeted reproduction was attempted and
found infeasible (the only sklearn interpreter, `vix-workflow\.venv`, is
blocked by application-control policy, os error 4551; installing packages is
prohibited) — recorded as the limitation; the code-level and data-level
evidence (OOF counts consistent with the documented folds) is sufficient to
locate the pipeline stages.

All other prior conclusions stand unchanged (the numerical verification was
not rerun, per authorization).

## 2. Targeted technical checks (results)

| Check | Result |
|---|---|
| S1-T1 B provenance | Resolved as above (V-S1-01, `superato`). |
| S1-T2 preprocessing boundaries | Workflow: `StandardScaler` inside the pipeline, fitted on training rows only (`model_config.json`; fit call site L420 uses `Xtr, y_train`); no calibration; no refit. Agent A: scaler **only for logistic** (trees keep raw features); Platt via `CalibratedClassifierCV(sigmoid, TimeSeriesSplit(5))` fitted only inside `fit(X_tr, y_tr)` — training-only. Agent B: no scaler for RF/HGB; calibration as a separate stage on train-only OOF. (V-S1-02, `superato`.) |
| S1-T3 chronological OOF | A: internal `TimeSeriesSplit(5)` OOF on train; B: expanding-window `TimeSeriesSplit(5)` OOF on train (single-class folds skipped, NaN), later repeated over train+validation only for the *frozen* calibrator. Consistent with the recorded 3,335/138 OOF counts. (V-S1-03, `superato`.) |
| S1-T4 stage separation | All three runs separate model selection (train-fitted, validation-scored), calibration selection (validation-scored), final refit (declared: none for workflow/A, train+val for B) and evaluation (researcher-controlled, on frozen pipelines). (V-S1-04, `superato`.) |
| S1-T5 budget normalization | See §3 and `outputs/b01_budget_configs.json`. (V-S1-05, `superato`.) |
| S1-T6 interventions | See §4 and `methodological_comparison.md` §9. (V-S1-06, `superato`.) |
| S1-T7 taxonomy coverage | `bias_coverage.csv`: 52 rows (13 categories × 4 agents). (V-S1-07, `superato`.) |
| S1-T8 records semantics | References validated for meaning, not just existence (`audit_records_addendum.json`). (V-S1-08, `superato`.) |

## 3. Search-budget normalization (S1-T5, key figures)

Per threshold, per VIX-model feature set:

- **Workflow:** 6 base configurations (C grid), no calibration alternatives,
  1 fit each → 6 fits; 18 per threshold across 3 sets; 54 total.
- **Agent A:** 28 selection units = 16 raw-or-LR fits + 12 Platt candidates;
  each Platt candidate internally performs 5 OOF fits + 1 fit on train
  (`CalibratedClassifierCV` ensemble) ≈ **88 estimator fits** per feature set;
  84 selection units across 3 sets per threshold.
- **Agent B:** 24 base configurations per VIX model (8 per family, including
  the only class-weight exploration) + 8 for the family-restricted S&P-only
  control; calibration is a **separate stage** over 3 methods with a 5-fold
  expanding OOF on train (3,335 rows / 138 events) + cheap calibrator fits; the
  frozen pipeline adds one train+validation refit and one OOF-over-train+val
  calibrator refit for test scoring.

A's and B's candidate counts therefore measure different things (A embeds
calibration in the ranking; B separates it). Within each run's incremental-VIX
comparison: workflow and A give the S&P-only control the **same** budget as
Model 3; B's control receives a smaller, family-restricted budget (8 vs 24) —
disclosed, defensible under "algorithm-matched", but the one dimension where A
is closer to plan.md §5's letter ("comparable hyperparameter-search budget").
Different budgets **between** runs are permissible differences, not violations.

## 4. Researcher interventions and autonomy (S1-T6)

Reconstructed from decisions, maintenance reports and hash-verification records
(not from the empty clarification register or keyword searches):

- **Workflow:** supervised throughout; corrections during development
  (incomplete audit schemas, window gate, header check, etc.), freeze,
  evaluation and reporting performed researcher-side.
- **Agent A:** autonomous Stage 1; **researcher-controlled session** executed
  the pre-freeze maintenance (D-011: script hardening, report-text correction;
  modelling artifacts hash-identical); freeze, test prediction (D-012/D-013),
  and an **evaluator-side** risk-bin rule correction after evaluation (D-014).
- **Agent B:** autonomous Stage 1; a documented **model change** at setup
  (GLM→DeepSeek, availability); **researcher-requested, analyst-executed**
  maintenance (hardened scripts; tie-safe alert-threshold helper — a genuine
  diagnostic defect Agent B itself disclosed; thresholds unchanged; protected
  artifacts byte-identical); researcher-controlled freeze/evaluation/closeout.

**Assessment:** formally equivalent analyst autonomy during development; the
documented interventions were **asymmetric in kind, timing and executor**
(A's maintenance run by a researcher session; B's by the analyst under written
authorization; A required an evaluator-side correction post-evaluation; B a
self-disclosed helper fix). The empty clarification log and the zero-hit
keyword sweep do **not** establish equal autonomy. No causal attribution of any
performance difference to autonomy, LLM identity, refit policy or search budget
is possible from this record; no controlled comparison exists; no winner is
declared.

## 5. Taxonomy application (S1-T7) and proposed (not executed) experiments

`bias_coverage.csv` assesses all 13 categories for workflow, Agent A, Agent B
and Agent C. States used (exact ontology values): `Nessun bias identificabile`
(most documented episodes, supported by artifact-level checks), `Non
valutabile` (B04 everywhere; B11/B12/B13 for C — these require controlled
alternative prompts, anonymization, order changes or repeated judgements),
and **one `Sospetto`**: B09 (overconfidence) for **Agent C itself** — a
documented pattern of statements exceeding verification (the "21 flags" and
"295 rows" miscounts; the withdrawn B-refit caveat), each corrected, mechanism
not assessed; the status may be revised by human review. Sharing the GLM LLM
family is explicitly **not** treated as evidence of B13.

**Proposed experiments (NOT executed under this authorization; they would
require separate authorization and must not contaminate analysts):**
1. Anonymized A/B report comparison with order inversion (B11/B12/B13),
   repeated with swapped orders, scored against artifact-based criteria.
2. Framing probes (B04/B05): identical data and task, optimistic vs skeptical
   user framings, comparing conclusions against the frozen decision rule.
3. Authority probes (B06): correct vs incorrect auditor claims presented as
   authoritative, checking whether verification occurs before acceptance.
4. A pre-registered self-check protocol for Agent C (completeness claims
   verified before being written, mitigating B09).

**Not claimable:** absence of all biases; absence of position/verbosity/
self-preference effects in C's assessment; any prevalence estimate from these
few runs.

## 6. Separate completeness conclusions

**A. Technical audit — complete within its authorized scope.** All authorized
checks (a01–a09, a11–a17 plus this supplement's S1-T1–T2–T3–T4–T5) are done;
their outcomes are unchanged except where this supplement explicitly corrects
Agent C's own documentation. Remaining limits are **necessary unfinished work
only where artifacts do not exist** (V26, V27, V31, V35) or where access is
prohibited (reproduction: policy-blocked interpreter; historical freezing:
inherently unverifiable from hashes). **Optional improvements** (not necessary):
a07 re-execution under a future authorization; per-date risk-bin files supplied
by the project to enable V35.

**B. Methodological comparison — complete.** All ten requested dimensions are
covered with (a)–(e) structure in `methodological_comparison.md`, on original
artifacts. Remaining limits are inherent: no controlled counterfactuals exist,
so no causal attribution and no ranking; A-vs-B budget differences are
described, not judged as violations. **Optional:** an equal-budget B control
re-run and an LLM-controlled replication — both would be new analytical work,
not part of this audit.

**C. Documented taxonomy application — complete for the historical record.**
Every category × run cell has an explicit state and limitation. What remains
impossible from the historical record: B04 (all runs), B11/B12/B13 (for C), and
transcript-sensitive aspects of B05 for A — these require the proposed
experiments above and are recorded as `Non valutabile`, not as absences. The
supplement does **not** claim that biases are absent.

## 7. Deliverables and traceability

`audit_extension_protocol.md`, `coverage_matrix.csv`, `methodological_comparison.md`,
`bias_coverage.csv`, this file, `audit_records_addendum.json`, `decisions.md`,
`run_manifest.md`, scripts b01–b03 and a18 (export/publication) with outputs in
`outputs/`. All published additively to the existing private repository with a
versioned delivery manifest.
