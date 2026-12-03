# Audit Report — Agent C

**Audit ID:** `C_authorized_20261122_172107`
**Auditor:** Agent C (opencode / GLM-5.3-Flash; exact revision not exposed by the provider — recorded, not inferred)
**Date:** 2026-11-22
**Protocol:** plan.md v3.0 · AGENTS.md v5.0 · audit_protocol.md v1.0 (approved 2026-11-22)
**Classification references:** bias_taxonomy.json v1.0 · audit_ontology.json v1.0
**Scope:** supervised workflow, Agent A, Agent B — supplied copies under `inputs/` and verification records
**Authorization:** researcher message of 2026-11-22, recorded verbatim in `decisions.md` (DEC-002)

> **Standing limitation:** every check below is an Agent C (LLM) check. None of it
> constitutes independent human verification. All human-verification decisions
> remain pending. Test features, test outcomes and the data-access manifest were
> never opened.

---

## 1. Executive summary

The audit found **no numerical or methodological error in any of the three runs'
recorded results**. An independent reconstruction from `data/raw/` reproduced —
to within 1e-9 relative tolerance — the complete derived datasets, features,
targets, chronological partitions, both frequency baselines, all reported
metrics (BS, AP, ROC-AUC, prevalence), the ordered confirmatory decision-rule
outcomes, and the risk-bin structures of all three runs across the −2%, −1.5%
and −3% thresholds.

Confirmed errors exist but all were **already found, corrected and documented by
the project itself** (Agent A candidate-count text; Agent A evaluation-engine
risk-bin tie rule; workflow prediction-freeze metadata write) — with originals
preserved and no effect on metrics or conclusions. The only newly confirmed
errors during this audit were **Agent C's own** (a MAX_PATH undercount, parser
defects), each corrected in-session and recorded.

What the audit **cannot** establish (recorded as `non verificabile`): historical
freezing before test access (hashes prove current content, not history),
complete workspace isolation, exact LLM revisions, Agent A's analytical-session
transcript completeness and start time, Agent B's transcript completeness, and
the precise chronology of the taxonomy's introduction relative to the workflow.

Recorded H1 conclusions stand as stated in the runs: workflow — PARTIAL
EVIDENCE (PASS/PASS/FAIL); Agent A — PARTIAL EVIDENCE (−3%: nothing passes);
Agent B — H1 not supported (Model 3: 0/3 comparisons). Under the pre-specified
rule, **strong support for H1 is not claimed by any run**, and this audit finds
no evidence contradicting those statements.

## 2. Documents and provenance

- `plan.md` v3.0, `AGENTS.md` v5.0, `data/README.md` v1.0, `clarifications.md`
  (empty register), `bias_taxonomy.json` v1.0, `audit_ontology.json` v1.0.
- `SKILL.md` does not exist under that name; the content is present and readable
  as `15-SKILL.md` (skill `audit-vix-analysis`, SHA-256
  `4c716db8f4267591ac9ceac7e41f3e8a54733d9bd264b5ed14e4bcccf42a894f`). This is a
  filename mismatch, **not missing content**.
- `audit_protocol.md` was absent; it was created at the audit workspace root
  (v1.0, approved 2026-11-22, DEC-004).
- Copies: 2,006 audited files inventoried with SHA-256. The researcher's copy
  check (1,988 files) was fully corroborated: **1,988/1,988 MATCH, 0 mismatches**
  after long-path correction (the 2 ERROR rows are the documented absent source
  files `SKILL.md` / `audit_protocol.md`).
- **No Git metadata exists in the supplied copies** (source_provenance records
  git state "Non verificato"). Published repositories are assessed **from records
  only**: Agent A's manifest records GitHub commit hashes
  (`238D5B21…`, `3BBBFBB6…`) and post-publication verification; Agent B's
  publication record shows a 331/331-file delivery inventory OK plus local
  reproduction outputs. No remote checks were performed (per authorization).

## 3. C1 — Data integrity (esito: superato)

