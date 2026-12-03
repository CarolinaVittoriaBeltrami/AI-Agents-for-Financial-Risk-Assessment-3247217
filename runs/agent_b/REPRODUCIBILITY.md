# Reproduction guide

All commands run **from the repository root** and use only relative paths. No
absolute path from the original researcher machine is required.

## 1. Prerequisites

* Windows with PowerShell, or any OS with `uv` and a Python 3.12 interpreter.
* [`uv`](https://docs.astral.sh/uv/) (the environment is resolved from the
  committed `uv.lock`).
* About 150 MB of free space for the environment and outputs.

The frozen run used Python 3.12.16. The lock file also supports 3.11 and 3.13;
reproducing with another minor version is allowed but is **not** the frozen
environment and must be reported as a limitation.

## 2. Create the environment

```powershell
uv sync --frozen --python 3.12.16
```

This installs the exact locked versions: `numpy 2.5.4`, `pandas 3.1.1`,
`scikit-learn 1.9.1`, `matplotlib 3.11.2`, `statsmodels 0.15.0`,
`scipy 1.18.1`, `joblib 1.6.0`.

> If a local security policy blocks the interpreter inside `.venv`, point `uv`
> at an unblocked managed interpreter (`uv python install 3.12.16`) and recreate
> the environment. This is a machine policy issue, not a repository defect.

## 3. Run the checks

Each command writes into its own new directory; nothing in `delivery/` is
modified.

```powershell
python scripts\verify_delivery.py     --output verification_output\delivery
python scripts\reproduce_evaluation.py --output verification_output\evaluation
python scripts\apply_frozen_models.py  --output verification_output\models
python scripts\summarise_results.py
```

`summarise_results.py` rewrites `docs/results_summary.csv` and
`docs/h1_decision.json` deterministically; it does not change `delivery/`.

### 3.1 `verify_delivery.py` — inventory integrity

Checks every one of the **331** rows of `delivery/delivery_inventory.csv`
(SHA-256 and byte size), confirms there is no extra file, and optionally hashes
the original closeout archive:

```powershell
python scripts\verify_delivery.py --output verification_output\delivery `
  --archive path\to\agent_b_delivery_20261122_091105_245.zip `
  --expected-archive-sha256 29989ACA386F649C29AF5E69FE6173128116F4D69938A6535BC682187C81C176
```

Expected: `matched_ok = 331`, no mismatch, archive match `True`.

### 3.2 `reproduce_evaluation.py` — evaluation reproduction (checks A and C)

For each threshold the script independently:

1. rebuilds the common sample and the target from `delivery/researcher_raw/`
   (21 consecutive S&P closes, 20 VIX closes, same-date VIX, observable next
   session);
2. rebuilds the fixed and expanding frequency benchmarks;
3. recomputes Brier, average precision, ROC-AUC and mean probability;
4. recomputes the paired moving-block bootstrap (block 20, 2,000 draws, seed
   20595) and the exploratory blocks 10 and 40;
5. recomputes alert diagnostics at the frozen validation thresholds;
6. recomputes validation risk-bin cut points, verifies the frozen per-row bin
   assignments and the aggregate test risk-bin table;
7. compares every value with `delivery/evaluation/<case>/`.

### 3.3 `apply_frozen_models.py` — saved-model application (check B)

Loads the six joblib artefacts, confirms each is already fitted and that its
feature list matches the frozen configuration, then calls `predict_proba` plus
the stored calibrator on
`delivery/frozen/controlled_test_inputs/test_features.csv`. It performs **no**
fitting and compares the result with
`delivery/frozen/frozen_predictions/<case>/predictions_frozen.csv`, including the
frozen risk-bin assignment.

## 4. Tolerances

| Group | Tolerance | Why |
|---|---|---|
| Labels, dates, row counts, bin membership | exact | integers and strings |
| Probabilities from delivered CSVs | `1e-15` | the evaluated CSVs print 16 significant digits |
| Metrics, bootstrap endpoints, alert scores, risk-bin statistics | `1e-12` | floating-point summation order |
| Re-applied saved models vs frozen probabilities | `1e-12` | see below |

**Numerical equivalence is not file identity.** Re-applying a saved
`RandomForest` is not bit-reproducible: `predict_proba` varies by about `3e-17`
between two calls in the same process (threaded summation order), and the
isotonic calibrator has local slopes up to about 840, which amplifies a
last-bit difference to about `3e-15` in the probability. The measured maximum
deviation is reported in `verification_output\models\model_application.json`
(per column); the tolerance is `1e-12` and the result is described as numerical
equivalence, never as byte-identical output.

## 5. Expected outcome

All four scripts exit with code `0` and print `PASSED: True` / `OVERALL PASSED: True`.
Typical maximum absolute deviations on the frozen environment:

| Group | max absolute deviation |
|---|---|
| Evaluated predictions | `5.6e-17` |
| Metrics | `1.4e-17` |
| Confirmatory bootstrap | `2.8e-17` |
| Exploratory blocks | `0` |
| Alert diagnostics | `0` |
| Validation cut points | `1.4e-17` |
| Aggregate risk bins | `2.8e-17` |
| Re-applied models (worst column, isotonic) | `2.6e-15` |

## 6. Verifying that published files are unchanged

```powershell
python scripts\verify_delivery.py --output verification_output\after_clone
```

A clone must reproduce all 331 hashes. This works because `.gitattributes`
contains `* -text`, which disables line-ending normalisation and EOL conversion
for every path. Do not remove that line, and do not add `core.autocrlf=true` to
this repository.

## 7. What the reproduction does **not** cover

* It does not re-run model **selection** or the 24/8 candidate search; that would
  be a new analysis and is deliberately excluded.
* It does not re-fit on train + validation; it only applies the saved artefacts.
* It does not regenerate the calibration figures (matplotlib output is not
  bit-stable). The delivered PNGs are kept as evidence.
* It does not prove that test outcomes were never visible to the analyst. That is
  an access-control claim, documented in `PROVENANCE.md`.
