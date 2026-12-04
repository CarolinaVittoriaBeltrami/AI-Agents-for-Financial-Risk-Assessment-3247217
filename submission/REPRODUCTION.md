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
python submission/verify_saved_results.py --repo-root . --output-dir replay/reviewer_check
```

- **Output:** `replay/reviewer_check/` (created fresh; the script refuses an
  existing directory). **Each execution needs a new destination** — rerunning
  requires a different directory name, for example `replay/reviewer_check_2`.
- The committed directory `replay/final_saved_results_check/` is the
  **historical assembly-time output** of this repository's first publication
  (see `submission/VERIFICATION.md`); it is retained as evidence and cannot be
  reused as an output directory.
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

## 3. Agent snapshot checks — corrected reviewer instructions

The snapshots under `runs/` keep their historical documentation unchanged.
The corrected instructions below were written at consolidation time, outside
the snapshots, and are the ones to follow inside this repository.

### Agent A (`runs/agent_a/`)

Working directory: the snapshot root `runs/agent_a/`. Interpreter: **Python
3.12, standard library only** — these integrity checks need no package
installation. All output directories must be fresh and **separate**:

```bash
cd runs/agent_a
python tools/verify_artifacts.py                                    # no output directory; hash verification only
python tools/reproduce_evaluation.py --output verification_output/evaluation   # fresh dir 1
python tools/verify_corrected_diagnostics.py --output verification_output/diagnostics  # fresh dir 2
python tools/run_checks.py                                          # runs all three, creating its own fresh directories
```

The snapshot README's examples reused one `verification_run` directory for
two different scripts; the verifier refuses an existing output directory, so
use distinct fresh destinations as shown. The frozen pipelines were produced
with the exact pins in `runs/agent_a/environment/uv.lock` (Python 3.12.16,
numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, joblib 1.6.0, matplotlib
3.11.2); recreating that environment is only needed to re-apply the saved
pipelines, which the historical delivery does not distribute test features
for. Regenerating predictions requires the researcher-held
`test_features.csv` and is not possible from this repository.

**Known metadata discrepancy (documented, not repaired in history):** Agent
A's `submission_manifest.csv` lists `.gitignore`, which was omitted from the
first assembly copy of the snapshot. The exact bytes exist in the pinned
source commit (`vix-agent-a@718e63b8…`) and were restored byte-identically in
this repository (see `PROVENANCE.md`); the historical manifest itself was not
modified. The four snapshot-root `.gitignore` files (workflow, A, B, C) were
restored in the same repair. This is Git metadata only — no model, result or
evaluation artifact was affected.

### Agent B (`runs/agent_b/`)

Working directory: the snapshot root `runs/agent_b/`. Environment from the
committed `uv.lock` (Python 3.12.16). **`uv sync` creates `.venv` but does not
activate it** for subsequent plain `python` calls; run the checks through
`uv run --frozen` or an explicitly activated interpreter:

```powershell
cd runs\agent_b
uv sync --frozen --python 3.12.16
uv run --frozen python scripts\verify_delivery.py     --output verification_output\delivery
uv run --frozen python scripts\reproduce_evaluation.py --output verification_output\evaluation
uv run --frozen python scripts\apply_frozen_models.py  --output verification_output\models
```

Each command requires its own fresh output directory (the frozen scripts
refuse existing ones). Alternatively, activate `.venv\Scripts\Activate.ps1`
first and use plain `python`.

**Inventory verifier and non-Windows systems.** The frozen
`runs/agent_b/scripts/verify_delivery.py` reads the backslash paths stored in
`delivery/delivery_inventory.csv` directly, so on Linux/macOS it can report
MISSING even for files that exist. The frozen verifier is preserved
unchanged; this repository adds a portable, clearly labelled wrapper that
performs the same 331-row inventory check with path normalization on every
platform:

```bash
python submission/verify_agent_b_delivery_portable.py --delivery-root runs/agent_b/delivery --output-dir ../verify_ab_portable
```

It is an inventory-integrity check only (hashes and sizes; no models, no
evaluation). Its recorded assembly-time result: 331/331 rows matched, 0
missing, 0 hash or size mismatches, passed (see `VERIFICATION.md`).

### Scope of each historical check type

| Check type | Where | What it establishes |
|---|---|---|
| Metric recomputation | `submission/verify_saved_results.py`; Agent A `tools/reproduce_evaluation.py`; Agent B `scripts/reproduce_evaluation.py` | Brier/metrics/bootstrap-row agreement from saved predictions (A and B wrappers also recompute their saved intervals from delivered inputs) |
| Saved-model reapplication (no fitting) | Agent B `scripts/apply_frozen_models.py` | Frozen pipelines reload and reproduce frozen probabilities within tolerance |
| Fitting reruns | Not performed | No refit, retraining or recalibration was performed anywhere in this consolidation; Agent C's historical a07 full fitting rerun was not performed and remains an open historical limitation |
| Inventory/hash integrity | Agent A `tools/verify_artifacts.py`; Agent B `verify_delivery.py` (or the portable wrapper above) | Frozen-bundle and delivery bytes match their manifests |

## 4. Document-preparation checks (historical, supplied)

The supplied `submission/check_c_table_against_archives.py` was the document
reviewer's check of the English tables against the archives at preparation
time. Its recorded outputs are `submission/DOCUMENT_NUMERICAL_CHECKS.json`,
`DOCUMENT_C_TABLE_CHECK.json`, `DOCUMENT_BUILD_CHECKS.json`,
`DOCUMENT_REVIEW.md` and `DOCUMENT_VERIFIED_COMPARISONS.csv`. They are
retained as historical review evidence and were **not** rerun against this
new remote; the current-repository checks are item 1 and item 4.

## 5. Assembly-time verification performed on this repository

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

## 6. Historical run environments (not rerun here)

Each run keeps its exact dependency files: `runs/workflow/pyproject.toml` and
`runs/workflow/uv.lock`, `runs/agent_b/pyproject.toml` and
`runs/agent_b/uv.lock`, and Agent A's environment records under
`runs/agent_a/environment/`. Recreating those historical environments is
documented in each run's own records. They were **not** recreated during this
assembly: no predictive pipeline was rerun, and no frozen prediction,
artifact or evaluation output was regenerated. Historical scripts containing
absolute Windows paths were preserved unmodified; see each snapshot's
`ARCHIVE_NOTES.md` / `README.md` for the original execution context.
