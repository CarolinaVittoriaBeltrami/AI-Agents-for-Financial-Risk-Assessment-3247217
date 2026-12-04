# Verification record — curated submission (2026-12-04)

This is the concise final verification record for this package. It states
what was actually executed, the results, and what each check does and does
not establish. Complete historical verification evidence (the original
document-preparation checks, earlier full-tree verifier outputs, Agent A's
and B's historical verification records) remains in this repository's Git
history (commits up to `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`) and in the
researcher's external local backup.

## Checks executed on this package

Revision note (2026-12-06, targeted corrections): the materializer gained
pre-flight checks and platform-safe file writing; the workflow-audit sandbox
now fails on any disagreement (with disposable negative fixtures);
Agent A's diagnostic-correction path mapping was completed (original
pre-correction risk-bin tables recovered from Git history into
`results/agent_a/original_risk_bins/` and executed end-to-end); the
researcher-held prepared-data manifest was recovered byte-identically into
`data/test_features/data_access_manifest.json`; the figure axis labels were
rewritten with explicit brackets; `ERROR_ANALYSIS.md` gained the missing
`C-PROCESS` evidence locator. No statistical method, threshold, seed or
saved result was changed.

1. **Saved-results verifier (metric recomputation)** —
   `code/verification/verify_saved_results.py --repo-root . --output-dir
   <fresh directory>` (each execution uses a new output directory; generated
   check folders are not committed). Result: **passed** — 9 datasets
   (3 runs × 3 thresholds), 45 Brier Scores recomputed from the saved
   evaluated predictions, 63 comparison rows reconciled against C's
   consolidated table `results/audit/saved_comparisons.csv`, max absolute
   differences ≈ 7e-18 (Brier) and 2.3e-16 (comparisons) within the 1e-12
   tolerance. Recomputed decisions: primary −2% workflow 6/7 PASS with Model 3
   PASS/PASS/FAIL; A 4/7 with PASS/PASS/FAIL; B 1/7 with FAIL/FAIL/FAIL;
   −1.5%: 5/7, 4/7, 0/7; −3%: 3/7, 0/7, 0/7. Scope: metric recomputation and
   reconciliation only — the bootstrap is not rerun, labels are not
   reconstructed from raw prices, no model is refitted or loaded, and no
   historical isolation, freeze timing or leakage claim is certified.

2. **Agent A artifact integrity** —
   `code/verification/verify_agent_a_artifacts.py --repo-root .` (fresh output
   directory): Agent A's 53-row original freeze manifest re-verified against
   the curated layout — **51 verified OK, 2 excluded by the manifest itself**
   (maintenance-reference duplicates), 0 failed, 0 unmapped. This is a hash
   integrity check, not a model reapplication.

3. **Workflow audit sandbox (entry-point check, no fitting)** —
   `code/verification/run_workflow_audit_sandbox.py`: builds a fresh
   compatibility workspace from `data/development/` and the unchanged
   workflow scripts, then executes `audit_step1_structure.py` and
   `audit_step2_integrity_v2.py` (stdlib only; no fitting) there. Result:
   both scripts exit 0 and produce their outputs; the fresh audit CSVs are
   **byte-identical to the frozen originals** under `results/workflow/`.
   This verifies input-path resolution and command entry points without
   touching frozen results.

4. **Agent B delivery inventory re-verification (historical check re-run)** —
   `code/verification/materialize_historical_layout.py agent-b-delivery`
   materializes Agent B's historical `delivery/` tree byte-for-byte from Git
   history (baseline `1cfc0aa6f642…`; 331 files, 0 hash mismatches), then
   B's frozen `scripts/verify_delivery.py` runs unchanged against it:
   **331/331 rows matched, run-manifest byte-prefix preserved, PASSED**.
   This re-executes a historical check; it does not certify anything about
   the curated tree beyond the identity of the archived delivery bytes.

5. **Agent A freeze-bundle materialization** —
   `materialize_historical_layout.py agent-a-bundle`: 56 files materialized
   from the baseline commit into a fresh `local_checks/agent_a_freeze_dir/`
   with the curated freeze records alongside (0 hash mismatches). Re-run
   after the 2026-12-06 pre-flight/platform changes: pre-flight verifies
   Git, the baseline commit and every source path before any byte is
   written; a deliberately wrong baseline was tested to fail cleanly with
   **no partial output tree**. The Windows long-path writer was exercised;
   non-Windows behaviour is code-inspected only and is not claimed as
   tested.

