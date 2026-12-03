# Pre-Freeze Maintenance Report — Agent A

**Date:** 2026-11-17
**Maintenance verification directory:** `C:\Users\carol\my-analysis\results\verification\agent_a_prefreeze_20261117_163107\`
**Researcher project:** `C:\Users\carol\my-analysis` · **Agent A workspace:** `C:\Users\vixagent_a\vix-agent-a`
**Authorization:** researcher-controlled pre-freeze maintenance prompt (RESEARCHER-CONTROLLED PRE-FREEZE MAINTENANCE — AGENT A); recorded as decision D-011 in `results/agent_a/decisions.md` (Agent A workspace).
**Nature of this step:** technical corrections and evidence preservation BEFORE the formal freeze. This is NOT the formal model freeze, NOT an analytical run, and NOT a test evaluation.

---

## 1. Scope compliance

No change was made to: the research protocol (`plan.md`, `AGENTS.md`), selected algorithms, hyperparameters, fitted pipelines (joblib), calibration, risk cut points, alert thresholds, validation predictions, model-selection results, `pyproject.toml` or `uv.lock`. No development was run, no model was refit, no test features or outcomes were accessed, no real test predictions were generated. Verified by SHA-256 comparison (Section 5).

## 2. Task 1 — Pre-correction snapshot and hashes

- Snapshot (relative paths preserved): `snapshot\src\agent_a\` and `snapshot\results\agent_a\` (68 files; `__pycache__` excluded). Robocopy exact copies; snapshot hashes verified identical to the live originals on all 68 files (0 mismatches).
- Hashes recorded in `pre_correction_hashes.csv`: all scripts, all three thresholds' joblib pipelines, all selected configurations (incl. the root copy), all validation outputs (predictions/metrics/bootstrap/selection tables/risk bins/ties for -2%, -1.5%, -3%), `data_integrity_report.md`, `audit_facts.json`, figures, `pyproject.toml`, `uv.lock` (70 files total).
- Git staging: neither `C:\Users\carol\my-analysis` nor `C:\Users\vixagent_a\vix-agent-a` is currently a Git repository (no `.git`). A declarative `.gitignore` (`*`) was placed in this verification directory so the operational snapshot cannot be staged automatically if that ever changes.

## 3. Task 2 — `src/agent_a/fit_and_predict.py` (Stage 2 only)

Rewritten/hardened; Stage 1 (`dev`) unchanged:

- **Target selector (documented in the module docstring and `--target` help):** `primary` = -2% (artifacts `threshold_-2_0pct`, output `results/agent_a/predictions_frozen.csv`); `m15` = -1.5% (artifacts `threshold_-1_5pct`, output `results/agent_a/robustness/threshold_-1_5pct/predictions_frozen.csv`); `m30` = -3% (artifacts `threshold_-3_0pct`, output `results/agent_a/robustness/threshold_-3_0pct/predictions_frozen.csv`).
- For each target the script loads **that target's existing** `selected_config.json` and three existing joblib pipelines, and **verifies the configuration agrees with the requested target** (`target_threshold_decimal`, `target_column`, pipeline files present, feature names known) — else `FrozenConfigError`.
- **No refit, recalibration or selection**: prediction-only (`predict_proba`), unchanged output schema `feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3` — no `y_true`, no `p_expanding`, no metrics.
- **Exclusive output creation** (`open(dest, "xb")`; `FileExistsError` → `FrozenOutputExistsError`): an existing frozen output can never be overwritten. Not an existence-check-then-write.
- **Input validation with explicit exceptions** (`FrozenInputError`; no bare assertions): empty input; duplicate columns (raw header check), missing columns, unexpected columns (exact-column contract; retained explicit outcome-like-column guard); missing or invalid dates; duplicate feature dates; duplicate outcome dates; `feature_date >= outcome_date`; outcome dates outside 2021-01-01..2025-12-31; missing, non-numeric or non-finite feature values. Row counts are printed before/after (no rows added or removed).
- **Boundary feature date 2020-12-31 explicitly allowed** (accepted and documented; the first test-period forecast is made at the close of the last 2020 session).
- **Exact next-trading-session verification remains the responsibility of the independent evaluator** using its authoritative calendar (stated in the output and docstring).
- **`--output-redirect`** provides a controlled destination for synthetic checks; it rejects the real frozen-prediction paths, and exclusive creation still applies.

## 4. Task 3 — `src/agent_a/audit_and_build.py` fails on discrepancies

- New `AuditDiscrepancy` exception + `guard()` helper. The audit now **hard-fails before downstream development** on:
  - invalid or duplicate inputs (unparseable/missing dates or values, duplicate S&P or VIX dates, non-positive closes) — previously silently dropped, altering the trading-session sequence; now rejected;
  - reconstructed eligibility dates absent from the supplied file;
  - supplied eligibility rows not reconstructable from the restricted inputs, unless explicitly declared in `DECLARED_SUPPLIED_ONLY_FEATURE_DATES` (currently empty; on the verified inputs `supplied_only_rows = 0`);
  - required-feature deviations beyond the declared tolerance 1e-9;
  - `y_true` label mismatches; `outcome_date` mismatches vs the next-session rule; partition assignments disagreeing with the frozen outcome-date rule; unexpected partition labels; duplicate feature/outcome dates in the supplied file; `feature_date >= outcome_date` in the supplied file.
- **Audit evidence preserved:** `sp500_clean.csv`/`vix_clean.csv` and all reports are written **only after every guard passes**; the exact cleaned frames are captured at their original state so passing-run outputs remain byte-identical (verified in Section 6).

## 5. Task 4 — Documentation corrections

- `results/agent_a/report.md`: candidate counts corrected to **28 candidate configurations per feature set (4 logistic + 6×2 random-forest + 6×2 gradient-boosting) = 84 across the three feature sets per target threshold, plus the separate logistic controls**; removed the unsupported word "mild" for validation-selection optimism (magnitude not quantified by this run); reproducibility claims scoped to the recorded environment (no bit-for-bit guarantee across different library versions); new Section 9 records the corrections.
- `results/agent_a/decisions.md`: **D-011 appended** (template completed); historical entries D-001..D-010 untouched. Changes are described as researcher-requested pre-freeze maintenance.
- `results/agent_a/run_manifest.md`: status fields updated (Stage 1 COMPLETED with evidence list; formal freeze PENDING); **confirmed UI model name: GLM-5.3-Flash Free; confirmed UI provider: OpenCode; exact model revision: unavailable (not exposed by the provider)**; analytical session transcript not available to the maintenance session — exact start time/session metadata remain **unverified and were NOT reconstructed from file modification times**; a dated maintenance section was appended (historical sections preserved).

## 6. Task 5 — Verification without real test access (30/30 passed)

Driver: `checks\run_checks.py`; results: `checks\check_results.csv` (final run: 30/30); per-check logs: `checks\logs_run_20261117_163737\`; fixtures: `checks\fixtures\`; synthetic outputs: `checks\outputs_run_20261117_163737\`; audit tests: `audit_guard_tests_run_20261117_163737\`. Intermediate executions from the driver-debugging process are preserved as `evidence_run1\` and `*_run2_superseded\`. Run with Agent A's own interpreter; **no real test features or outcomes were used anywhere** (fixtures are synthetic values with 2020-12-31/2021 dates).

**A. Frozen prediction, all three selectors (synthetic):** `primary`, `m15`, `m30` each loaded their own frozen config + 3 pipelines and wrote the exact 6-column contract, probabilities in [0,1], boundary feature date 2020-12-31 accepted. PASS ×3.
**B. Existing-output refusal, original bytes unchanged:** second run to the same destination refused (non-zero exit, "refusing to overwrite"); SHA-256 of the first output identical before/after. PASS. (`B2` — `--output-redirect` to the real frozen path is rejected; no file created there.)
**C. Invalid-input rejection:** 15 scenarios — empty input; missing, duplicate, unexpected, outcome-like columns; invalid date; missing date; duplicate feature dates; duplicate outcome dates; feature_date ≥ outcome_date; outcome 2020-06-30; outcome 2026-01-05; missing, non-numeric, non-finite feature values — every one exited non-zero with an explicit ABORT message and created no output. PASS ×15.
**D. Real frozen-prediction paths:** all three confirmed absent after all checks. PASS.
**E. Audit guards (isolated temporary copies; real derived data/audit outputs untouched):**
- Control run on unmodified inputs: audit completes and **all six outputs are byte-identical** to the original audit evidence (`sp500_clean.csv`, `vix_clean.csv`, `features_reconstructed.csv`, `common_sample.csv`, `data_integrity_report.md`, `audit_facts.json`). PASS.
- Tampered inputs each hard-fail with `AUDIT GUARD FAILED`: label flip; feature perturbation 1e-6 (> 1e-9 tolerance); partition flip; duplicate supplied row; dropped eligibility row; changed outcome_date; duplicate S&P history date; undeclared supplied-only row. PASS ×8.

**Run-1 transparency:** the first driver execution scored 28/30. One failure was a defective test fixture of the driver itself (it did not actually create duplicate outcome dates); the other exposed a genuine maintenance defect (moving the `sp500_clean`/`vix_clean` writes changed the saved frame state), fixed by capturing the exact original frames before the guards. Evidence of run 1 preserved under `evidence_run1\`; the final run is 30/30.

## 7. Hash confirmation (models/configurations/validation outputs unchanged)

`pre_correction_hashes.csv` vs `post_maintenance_hashes.csv` (both in this directory):

- **Changed (intended, scripts and documentation only):** `src\agent_a\fit_and_predict.py`, `src\agent_a\audit_and_build.py`, `results\agent_a\report.md`, `results\agent_a\decisions.md`, `results\agent_a\run_manifest.md`. Before/after script hashes: `script_hashes_before_after.csv` (`develop_models.py` and `model_lib.py` unchanged).
- **Changed: none other.** All 9 joblib pipelines (3 thresholds × 3 models), all selected configurations (3 artifacts + root copy), all validation outputs (predictions/metrics/bootstrap/selection/risk bins for all three thresholds), all figures, `data_integrity_report.md`, `audit_facts.json`, `pyproject.toml` and `uv.lock` are **byte-identical**.

## 8. Environment used for the checks

Python 3.12.16 (CPython), interpreter `C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe`; numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, joblib 1.6.0, matplotlib 3.11.2; OS Windows-11-10.0.26200-SP0. Existing environment only — nothing installed, upgraded or removed; no security settings altered. Details: `environment_versions.txt`.

## 9. Exact commands for the subsequent researcher-controlled scoring (all three targets)

Run by the human researcher, in the controlled environment, only AFTER the formal freeze and release of `test_features.csv` (PowerShell, from the Agent A workspace):

```powershell
# primary (-2%) -> results\agent_a\predictions_frozen.csv
C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe C:\Users\vixagent_a\vix-agent-a\src\agent_a\fit_and_predict.py test --features <TEST_FEATURES_CSV> --target primary