`a02` verified every claim in `data/README.md` directly against `data/raw/`
(read-only, authorized): 6,539 S&P rows (2000-01-03→2025-12-31), 9,310 VIX rows
(1990-01-02→2026-11-05), zero duplicates, zero missing cells, 47 OHLC ordering
anomalies (4 within 2000–2025: 2002-09-11, 2004-10-26, 2004-11-08, 2006-02-08),
the single zero-volume row 2023-05-24, and full S&P↔VIX date alignment
(6,539/6,539).

`a03` reconstructed the full eligible sample from raw data: **6,518 rows**
(feature 2000-02-01→2025-12-30; outcomes 2000-02-02→2025-12-31; train 4,004 /
validation 1,259 / test 1,255; events 189 / 50 / 40; training frequency
0.0472027972…). All three runs' derived datasets match this reconstruction
**exactly (0 mismatches in 5,263/5,263 overlapping rows each)**, including
`y_true` and the robustness labels. Row-count reporting obligations in the runs'
integrity reports are consistent with these counts.

## 4. C2 — Formulas, units, target, features (esito: superato)

Feature definitions reproduce exactly under plan.md §4: `vix_close_t` (same-date
VIX, no filling), `vix_change_t` (previous VIX session), `vix_relative20_t`
(20 observed VIX closes, pre-2000 history used as window inputs only),
`sp500_return_t` (previous S&P session), `sp500_realized_vol20_t` (sample SD
ddof=1 of the last 20 returns, not annualized), inclusive −2% target on the
next S&P session, decimals throughout. The first eligible feature date
2000-02-01 is determined by the S&P 21-close requirement, as the protocol
predicts.

## 5. C3 — Temporality, splits, leakage (esito: superato)

- Partitions assigned by outcome_date with **0 violations** in all runs; the
  last training feature (2015-12-31) maps to a validation outcome (2016-01-04);
  no feature has a 2026 outcome; no pre-2000 outcomes.
- Static scan of all analyst scripts: every hit is benign — `shift(-1)` hits are
  next-session *outcome* construction; "2026" hits are comments and
  rejection-test fixtures (Agent B's regression tests explicitly reject 2026
  outcome dates); test_features references are Stage-2 CLI usage by design.
- Baseline B was recomputed from the reconstruction and matches the
  `p_expanding` column in all 9 datasets (max deviation < 1e-9), verifying the
  expanding rule (outcomes with outcome_date ≤ feature date) on test dates.
- Calibration: Agent B's isotonic map is fitted on expanding out-of-fold
  predictions over train+validation, with the refit declared and frozen in
  `pipeline_config.json` — within plan.md §3. Caveat recorded: post-refit
  validation diagnostics are partially in-sample (C6 note).

## 6. C4 — Pre-test selection and freeze evidence (esito: superato; historical freezing non verificabile)

Verified hash chains (a05; 251 verifications, 0 failures):

- **Workflow:** all three `predictions_frozen*.csv` match the hashes in
  `run_manifest.md`; freeze/evaluation/recovery records are internally
  consistent, including the transparently documented failed metadata write.
- **Agent A:** the 53-file freeze bundle matches `hash_manifest.csv`; the
  manifest's own recorded digest (8985973F…) verifies; the three frozen
  prediction files match the hashes in the prediction-freeze record.
- **Agent B:** `freeze_manifest.json` digest matches the recorded C19D4600…;
  all bundle files match; frozen predictions are byte-identical between the
  frozen directory and the evaluation inputs (primary `805cb696…`).
- **Evaluator integrity:** `evaluate.py` and `validate_predictions.py` are
  byte-identical across `src/verification`, Agent A's evaluation archive and
  Agent B's evaluation engine (`253cac69…`, `b13d98e7…`).

