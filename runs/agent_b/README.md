# Agent B — VIX-based early warning of next-day S&P 500 losses

Private research repository for the **independent autonomous run of Agent B** in
the Business Analytics individual project *"Can the VIX provide early warning
signals of significant S&P 500 losses?"* (protocol `plan.md` v3.0).

This repository is a **delivery and verification package**, not a new analysis.
It contains the frozen Agent B project, the researcher's independent evaluation,
the raw market files used for reproduction, the original Word report, and the
scripts that re-check the published numbers from a fresh checkout. No model was
fitted, selected, recalibrated or thresholded while this package was assembled.

> **Sintesi (IT).** Questo repository privato pubblica la corsa autonoma di
> Agent B, la valutazione indipendente del ricercatore e gli strumenti di
> riproduzione. Al test (1.255 osservazioni, 40 eventi a −2%) Model 3 **non**
> supera nessuno dei tre confronti primari: **H1 non è supportata** dal criterio
> pre-specificato. Model 1 supera solo la frequenza fissa. A −1,5% (82 eventi)
> i miglioramenti di Model 3 non sono confermati dal bootstrap primario; a −3%
> (11 eventi) Model 3 è peggiore dei tre benchmark.

---

## 1. Research question and target

At the close of trading session `t`, estimate the probability of a significant
loss on the **next S&P 500 session** `t+1`:

```
r_(t+1) = P_(t+1) / P_t - 1
y_(t+1) = 1 if r_(t+1) <= -0.02   (inclusive 2% loss), else 0
```

`feature_date = t`, `outcome_date = t+1`, returns in decimals. Only information
timestamped at or before `t` is used. This is a retrospective assessment of risk
probabilities — not a trading strategy and not a causal study.

The primary metric is the **Brier score** (lower is better).

## 2. Data, common sample and chronological splits

Raw sources (read-only, reproduced under `delivery/researcher_raw/`):

| File | Content | SHA-256 |
|---|---|---|
| `sp500.xls` | S&P 500 (`^GSPC`) daily closes, CSV text behind an `.xls` name, multi-row header | `CDF569FF…F58958` |
| `VIX_History.csv` | Cboe VIX daily closes (1990 onward; pre-2000 used only as historical input) | `89D2C4F6…B2F0B7` |

Splits are assigned by **`outcome_date`**, never by `feature_date`:

| Partition | Outcome dates | Use |
|---|---|---|
| Train | 2000-01-01 … 2015-12-31 | fit |
| Validation | 2016-01-01 … 2020-12-31 | select methods, hyperparameters, calibration, alert thresholds |
| Test | 2021-01-01 … 2025-12-31 | one final evaluation after freezing |

A single **mandatory common sample** requires an observable target and all five
Model 3 features, so every model and both benchmarks use the same dates:
train **4,004**, validation **1,259**, test **1,255** rows.

## 3. Feature sets and benchmarks

| Label | Predictors |
|---|---|
| **Model 1** (VIX-only) | `vix_close_t` |
| **Model 3** (VIX + market) | `vix_close_t`, `vix_change_t`, `vix_relative20_t`, `sp500_return_t`, `sp500_realized_vol20_t` |
| **S&P-only control** | `sp500_return_t`, `sp500_realized_vol20_t` |

`vix_relative20_t` is the VIX close relative to the mean of the last 20 observed
VIX sessions; `sp500_realized_vol20_t` is the sample SD (`ddof=1`) of the last 20
S&P 500 daily returns, **not annualised**. No imputation, no centred windows, no
look-ahead.

Benchmarks:

* **A — fixed frequency:** constant training-only event rate (0.0472028 at −2%).
* **B — expanding frequency:** event rate from all common-sample outcomes with
  `outcome_date <= t`; updated only after an outcome becomes observable. It is
  computed by the independent evaluator, not exposed during modelling.

## 4. Model selection, calibration and final refit

Three permitted families were searched on a fixed grid of eight configurations
each (logistic regression with L2, random forest, histogram gradient boosting):
24 candidates for Model 1 and 24 for Model 3 per threshold. The S&P-only control
was restricted to Model 3's selected family (8 candidates), so it is
**algorithm-matched** to Model 3. Selection used **validation Brier only**, ties
broken by average precision, then by lower structural complexity.

