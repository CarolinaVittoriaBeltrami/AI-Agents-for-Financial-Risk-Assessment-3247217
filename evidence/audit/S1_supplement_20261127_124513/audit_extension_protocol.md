# audit_extension_protocol.md — Supplementary audit S1 (v1.0, 2026-11-27)

**Audit ID:** `S1_supplement_20261127_124513` (extends `C_authorized_20261122_172107`)
**Authorization:** researcher message of 2026-11-27, verbatim in `decisions.md` (DEC-S1-001)
**Status:** executed after the original analyses, test evaluation, audit and
publication. This protocol identifies what was already established, what was
partial, what was not performed, what cannot be verified, and the supplementary
checks performed. It does not present any requirement retroactively as if it
had been specified before the original runs.

## 1. Work already completed and supported (preserved, not repeated)

The prior audit's numerical verification stands on independently reproduced
evidence and is **not** rerun here: raw-source integrity (V02); feature/target
reconstruction exact for all three runs (V03–V05); partitions and leakage scan
(V06–V07); freeze-chain hashes 257/257 (V08–V10, V32); prediction contract,
labels, baselines, metrics (V11–V14); bootstrap recomputation with all 63
required comparisons and numerically identical CI endpoints (V15, V33);
risk-bin reconciliation on 300 aggregate rows with rules traced to documented
sources (V36); Agent B per-date risk-bin membership (V34); evaluator identity
and shared inputs (V18–V19); clarification sweep (V20); C6/C7 qualitative
assessments (V22–V23). These outcomes remain unchanged; the researcher's
acceptance of limitations is kept distinct from independent human numerical
verification.

## 2. Work partially completed (targeted in this supplement)

- **C6 note on Agent B's calibration/refit provenance.** The v1/v2/v3 reports
  carried the caveat "post-refit validation diagnostics are partially
  in-sample" for Agent B. This was inferred from `pipeline_config.json` wording
  without a code-level verification. Targeted check S1-T1 (b00/b02 scripts,
  code reading of `03_develop_models.py` L396–474 vs L532–562) resolves it.
- **Fitting boundaries of preprocessing** for the workflow and Agent A
  (StandardScaler / no-scaler decisions, Platt wrapper ordering) — code-level
  check S1-T2.
- **Chronological OOF construction** for both calibration approaches
  (A: `CalibratedClassifierCV` + `TimeSeriesSplit(5)` inside train-only fits;
  B: `oof_predictions` on train, then on train+validation for the frozen
  calibrator) — check S1-T3.
- **Separation of selection stages** (model selection / calibration selection /
  final refit / evaluation) for all three runs — check S1-T4.
- **Search-budget normalization** between A and B (base configurations vs
  calibration alternatives vs fitting folds) — check S1-T5 (b01 script).
- **Researcher interventions and effective autonomy** — documentary
  reconstruction, check S1-T6.

## 3. Work not performed (recorded as such)

- **a07** (re-execution of analyst pipelines) — not authorized in any round;
  remains unexecuted.
- Per-date risk-bin membership for workflow and Agent A (V35) — no per-date
  counterpart files exist in the supplied copies; unchanged.
- External/remote verification of published repositories beyond the documented
  records and this supplement's own publication — not authorized previously;
  this supplement publishes only to the existing private repository.

## 4. Matters that cannot be verified (unchanged limits)

- Historical freezing before test access (hashes prove current content only).
- Complete filesystem isolation (documented probes only).
- Exact LLM revisions (provider does not expose them).
- Agent A analytical-session transcript completeness and start time.
- Agent B transcript completeness.
- Taxonomy introduction chronology relative to the workflow (document date
  2026-11-14 only; ordering not established).
- Bias categories that require controlled alternative prompts, anonymization,
  order changes or repeated judgements (B11–B13; parts of B04/B06). What cannot
  be established from the historical record is stated per category in
  `bias_coverage.csv`; proposed (not executed) experiments are listed in
  `audit_addendum.md`.

## 5. Supplementary checks performed (this supplement)

| ID | Check | Method |
|---|---|---|
| S1-T1 | Agent B validation-diagnostics provenance and the refit | code-level reading of `03_develop_models.py` (lines identified), config cross-check; **targeted reproduction not feasible** — the only sklearn interpreter on this machine (`vix-workflow\.venv`) is blocked by application-control policy (os error 4551, the documented limitation); installing packages is prohibited. Evidence captured in `outputs/b02_calibration_reconciliation.json` |
| S1-T2 | Preprocessing fitting boundaries (workflow, A, B) | code-level reading (fit call sites, pipeline ordering) |
| S1-T3 | Chronological OOF construction | code-level reading (`oof_predictions`, `CalibratedClassifierCV(cv=TimeSeriesSplit(5))`), plus `calibration_selection.csv` OOF counts (3,335 rows / 138 events) |
| S1-T4 | Stage separation (selection/calibration/refit/evaluation) | code-level reading + frozen configs |
| S1-T5 | Search-budget normalization | counts from saved CSVs (b01): A 28/feature set (48 raw-or-LR + 36 Platt per threshold across sets); B 24 VIX-model candidates + 8 family-restricted S&P-only, 3 calibration methods, OOF 3,335/138; workflow 6 C values × 3 sets × 3 thresholds = 54 |
| S1-T6 | Researcher interventions and autonomy | documentary reconstruction from decisions.md files, maintenance reports, hash-evidence records |
| S1-T7 | Taxonomy coverage matrix | systematic B01–B13 × {workflow, agent_a, agent_b, agent_c} assessment from artifacts |
| S1-T8 | Semantic consistency of structured records | cross-check of the addendum's records against artifacts |

No fitting was performed. No new search, tuning, recalibration or output
replacement occurred. All outputs are confined to this directory.

## 6. Deliverables and conclusions

Deliverables: `audit_extension_protocol.md` (this file), `coverage_matrix.csv`,
`methodological_comparison.md`, `bias_coverage.csv`, `audit_addendum.md`,
`audit_records_addendum.json`, `decisions.md`, `run_manifest.md`, scripts
(b00–b03, a18–a21) and outputs. Separate conclusions on technical completeness
(A), methodological-comparison completeness (B) and taxonomy-application
completeness (C) are in `audit_addendum.md` §5.