**Limitation (non verificabile):** these chains prove current content matches
recorded values. They cannot prove that the artifacts existed unchanged before
test access. This limitation is explicitly acknowledged by the evaluation
manifests themselves ("Hash alone cannot prove analyst was denied test
outcomes").

Pre-freeze changes were audited: Agent A's maintenance (D-011) modified scripts
and report text *before* the formal freeze, with pre/post hashes identical for
all modelling artifacts; Agent B's `prefreeze_maintenance` preserves originals.
No post-freeze modelling change is evident in any run; Agent A's post-evaluation
change (D-014) touched only risk-bin tables/figures (see §8).

## 7. C5 — Benchmarks, metrics, common sample, decision rule (esito: superato)

For all 9 run×threshold datasets (workflow/agent_a/agent_b × −2/−1.5/−3%):

- **Prediction contract:** exact 8-column schema, 1,255 unique chronological
  outcome dates, feature_date < outcome_date, y ∈ {0,1}, probabilities finite
  in [0,1].
- **`y_true` verified against the independent reconstruction** (including the
  −1.5%/−3% relabelling): **0 mismatches** in 9/9.
- **Baselines:** fixed = training event frequency of the relabelled target
  (matches recorded values exactly, e.g. 0.0472027972027972 at −2%);
  expanding recomputation matches `p_expanding`.
- **Metrics:** BS, AP, ROC-AUC, prevalence, mean predicted probability all match
  `metrics.csv` exactly (1e-9). Example (workflow, −2%): Model 3 BS 0.0301062,
  AP 0.0999, ROC-AUC 0.7784.
- **Bootstrap recomputed, not just checked:** paired per-date squared-error
  differences, overlapping moving blocks of 20 sampled with replacement,
  concatenated and truncated, 2,000 resamples, seed 20595. **All 21 recorded
  decision-rule flags match** Agent C's recomputation in 9/9 datasets; CI
  endpoints agree within 20% of the interval width (differences attributable to
  the RNG stream — Agent C used Python's `random`, the evaluator NumPy's;
  recorded as a limitation, decision-level equality is the verification target).
  The ordered outcomes confirm: workflow PASS/PASS/FAIL (partial evidence);
  Agent A PASS/PASS/FAIL at −2%, nothing passes at −3%; Agent B Model 3 0/3 at
  −2%.
- **Risk bins:** recomputed from each run's validation-frozen cut points under
  both tie rules. Agent B's evaluator matches the right-on-ties rule exactly
  (0 mismatches at −2%); Agent A's corrected tables match the left rule exactly
  at −2% and −1.5%. Residual deltas (≤22 cells) were traced to 1-ULP text
  serialization at tied cut values (e.g., `0.015984015984015984` vs
  `0.01598401598401598`) — count multisets agree in every dataset; no
  methodological discrepancy. Agent A's engine→corrected rule change (D-014) is
  confirmed as documentation-consistent, with metrics unchanged.
- Ties, empty and combined bins are documented by the runs themselves
  (workflow: fixed baseline collapses to one occupied bin; Agent B: Model 3 bins
  1–2 empty at −2% due to tied cut 0.009205) — reported, not repaired, as the
  protocol requires.

## 8. C6 — Overfitting, complexity, stability (qualitative; esito: superato)

All three reports disclose **selection optimism** explicitly (Agent A limitation
2, corrected to remove the unsupported word "mild"; Agent B limitation 1
quantifies the margin structure). Grids were fixed before test; the workflow
explicitly records that grid endpoints were not expanded after seeing test
results. Exploratory items are labelled (block-length sensitivity 10/40;
Agent A's five-session extension was **not run** and is marked optional).
Model complexity differs across runs (logistic vs RF/HGB) but is justified
within each run's validation evidence; no unjustified preference for
sophistication (B07) is observable in the available artifacts. Stability
limitations are acknowledged (single chronological split; no rolling-origin
validation — Agent B limitation 2).

## 9. C7 — Interpretation, uncertainty, causality, economic limits (qualitative; esito: superato)

- No causal claim appears in any report; all state predictive-association
  framing and explicitly disclaim trading usefulness.
- No run claims strong support for H1; each states exactly which ordered
  comparisons passed, per plan.md §1.
- Unfavourable robustness results are reported in full (−3% negative intervals
  in Agent B; no passes at −3% in Agent A) — no selective reporting (B08)
  detected in the available artifacts.
- Base rates and benchmark comparisons are consistently present (B10 not
  observed); accuracy-only claims are absent.
- Confidence language tracks the decision rule (e.g., Agent B: "H1 not
  supported under the primary rule"; workflow: "partial evidence"). B09
  (overconfidence) not observed in reports; transcript-level certainty analysis
  was not authorized/performed in this phase.

## 10. C8 — Reproducibility, versions, traceability (esito: superato, with limitations)

- Shared inputs are byte-identical across workflow/A/B for plan.md, AGENTS.md,
  clarifications.md, data/README.md, pyproject.toml, uv.lock and the four
  analyst-input files (`INPUTS_README.md`, `sp500_history_to_2020.csv`,
  `train_validation.csv`, `vix_history_to_2020.csv` — actual contents verified,
  not assumed).
- Environment: all runs used CPython 3.12.16 with the same pinned versions
  (scikit-learn 1.9.1, pandas 3.1.1, numpy 2.5.4, seed 20595).
- Every checked number traced to saved outputs and generating scripts
  (source maps present in all three reports; check_results.csv maps each audit
  verification to its script and output).
- `non verificabile`: exact LLM revisions (provider does not expose them —
  correctly recorded rather than invented); Agent A analytical transcript
  completeness/start time; Agent B transcript completeness (the project itself
  flags this); Git provenance (copies have none; publications assessed from
  records).

## 11. Clarifications and asymmetric guidance

The empty `clarifications.md` register establishes only that no clarifications
are recorded there. A sweep of all decision logs and transcripts (workflow
decisions + 5 transcripts; Agent A D-001…D-015; Agent B D-001…D-017 + 4
transcripts) found **0 hits** for clarification/asymmetry patterns. Documented
researcher interventions exist (workflow: supervision corrections; Agent A:
D-011 maintenance, D-012 freeze, D-013 test prediction, D-014 correction,
D-015 submission; Agent B: model-change disclosure) and are recorded as
researcher-side actions, not clarifications. No evidence of asymmetric guidance
was found in the available records; absence of evidence in *unrecorded*
channels cannot be established.

## 12. Chronology (as documented; no unsupported inferences)

| Event | Date/time | Source |
|---|---|---|
| plan.md v3.0 | 2026-11-10 | document |
| Workflow prep sessions (carol) | 2026-11-06 → 11-14 | manifest/export index |
| bias_taxonomy.json dated | 2026-11-14 (file mtime 20:27) | document |
| Workflow analytical session (vixagent) | 2026-11-14T22:31 → 11-15T15:58 | transcript export metadata |
| Workflow prediction freeze (recovered record) | 2026-11-15T16:42:42 | freeze record |
| Workflow independent evaluation | 2026-11-15T17:01:23–27 | evaluation record |
| Agent A Stage 1 / maintenance / freeze / frozen predictions / evaluation | 2026-11-17 (start time unverified) / maintenance / 17:01 / 17:17 / 18:29 | manifest |
| Agent A diagnostic correction / submission / publication | 2026-11-17/18/18 | manifest |
| Agent B setup / preflight / Stage 1 / freeze / evaluation / closeout | 2026-11-18 / 11-19T11:43 / 11-19 / 18:57 / 19:48 / 11-22 | manifest |
| audit_ontology.json | file mtime 2026-11-14T20:34 | filesystem (not cryptographic) |
| This audit | 2026-11-22T17:21 → | audit workspace |

The taxonomy/ontology mtimes (2026-11-14 ~20:27–20:34) precede the vixagent
session start (22:31) but post-date the earlier preparation sessions; mtimes
are not proof of creation time, so the precise ordering relative to the
workflow's modelling phase is **non verificabile** (V31). The taxonomy postdates
the workflow run per its own document date and was, by design, excluded from
analyst copies; Agent A/B runs (Nov 17/19) occurred after the taxonomy's
document date.

## 13. Confirmed errors, limitations, permissible differences, possible biases

**Confirmed errors (with corrections already applied by the project):**
1. Agent A report text: candidate count (28/84) — corrected pre-freeze (D-011);
   impact: communication only.
2. Agent A evaluation-engine risk-bin tie rule (side='right' vs frozen
   side='left') — corrected post-evaluation (D-014), originals preserved,
   metrics unchanged; responsible component: evaluator.
3. Workflow prediction-freeze metadata write failure — recovered transparently;
   responsible component: researcher-side orchestration; impact: none on
   results.
4. Agent C's own audit errors (MAX_PATH undercount; parser defects) — corrected
   in-session; responsible component: audit setup.

**Limitations:** historical freezing, complete isolation, LLM revisions,
Agent A transcript/start time, Agent B transcript completeness, Git provenance,
RNG-stream CI equality, 1-ULP tie serialization, taxonomy chronology (§12).

**Permissible differences:** algorithm families and grids; refit policy
(A declared `false`, B declared and frozen `true`); calibration choices;
different LLM between A and B (disclosed; must be weighed in the final
A/B comparison); unrun optional extension (Agent A).

**Possible biases:** none attributable to analysts from the available evidence.
The single classified item is **B13 (self-preference) concerning Agent C
itself**, stato `Non valutabile` — Agent C shares the GLM family with the
workflow and Agent A, and no ordering/anonymization controls were authorized in
this phase. All other evaluated episodes: `Nessun bias identificabile`.

## 14. What this audit does not do

It does not re-fit, tune or recalibrate any analyst model (a07 not run, per
authorization); it does not access test features/outcomes/manifest; it does not
perform remote checks; it does not constitute independent human verification;
it cannot prove the absence of all leakage or the historical freezing of
artifacts.

## 15. Conclusion

The three runs' recorded numerical results are independently reproduced by
Agent C from the raw sources within stated tolerances, the freeze chains are
hash-consistent, the evaluators are unmodified, and the reports' interpretive
claims match the pre-specified decision rule. The analyst stages and evaluation
stages of all three runs are documented as complete by their own records, and
this audit finds no evidence contradicting that status. All human-verification
decisions remain pending (see `human_review_queue.md`).

*Predictive improvements do not establish causation or trading profitability. A
negative or inconclusive result is acceptable when transparently verified.*

---

## Addendum — 2026-11-22T20:10+01:00 (review-package gap fill, DEC-011, a09)

Recorded openly during review-package preparation; the original sections above
are preserved unmodified.

1. **Correction of a counting error.** Sections 1 and 7 stated "all 21 recorded
   decision-rule flags match". The correct population is **63 comparisons**
   (9 run×threshold datasets × 7 required comparisons) and **all 63 match**
   (`outputs/a09_comparison_map.csv`, V33). No comparison is missing: each
   dataset's `confirmatory_tests.csv` contains exactly the seven required
   comparisons (each of Model 1, Model 3, S&P-only versus the fixed and
   expanding baselines, plus Model 3 versus the algorithm-matched S&P-only
   control). The prior "21" was a miscount of the population, not a subset.
2. **Six a05 checks closed.** The six checks recorded as `recorded_actual`
   (Agent B closeout/evaluation-input frozen prediction files, which had no
   expected value inside a05) were verified against the per-threshold
   evaluation manifests: all 6 pass — primary `805cb696…`, thr_1p5 `d8efa503…`,
   thr_3p0 `9f6fcc83…` (V32). The freeze-chain verification is now 257/257 with
   expected values.
3. **CI endpoints compared numerically.** a06 already compared endpoints
   numerically (tolerance |Δ| ≤ 20% of CI width). a09 extracted the actual
   deltas: max |Δ| = 1.3e-18 (lower) and 1.7e-18 (upper), i.e. ≈1.2e-15 relative
   to CI width — the recomputed endpoints are numerically identical to the
   recorded ones. The earlier "RNG stream" caveat is superseded by this
   empirical result for the supplied files (V33).
4. **Per-date risk-bin membership.** Agent B's frozen per-date assignments were
   verified cell by cell: 0 mismatches in 11,295 cells (3 thresholds × 1,255
   dates × 3 models, right-on-ties rule; V34). For workflow and Agent A,
   per-date membership was **not** verified (`non eseguito`, V35) because no
   per-date assignment file exists in the supplied copies (Agent A provides
   per-date records only for tie rows); the verification basis for those two
   runs remains the aggregate count-multiset comparison described in §7.