Calibration (`none`, Platt, isotonic) was a separate subsequent step, fitted on
expanding-window out-of-fold training predictions and compared on the same
validation Brier rule. Every validation number in the analyst report comes from
the **train-only** fit.

Selected configurations (`delivery/frozen/bundle/results/agent_b/pipeline_config.json`):

| Threshold | Model 1 | Model 3 | S&P-only | Calibration |
|---|---|---|---|---|
| −2.0% | RF depth 6, leaf 20 | RF depth 6, leaf 20 | RF depth 6, leaf 5 | Model 3 isotonic; others none |
| −1.5% | RF depth 6, leaf 20 | RF depth 6, leaf 20 | RF depth 6, leaf 5 | none |
| −3.0% | RF depth 6, leaf 5 | HGB 7 leaves, lr 0.10, L2 0 | HGB 7 leaves, lr 0.05, L2 1.0 | none |

The **frozen pipelines** refit the selected configuration on **train +
validation** with frozen hyperparameters, and refit the calibrator on out-of-fold
predictions over train + validation. This refit was declared and frozen **before**
the test features were released.

## 5. Separation of development, frozen prediction and evaluation

| Stage | Owner | Evidence |
|---|---|---|
| 1. Development and validation | Agent B (autonomous) | `delivery/frozen/bundle/results/agent_b/report.md`, `decisions.md` |
| 2. Code/model/config freeze | Researcher | `delivery/frozen/freeze_manifest.json` (190 files) |
| 3. Test feature release | Researcher | `delivery/frozen/controlled_test_inputs/release_record.json` |
| 4. Frozen test prediction | Frozen pipeline, no refit | `delivery/frozen/frozen_predictions/*/predictions_frozen.csv` |
| 5. Independent evaluation | Researcher, outside analyst control | `delivery/evaluation/` (87 files) |
| 6. Closeout and archive | Researcher | `delivery/researcher_records/`, external `closeout_receipt.json` |

The analyst never received test outcomes; the evaluator reconstructed them from
the raw files. A file hash proves a file did not change after freezing; it does
**not** prove that test outcomes were never seen. See
[`PROVENANCE.md`](PROVENANCE.md) for the exact hash chain and its limits.

## 6. Environment

The frozen run used Python **3.12.16** with `numpy 2.5.4`, `pandas 3.1.1`,
`scikit-learn 1.9.1`, `matplotlib 3.11.2`, `statsmodels 0.15.0`, `scipy 1.18.1`,
`joblib 1.6.0`. The root `pyproject.toml` and `uv.lock` are the frozen files, so:

```powershell
uv sync --frozen --python 3.12.16
```

