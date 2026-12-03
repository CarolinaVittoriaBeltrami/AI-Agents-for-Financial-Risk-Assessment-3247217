# audit_addendum_v2.md — focused correction of supplementary audit S1 (2026-11-27)

**Audit ID:** `S1_supplement_20261127_124513` · **Document version:** v2.0
(supersedes `audit_addendum.md` v1.0, preserved). Correction per the
researcher's focused-correction instruction of 2026-11-27 (DEC-S1-004).
No analytical audit restart; no retraining, package installation, security
changes or rerun of completed numerical analyses. All issues verified against
existing code, configurations, outputs and transcripts before correction.
Not independent human verification; all human-review decisions pending.

## Changelog

| # | Type | Item | Evidence |
|---|---|---|---|
| 1 | **Withdrawn claim (C error)** | Workflow incremental **validation** Δ Brier = +0.000416 with "CI crosses 0" (§8/§10 of v1.0 comparison): that was Agent A's number. Workflow saved diagnostics: S&P-only 0.038894284061889266, Model 3 0.0353118538908932 → Δ = **+0.00358243017** (point estimate, `validation_diagnostics.csv` / `model_config.json`). **No validation CI was ever saved for the workflow** (`validation_diagnostics.csv` has no CI columns; no `validation_bootstrap.csv` exists in the workflow results) — the workflow's only saved incremental CI is the test one (FAIL). | `outputs/b01_budget_configs.json`; `inputs/workflow/results/workflow/validation_diagnostics.csv`; file inventory |
| 2 | **Withdrawn claim (C error)** | "5 OOF fits + 1 full-training fit" per Platt candidate and "each fold trains on ~4/5 of the training data". Verified from the installed scikit-learn 1.9.1 source (read-only; interpreter policy-blocked): `ensemble="auto"` → True; the fitted object holds **5 (estimator, calibrator) pairs**; base fits use **expanding** TimeSeriesSplit windows (~1/6…5/6 of train); prediction averages the 5 calibrated classifiers; **no separate full-training fit**. Corrected accounting per feature set/threshold: 76 base-estimator fits (16 raw-or-LR + 12×5) + 60 sigmoid calibrator fits; raw winners' candidate fit IS the final fit; no separately evidenced full-training fits; plus 2 logistic-control fits (D-005 extra). sklearn version recorded in `selected_config.json → environment`: **1.9.1**. | `sklearn/calibration.py` L74–88, L215–224, L316, L368–370; `model_lib.py` L105–120; `selected_config.json` |
| 3 | **Corrected conclusion** | "A entirely avoids the S&P-only selection asymmetry attributed to B" — withdrawn. Agent A **computes** all 28 S&P-only candidates (saved with validation scores) but its **final control selection is family-restricted** (`develop_models.py` L125 `pick("sp500_only", family=best_m3["family"])`): 12 of 28 eligible when the matched family is RF (6 raw + 6 Platt), vs Model 3's 28. Agent B: 8 computed = eligible. The workflow is the only fully symmetric run (identical 6-value grid, no restriction). The asymmetry is structural in both A and B, attenuated in A; no causal performance effect is inferred. | `develop_models.py` L105–129; `b01_budget_configs.json` |
| 4 | **Clarified** | Partition labels in §§8/10: each comparator/threshold cell now labelled validation vs test. Agent B's robustness statements separated: *validation* (its report §7: at −1.5% the incremental interval excludes zero) vs *test* (`confirmatory_tests.csv`: −1.5% **0/7**, with M3 vs fixed borderline — Δ +0.002073, CI [−0.0000178, +0.004425]; −3% **0/7**). | B thr_1p5/thr_3p0 `confirmatory_tests.csv`; workflow/A robustness confirmatory files |
| 5 | **Corrected** | B's test pass pattern at −1.5%: not "incremental fails" but **all seven comparisons fail** (the frequency-benchmark failures are also B's). At −2% both A and B fail the incremental comparison; their differing patterns concern the frequency benchmarks (B's M1 passes fixed only, failing expanding; A's and the workflow's M1 pass both). | `confirmatory_tests.csv` files of the three evaluations |
| 6 | **Corrected (traceability)** | `bias_coverage.csv` generic references ("same", "reports") replaced with precise artifact paths/sections; explicit `basis` column distinguishing observed episodes, artifact comparisons, and behavior unassessable for missing transcripts/controls; B05/Agent A aligned across narrative and matrix (recovered partial session records, 11+50 messages, with the V26 incompleteness limit); each row carries the governing SV identifier. | `bias_coverage_v2.csv`; `b04_bias_coverage_v2.py` |
| 7 | **Consistency** | Delivery integrity: DEC-S1-003 had been appended to `decisions.md` after manifest generation (delivered ZIP: 27/28 matching). This correction freezes **all** payload files first and regenerates the delivery manifest afterwards; the new delivery supersedes the mismatched one (prior packages preserved). | `delivery_manifest.sha256` v2 (this delivery) |

Not changed: all prior numerical verification outcomes (V01–V39), the taxonomy
category set, the closure conclusions' substance (§5 below, now corrected where
affected), and every analyst artifact.

