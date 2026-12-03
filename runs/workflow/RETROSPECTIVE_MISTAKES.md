# RETROSPECTIVE MISTAKES SUMMARY

**Status: RETROSPECTIVE.** This document was created on **2026-11-17** during
the archival session. There was **no contemporaneous mistakes log** in the
source project (`mistakes.md` was a 0-byte placeholder, see
`MISSING_ITEMS.md`). Every item below is therefore summarized **after the
fact**, from existing saved evidence, with references. Nothing here was
written contemporaneously, and no entry is fabricated. Where a correction was
made, the reference shows it.

Items are limited to mistakes documented in the saved decision log
(`results/workflow/decisions.md`), the run manifest
(`results/workflow/run_manifest.md`) and the final report
(`results/workflow/report.md`).

## Implementation defects caught by review or verification (all fixed before the final code freeze)

| # | Mistake | Where documented | Correction |
|---|---|---|---|
| 1 | `audit_step2_integrity.py` (v1) had an incomplete audit-result schema; static review found defects | `decisions.md` DEC-004 | v1 preserved untouched, never executed; replaced by `audit_step2_integrity_v2.py` |
| 2 | Seven additional defects in v2 itself found during synthetic in-memory checks (V2-D1..D7: unguarded direct field access, KeyError paths, a `%`-format defect) | DEC-004 | Fixed in v2 before any real-data execution; verified 85/85 assertions |
| 3 | Historical-session compression across missing values (returns/windows would skip gaps) | DEC-004 (review correction 2); `report.md` §Observations | Reconstruction requires valid observations in original positions; malformed data makes checks NOT ASSESSABLE |
| 4 | Incomplete VIX window gate (relative-20 feature did not require a complete 20-observation window) | DEC-004 (review correction 3); `report.md` §Observations | Gate requires `j >= 19` with a complete valid window |
| 5 | Positional reading under reordered headers in the frozen-test stage (a reordered test-feature header could be misread) | DEC-010; `report.md` §Observations | Header checked first; columns resolved strictly by name; verified identical predictions for ordered vs reordered inputs |
| 6 | Missing upper test-date boundary (outcome dates not restricted to 2021-01-01..2025-12-31) | DEC-010; `report.md` §Observations | Strict inclusive range check with ascending/unique date validation |
| 7 | Non-exclusive pipeline saving (an existing joblib could be overwritten by a race) | DEC-010; `report.md` §Observations | Exclusive creation via `open(path, "xb")` with explicit abort if the file appears |
| 8 | Conflation of average precision and ROC-AUC in single-class cases (sklearn would return 0.0 for both, an invented metric) | DEC-009/DEC-010; `report.md` §Observations | Explicit degenerate-case recording (`undefined_single_class`, `undefined_no_positive`, AP=1 for all-positive) without calling sklearn |
| 9 | Header check performed after reading data records in the frozen-test reading block | DEC-013; `report.md` §Observations ("A later review caught a header check performed after reading data records") | Replaced with the researcher-specified header-first streaming structure; verified the y_true/extra-column rejections happen before any data record is read |
| 10 | Test-harness defects during verification (mock-reader path matching on a temp path containing "vix"; wrong expected abort wording; a harness mutation targeting a nonexistent date) | DEC-005, DEC-010 | Documented as harness-only defects, explicitly distinguished from script defects; all re-run and passed |

## Execution/record-keeping mistakes (researcher side, preserved transparently)

| # | Mistake | Where documented | Consequence |
|---|---|---|---|
| 11 | The initial prediction-freeze metadata JSON write **failed silently**, producing a 0-byte `workflow_prediction_freeze.json` | `decisions.md` (prediction-freeze recovery section); run manifest §Test protection and freezes; `report.md` §Reproducibility | The empty file was preserved as evidence; a recovery procedure (`evidence/recover_prediction_freeze.py`) recorded the authoritative recovered freeze record on 2026-11-15T16:42:42+01:00 after verifying artifact hashes and prediction-only recomputation. The original execution time/exit code are explicitly not certified |
| 12 | A researcher-side PowerShell metadata failure during post-evaluation orchestration | `report.md` §Observations ("The researcher-side PowerShell metadata failure was a separate orchestration error, recovered transparently without overwriting predictions or refitting models") | Recovered without touching predictions or models |

## Narrative/judgement mistakes (corrected in the log)

| # | Mistake | Where documented | Correction |
|---|---|---|---|
| 13 | Misleading validation summary at −3%: "model3 sits between them" implied model3 failed to beat the baselines, when it actually beat both | DEC-013 (narrative correction to DEC-012) | Corrected in `decisions.md` with the exact recomputed values from the saved files |
| 14 | Earlier proposal contained claims not supported by evidence (guaranteed calibration of logistic outputs; model-bias-dominance claim; negligible train+validation refit cost) | DEC-008 | Claims removed at the researcher's direction before approval |
| 15 | The November 10 "read-only" preflight was not strictly read-only: its shell commands wrote two temporary scripts under the account's temporary OpenCode directory, and `uv run --no-sync` created a workspace `.venv` (CPython 3.15.2) before a pandas import failure | `run_manifest.md` §Earlier carol sessions ("Historical deviations and limits preserved") | Preserved as a historical deviation; the final analytical run used a different, verified CPython 3.12.16 environment |

## Explicit non-mistakes that are limitations (not errors)

The harmless-probe isolation checks, the unverified transcript completeness,
and the non-certified original freeze time are **limitations**, not mistakes;
they are listed in `MISSING_ITEMS.md` and in the report's own limitations
section.