resolves exactly that environment. See [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## 7. Repository layout

```
delivery/                     # the 331-file delivery, byte-identical
  delivery_inventory.csv      # path, sha256, bytes for every delivered file
  frozen/                     # bundle, freeze manifest, released test features,
                              #   frozen predictions and their logs
  evaluation/                 # independent evaluation: inputs, tools, logs,
                              #   metrics, bootstrap, risk bins, figures
  researcher_raw/             # sp500.xls and VIX_History.csv used for labels
  documentation/              # original Word report and verification notes
  researcher_records/         # run manifests and closeout staging record
scripts/                      # new, delivery-relative reproduction entrypoints
docs/                         # generated results snapshot + publication update
```

The historical scripts inside `delivery/frozen/bundle/src/agent_b/` are preserved
untouched. They resolve paths relative to their own location and write into the
frozen tree, so they are **not** used for reproduction here. The `scripts/`
entrypoints read the delivery and write only to a new `verification_output/`
directory.

## 8. Reproduction (from the repository root)

```powershell
uv sync --frozen --python 3.12.16

python scripts\verify_delivery.py --output verification_output\check1
python scripts\reproduce_evaluation.py --output verification_output\check2
python scripts\apply_frozen_models.py --output verification_output\check3
python scripts\summarise_results.py
```

`reproduce_evaluation.py` rebuilds labels from the raw files, recomputes both
benchmarks, all metrics, the block-20 bootstrap and the exploratory blocks 10/40,
the alert diagnostics and the risk bins, and compares every number with the
delivered CSVs. `apply_frozen_models.py` loads the saved models and scores the
released features **without fitting**. Details, tolerances and expected output
are in [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## 9. Primary results (−2%, 1,255 test observations, 40 events)

Source: `delivery/evaluation/primary/metrics.csv` and
`delivery/evaluation/primary/confirmatory_tests.csv`; snapshot in
`docs/results_summary.csv`.

| Forecast | Brier | Δ vs fixed | Δ vs expanding | Δ vs S&P-only |
|---|---|---|---|---|
| Fixed frequency (A) | 0.03109167077594069 | — | — | — |
| Expanding frequency (B) | 0.03101002599493387 | — | — | — |
| S&P-only | 0.03015982795048650 | +0.000932 (CI −0.000316 … +0.002307) | +0.000850 (CI −0.000446 … +0.002268) | — |
| **Model 1** | 0.03010555449882707 | **+0.000986 (CI +0.000033 … +0.002045) ✓** | +0.000904 (CI −0.000066 … +0.001989) | — |
| **Model 3** | 0.03049967927036747 | +0.000592 (CI −0.000752 … +0.002001) | +0.000510 (CI −0.000836 … +0.001964) | −0.000340 (CI −0.001514 … +0.000778) |

**Decision (pre-specified rule: Model 3 must pass all three paired comparisons
in order).** Model 3 passes **none** of the three primary comparisons, so
**H1 is not supported**. Model 1 passes **only** the comparison against the
fixed-frequency benchmark. See `docs/h1_decision.json`.

Calibration figures: `delivery/evaluation/primary/figures/calibration_p_*.png`.
Risk-bin table: `delivery/evaluation/primary/risk_bins.csv`. Alert diagnostics at
the frozen validation thresholds: `delivery/evaluation/primary/alert_diagnostics.csv`.

## 10. Robustness thresholds

| Threshold | Test events | Model 3 Brier | Best benchmark | Outcome |
|---|---|---|---|---|
| −1.5% | 82 | 0.05936043 | 0.06063966 (S&P-only) | Point improvements, but **all primary bootstrap intervals include zero** — not confirmed |
| −3.0% | 11 | 0.01046905 | 0.00874023 (fixed) | Model 3 is **worse than all three benchmarks**, with improvement intervals **entirely negative** |

Sources: `delivery/evaluation/thr_1p5/`, `delivery/evaluation/thr_3p0/`.

At −3% only 11 events occur; the result is dominated by event sparsity and must
not be read as a stable negative finding about VIX information.

## 11. Maintenance and documentation limits

* A researcher-requested **pre-freeze maintenance** on 2026-11-19 recomputed the
  alert-threshold diagnostics with a tie-safe rule. Predictions, models and
  metrics were unchanged (identical SHA-256 before/after). Recorded in
  `delivery/frozen/bundle/results/agent_b/prefreeze_maintenance/20261119T183254/`
  and in `alert_threshold_frozen.json` under `recomputation`.
* The human run manifest was updated at closeout by **appending** a researcher
  note. The original byte prefix is preserved; the pre-closeout copy is
  `delivery/researcher_records/run_manifest_before_closeout.md`.
* `plan.md` inside the frozen bundle contains literal escape characters (`\#`,
  `\*\*`) and mojibake in some dashes, inherited from the original authoring
  pipeline. It is preserved byte-for-byte and **not** corrected here.
* The Word report `delivery/documentation/Report_Agent_B_procedimento_risultati.docx`
  is the **historical** document. The publication update in
  `docs/PUBLICATION_UPDATE.md` (and `.docx`) is a separate, later document.
* Not every internal model-provider call or filesystem-isolation property is
  demonstrated. See the limitations section of `PROVENANCE.md`.

## 12. What is not claimed

* No causal effect of the VIX on S&P 500 losses.
* No trading profitability, execution feasibility or transaction-cost analysis.
* No general claim that the VIX contains no information. The test shows that the
  pre-specified Model 3 procedure did not beat its benchmarks under the frozen
  decision rule, at these thresholds, on this sample.
* No claim of complete blinding or of a formally proven sandbox.