5a. **Agent A diagnostic-correction execution (end-to-end)** —
   `code/agent_a/correction/correct_risk_bins.py` was executed against the
   materialized bundle, the curated evaluation outputs and the recovered
   original pre-correction tables
   (`results/agent_a/original_risk_bins/`): exit 0; delivered-output hash
   check verified 18 retained files (26 not-retained generated files
   skipped and counted); fresh corrected tables, summaries and
   assignment-differences are **byte-identical** to the delivered
   `results/agent_a/diagnostics_corrected/` copies. Changed-assignment
   counts re-confirmed: Model 1 264/163/880, S&P-only 0/1/32, Model 3
   unchanged. The correction ran in `local_checks/`; frozen diagnostics were
   not modified.

5b. **Sandbox negative fixtures** — the workflow-audit sandbox was tested
   against disposable fixtures (never touching real frozen files): an
   altered reference, a missing reference and a missing-output stub each
   produce exit code 1 with a clear failure report.

6. **Static entry-point checks** — every delivered Python file compiles
   (`py_compile`); no executed code path depends on an absolute
   machine-specific path; the only remaining absolute string is historical
   record data inside `a16_structured_records_v3.py` (documented in
   `code/README.md`).

7. **Reporting-figure regeneration** —
   `code/reporting/build_readme_figures.py --project-root . --results-dir
   results`: all three README figures (PNG + SVG) regenerate from
   `results/audit/`; the packaged `saved_metrics.csv` and
   `model3_risk_groups.csv` values equal the previously delivered reporting
   copies. No interval, threshold or decision value was recomputed.

8. **Hash manifest** — `results/verification/manifest.sha256` covers every
   tracked file; after any content change the manifest is regenerated. The
   manifest does not contain its own hash; its SHA-256 is recorded in the
   external delivery receipt. Byte-identity of every copied frozen artifact
   against its original was verified at assembly time (per-file hashes also
   recorded in SOURCES.csv).

9. **Document checks** — all README links and image paths resolve inside the
   repository; the REFLECTION PDF is exactly one page and matches the
   Markdown; no secret-pattern material is present (scanned before
   publication).

## Checks available but identified separately (not executed for this record)

- **Saved-model reapplication (no fitting)**:
  `code/verification/apply_agent_b_frozen_models.py` re-applies B's saved
  pipelines to `data/test_features/test_features.csv` and compares with the
  frozen probabilities (tolerance 1e-12). It requires B's pinned environment
  and was **not** executed; the historical delivery's own reapplication
  record (max deviation ≈ 2.6e-15) is in B's frozen records in Git history.
  The test features are released in this repository, so the check is
  executable by any reader with the pinned environment.
- **Agent A's evaluation wrapper** (adapted to the curated layout, now
  resolving its prepared-data input from the packaged recovered manifest
  `data/test_features/data_access_manifest.json`): runnable once the pinned
  A environment is supplied; **not** executed (it loads joblib models, which
  requires the historical library pins).
- **Agent C's audit scripts** (adapted to a repository-relative root):
  require the archived historical C workspace; **not** executed here. Their
  delivered outputs are the retained results under `results/audit/`.
- **Fitting reruns**: none performed — not by C historically (a07), not here.
- **Raw-data/feature reconstruction** (C's historical a02/a03-type checks):
  not rerun in this packaging; the original raw files in `data/raw/` are
  byte-identical to the sources used throughout the study.
- **Cross-platform execution**: the materializer's platform-safe file
  writing was exercised on Windows only; Linux/macOS behaviour is
  code-inspected, not executed.

## Supervision, scripted checks and personal recomputation

The supervised workflow was conducted step by step under researcher review
and authorization (decision log with verbatim authorizations,
`results/workflow/decisions.md`; its closure records the researcher's
confirmation that three report claims were manually checked, with no separate
evidence file for that check — the distinction is kept in
[`ERROR_ANALYSIS.md`](../../ERROR_ANALYSIS.md) and the reflection). The checks
listed in this record are script-executed packaging checks; they are not
independent human numerical verification and do not substitute for one.