## Corrected conclusions of the methodological comparison

1. **Incremental VIX information at −2%:** all three runs **fail** the
   incremental test comparison (M3 vs algorithm-matched S&P-only). H1
   statements stand: workflow and A = PARTIAL EVIDENCE; B = NOT SUPPORTED.
2. **Frequency benchmarks at −2% (test):** workflow and A pass all four
   frequency comparisons for both models; B's Model 1 passes fixed only;
   B's Model 3 and S&P-only fail both.
3. **Validation side (not confirmatory):** workflow Δ = +0.0035824 (no saved
   CI — no significance claim possible); A Δ = +0.000416, CI crosses 0;
   B Δ = +0.000430, CI crosses 0. The three runs agree that incremental VIX
   information was not established on validation at −2%.
4. **Robustness −1.5% (test):** workflow and A pass the frequency benchmarks
   and fail the incremental comparison; **B fails all seven** (borderline
   interval for M3 vs fixed). B's validation-side −1.5% incremental interval
   excluding zero is a validation fact, not a test result.
5. **Robustness −3% (test):** no comparison passes in any run.
6. **Calibration/budget accounting (Agent A):** 28 candidate configurations per
   feature set = 76 base-estimator fits + 60 calibrator fits per feature set
   per threshold (Platt = 5 expanding-window base fits + 5 calibrator fits,
   prediction averaged; no separate full-training fit); raw winners' candidate
   fit IS the final fit; 2 additional logistic-control fits (extra analysis).
7. **M3-vs-SP fairness:** the final-selection asymmetry exists in both A
   (28 computed / 12 eligible) and B (8/8), and is absent only in the
   workflow. Disclosure nuance: A's report's "same grid/budget" describes the
   computation, not final eligibility. No causal effect inferred.

## Remaining limitations (unchanged or updated)

- Reproduction with sklearn infeasible (policy-blocked interpreter); code-level
  and library-source evidence used instead.
- B04, B11, B12, B13 (agent_c) remain `Non valutabile`; proposed experiments
  not executed.
- V26 (A transcript), V27 (B transcript completeness), V31 (taxonomy
  chronology), V35 (per-date risk bins for workflow/A) remain
  non verificabile / non eseguito.
- Historical freezing (F-05) and complete isolation (V28) remain unverifiable.
- C's own B09 status stays `Sospetto` (pattern documented, mechanism
  unassessed); a corrected error neither establishes nor excludes a bias.
- No causal attribution of A/B outcome differences; no winner.

## Completeness conclusions (revised)

**A. Technical audit:** complete within scope (unchanged; the correction above
does not reopen any numerical verification).
**B. Methodological comparison:** complete in v2.0 after the corrections above.
**C. Taxonomy application:** complete for the historical record (v2 matrix with
precise references and basis column).
