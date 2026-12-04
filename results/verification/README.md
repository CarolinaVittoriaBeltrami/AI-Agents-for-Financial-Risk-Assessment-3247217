# Verification record — curated submission (2026-12-04)

This is the concise final verification record for this package. It states
what was actually executed, the results, and what each check does and does
not establish. Complete historical verification evidence (the original
document-preparation checks, earlier full-tree verifier outputs, Agent A's
and B's historical verification records) remains in this repository's Git
history (commits up to `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`) and in the
researcher's external local backup.

## Checks executed on this package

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

3. **Reporting-figure regeneration** —
   `code/reporting/build_readme_figures.py --project-root . --results-dir
   results`: all three README figures (PNG + SVG) regenerate from
   `results/audit/`; the packaged `saved_metrics.csv` and
   `model3_risk_groups.csv` values equal the previously delivered reporting
   copies (only recorded provenance columns reference the new layout). No
   interval, threshold or decision value was recomputed.

4. **Hash manifest** — `results/verification/manifest.sha256` covers every
   tracked file; after any content change the manifest is regenerated. The
   manifest does not contain its own hash; its SHA-256 is recorded in the
   external delivery receipt. Byte-identity of every copied frozen artifact
   against its original was verified at assembly time (per-file hashes also
   recorded in SOURCES.csv).

5. **Document checks** — all README links and image paths resolve inside the
   repository; the REFLECTION PDF is exactly one page and matches the
   Markdown; no secret-pattern material is present (scanned before
   publication).

## Checks available but identified separately (not executed for this record)

- **Saved-model reapplication (no fitting)**:
  `code/verification/apply_agent_b_frozen_models.py` re-applies B's saved
  pipelines to `data/test_features/test_features.csv` and compares with the
  frozen probabilities (tolerance 1e-12). It requires B's pinned environment
  and was **not** executed during packaging; the historical delivery's own
  reapplication record (50 checks, max deviation ≈ 2.6e-15) remains in B's
  frozen records in the Git history. The test features are released in this
  repository, so the check is executable by any reader with the pinned
  environment.
- **Fitting reruns**: none performed — not by C historically (a07), not here.
- **Raw-data/feature reconstruction** (C's historical a02/a03-type checks):
  not rerun in this packaging; the original raw files in `data/raw/` are
  byte-identical to the sources used throughout the study.

## Supervision, scripted checks and personal recomputation

The supervised workflow was conducted step by step under researcher review
and authorization (decision log with verbatim authorizations,
`results/workflow/decisions.md`; its closure records the researcher's
confirmation that three report claims were manually checked, with no separate
evidence file for that check — the distinction is kept in
[`ERROR_ANALYSIS.md`](../../ERROR_ANALYSIS.md) and the reflection). The checks
listed in this record are script-executed packaging checks; they are not
independent human numerical verification and do not substitute for one.
