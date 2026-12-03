# Reproduction

This file gives the exact working commands for every check that can be
re-run from this repository, the dependency versions involved, the output
directories each check creates, and the scope of each check. All commands are
run from the repository root. Paths are shown as used on Windows; on other
systems only the path separators change. Cross-platform reproducibility was
**not** verified; the historical artifacts were produced and checked on
Windows.

## 1. Verify the saved analytical outputs (metric recomputation)

Requires Python 3.10 or later (assembly checks used CPython 3.14.6,
Anaconda distribution). Standard library only; no packages are installed.

```bash
python submission/verify_saved_results.py --repo-root . --output-dir replay/final_saved_results_check
```

- **Output:** `replay/final_saved_results_check/` (created fresh; the script
  refuses an existing directory). During assembly this produced
  `verification_summary.json` and `verified_comparisons.csv`; those outputs
  are committed under `replay/final_saved_results_check/` as assembly-time
  evidence.
- **Scope:** recomputes 45 Brier Scores from the saved evaluated predictions
  under `evidence/results/`, reconciles all 63 comparison rows of C's
  consolidated table (`evidence/audit/S1_supplement_20261127_124513/outputs/
  b05_saved_comparisons_table.csv`), and checks schemas, ISO dates,
  chronological ordering, event counts, probability ranges, saved bootstrap
  settings and decision flags against the saved intervals. Tolerance is
  1e-12 absolute.
- **Not in scope (by design):** the bootstrap is not rerun, labels are not
  reconstructed from raw prices, no model is refitted or loaded, and no
  historical isolation, freeze timing or leakage claim is certified.
- **Assembly result (3 December 2026):** `status: passed`; 9 datasets,
  45 Brier Scores, 63 comparisons; max absolute Brier difference and
  comparison difference reported in the committed summary JSON.

To check the supplied archives directly instead of the extracted tree:

```bash
python submission/verify_saved_results.py --source-zip path\to\results.zip --output-dir replay\sourced_zip_check
```

`results.zip` must retain its `results/` member prefix. In that mode C's
consolidated table is reported as "not available in this input source" unless
the archive also contains it, because the archive being checked is the
results archive.

## 2. Regenerate the README figures and packaged data

Requires the pinned plotting environment (`requirements-figures.txt`;
Matplotlib 3.11.0 was used, standard `pip` install). This environment is
separate from the historical forecasting environments.

```bash
python -m pip install -r requirements-figures.txt
python scripts/build_readme_figures.py --project-root . --results-dir evidence/results
```

- **Output:** `assets/data/saved_metrics.csv`,
  `assets/data/saved_comparisons.csv`,
  `assets/data/primary_model3_risk_groups.csv`, `assets/data/README.md`
  (data notes with source hashes) and six figures
  (`assets/figures/*.png` + `*.svg`).
- **Without `--results-dir`**, the script reads the packaged CSVs and redraws
  the figures only.
- **Scope:** reporting only. Values are read from saved evidence; the script
  never refits, never reruns the bootstrap and never modifies
  `evidence/` or anything under `runs/`.

## 3. Document-preparation checks (historical, supplied)

The supplied `submission/check_c_table_against_archives.py` was the document
reviewer's check of the English tables against the archives at preparation
time. Its recorded outputs are `submission/DOCUMENT_NUMERICAL_CHECKS.json`,
`DOCUMENT_C_TABLE_CHECK.json`, `DOCUMENT_BUILD_CHECKS.json`,
`DOCUMENT_REVIEW.md` and `DOCUMENT_VERIFIED_COMPARISONS.csv`. They are
retained as historical review evidence and were **not** rerun against this
new remote; the current-repository checks are item 1 and item 4.

## 4. Assembly-time verification performed on this repository

Recorded with results in `submission/VERIFICATION.md`:

- the item-1 verifier run (committed under `replay/final_saved_results_check/`);
- re-application-free cross-checks of README tables against saved evidence;
- evidence-locator existence checks for every archive path cited in
  `ERROR_ANALYSIS.md`;
- README link and image-path checks;
- credential-pattern scan;
- file-size checks against hosting limits.

No fitting rerun, model reapplication or bias experiment was performed.
The historical a07 full fitting-pipeline rerun was not performed by C and was
not performed here; this remains a documented limitation.

## 5. Historical run environments (not rerun here)

Each run keeps its exact dependency files: `runs/workflow/pyproject.toml` and
`runs/workflow/uv.lock`, `runs/agent_b/pyproject.toml` and
`runs/agent_b/uv.lock`, and Agent A's environment records under
`runs/agent_a/environment/`. Recreating those historical environments is
documented in each run's own records. They were **not** recreated during this
assembly: no predictive pipeline was rerun, and no frozen prediction,
artifact or evaluation output was regenerated. Historical scripts containing
absolute Windows paths were preserved unmodified; see each snapshot's
`ARCHIVE_NOTES.md` / `README.md` for the original execution context.