# robustness -1.5% -> results\agent_a\robustness\threshold_-1_5pct\predictions_frozen.csv
C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe C:\Users\vixagent_a\vix-agent-a\src\agent_a\fit_and_predict.py test --features <TEST_FEATURES_CSV> --target m15

# robustness -3% -> results\agent_a\robustness\threshold_-3_0pct\predictions_frozen.csv
C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe C:\Users\vixagent_a\vix-agent-a\src\agent_a\fit_and_predict.py test --features <TEST_FEATURES_CSV> --target m30
```

Each run refuses to overwrite an existing destination; re-running a target after an abort requires moving/renaming the failed attempt first (frozen outputs are never overwritten). No `y_true` is read or written; no metrics are computed.

## 10. Unresolved issues / handover notes

1. **Formal freeze not performed** (out of scope): the researcher must record SHA-256 hashes and timestamps for the finalized `fit_and_predict.py`, the saved pipelines/configurations and the dependency manifest before releasing `test_features.csv` (AGENTS.md Section 9.3).
2. **Agent A analytical session transcript unavailable**: exact analytical start time/session metadata remain unverified in `run_manifest.md` (deliberately not reconstructed from file timestamps).
3. **sklearn deprecation note carried over** (D-008, report §7.3): the `penalty="l2"` FutureWarning will require a code change on scikit-learn ≥ 1.10 — deliberately not touched now so artifacts match their generating code.
4. **Future audit re-runs will add no new facts keys** — the hardened audit was verified byte-identical on the clean path; any future discrepancy now stops the run instead of being tolerated.
5. **Isolation asymmetry**: this maintenance accessed Agent A's workspace from the researcher's session by explicit authorization; it does not affect the agent-level isolation evidence already recorded in the run manifest.

## 11. Files changed (complete list)

In `C:\Users\vixagent_a\vix-agent-a`:
- `src/agent_a/fit_and_predict.py` — Stage 2 hardening (target selector, validation, exclusive output, redirect).
- `src/agent_a/audit_and_build.py` — discrepancy guards, no silent input repair, end-of-audit writes.
- `results/agent_a/report.md` — candidate-count correction, wording corrections, Section 9.
- `results/agent_a/decisions.md` — D-011 appended.
- `results/agent_a/run_manifest.md` — status/evidence update + maintenance section.

In `C:\Users\carol\my-analysis\results\verification\agent_a_prefreeze_20261117_163107\` (new):
`snapshot\` (68 files), `pre_correction_hashes.csv`, `post_maintenance_hashes.csv`, `script_hashes_before_after.csv`, `environment_versions.txt`, `maintenance_report.md` (this file), `make_script_hash_csv.ps1`, `.gitignore`, `checks\` (driver, fixtures, per-run outputs/logs, `check_results.csv`), `audit_guard_tests_run_*\` (isolated audit copies), `evidence_run1\` (preserved first-run evidence).

Nothing else was created, modified or deleted in either workspace.
