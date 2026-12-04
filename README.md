# AI Agents for Financial Risk Assessment
## Can the VIX provide early warning signals of significant S&P 500 losses?

**Carolina Vittoria Beltrami | 20595 Business Analytics | Individual AI Project**

This project studies VIX-based S&P 500 loss-probability forecasts and the reliability of AI-assisted analysis. A supervised workflow and two autonomous analysts address the same question; a critical auditor examines methods, results and possible errors.

**Main conclusion:** workflow and Agent A provide partial primary evidence against frequency benchmarks. No run confirms the incremental contribution of the specified VIX features over the matched S&P-only control. Agent B's Model 3 does not pass its three primary comparisons.

## Submission guide

| Required item | Open here |
|---|---|
| README and analysis overview | This page: design, results, figures and navigation |
| One-page reflection | [REFLECTION.pdf](REFLECTION.pdf), with [editable Markdown](REFLECTION.md) |
| Error analysis | [ERROR_ANALYSIS.md](ERROR_ANALYSIS.md) |
| Agent code | [code/README.md](code/README.md) |
| Original agent prompts | [prompts/README.md](prompts/README.md) |

**Recommended reading:** this page → reflection → error analysis. Use the code and prompt guides for implementation and experimental setup, and `results/` for the underlying numerical evidence.

## Agent prompts and code

| Component | Original prompt records | Implementation |
|---|---|---|
| Supervised workflow | [workflow.md](prompts/workflow.md) | [code/workflow/](code/workflow/) |
| Autonomous Agent A | [agent_a.md](prompts/agent_a.md) | [code/agent_a/](code/agent_a/) |
| Autonomous Agent B | [agent_b.md](prompts/agent_b.md) | [code/agent_b/](code/agent_b/) |
| Critical Agent C | [agent_c.md](prompts/agent_c.md) | [code/agent_c/](code/agent_c/) |

Prompts are verbatim extracts from available original session records, with source locators, dates/IDs where available and explicit completeness limits. They are not prompts reconstructed after observing the results. Standing operating instructions are identified in the [protocol guide](protocol/README.md). User prompts, permanent instructions and generated Python code are different parts of the setup.

The workflow involved step-by-step researcher review and authorization. A and B took permitted analytical decisions autonomously, with researcher-controlled evaluation and delivery stages. The language model directed work; statistical estimators generated probabilities. Documented supervision is distinct from a separately evidenced personal numerical recomputation; the available manual-check confirmation and its limits are described in the error analysis and reflection.

## Research design

At the close of trading session `t`, predict whether `Close(t+1)/Close(t) - 1 <= -0.02`. The threshold is inclusive and `t+1` is the next S&P 500 trading session. Splits follow **outcome date**.

| Partition | Outcome years | Eligible observations | Events at -2% |
|---|---|---:|---:|
| Training | 2000–2015 | 4,004 | 189 |
| Validation | 2016–2020 | 1,259 | 50 |
| Test | 2021–2025 | 1,255 | 40 |

Model 1 uses the VIX level. Model 3 uses VIX level, proportional change and relative level against its trailing 20-observation mean, plus S&P return and trailing 20-return sample standard deviation. S&P-only uses the latter two features with a matched algorithm family. Fixed and expanding event-frequency forecasts provide additional benchmarks. All forecasts share the eligible dates.

The original data are S&P 500 price-index observations from Yahoo Finance/yfinance and VIX observations from Cboe, preserved in `data/raw/`. The supplied `sp500.xls` is CSV text with multiple header rows. VIX history before 2000 can initialize features; 2026 observations are excluded from the predictive analysis. The VIX is not itself a loss probability.

The prescribed paired moving-block bootstrap uses 20-session overlapping blocks, 2,000 draws and seed `20595`. The plots display the saved intervals; they do not rerun or change the tests.

The workflow uses logistic regression. A's primary models are uncalibrated random forests. B's primary Model 3 is isotonic-calibrated. Workflow/A retain training-only final fits; B declares a training-plus-validation refit. Its validation diagnostics came from training-only fits before that final refit.

## Results at a glance

### 1. The primary financial result is partial or unsupported, not a confirmed VIX advantage

The test period is **2021–2025: 1,255 dates and 40 losses of at least 2%**, an event frequency of **3.19%**. All forecasts use the same test dates.

| Run | Model 3 Brier | vs fixed | vs expanding | vs S&P-only | H1 interpretation |
|---|---:|---|---|---|---|
| Workflow | 0.03010620 | PASS | PASS | FAIL | Partial evidence |
| Agent A | 0.02966676 | PASS | PASS | FAIL | Partial evidence |
| Agent B | 0.03049968 | FAIL | FAIL | FAIL | Not supported |

The Brier Score is the mean squared error of the predicted probabilities; **lower is better**. It is not classification accuracy or a financial return. Fixed and expanding benchmark Brier Scores are 0.03109167 and 0.03101003, respectively. Full metrics for Model 1, Model 3 and the controls are available in the [saved metric table](results/audit/saved_metrics.csv).

![Primary Model 3 paired Brier improvements with saved 95% intervals: workflow and A pass both frequency comparisons; all three runs fail the incremental S&P-only comparison.](assets/figures/primary_brier_improvement.png)

**How to read the figure.** Each dot is `Delta_BS = BS(benchmark) - BS(Model 3)` within that run. Positive values favor Model 3. The vertical lines are the saved 95% paired moving-block bootstrap intervals. A comparison passes only when the improvement and the interval's lower endpoint are strictly positive. Strong support for H1 requires all three comparisons to pass, in the order shown. Some but not all passing gives partial evidence.

The rightmost comparison group is decisive for the **additional value of VIX information beyond the included S&P features**: all three intervals include zero. The first two comparison groups show an advantage over simpler frequency forecasts for workflow and A, but that is a different claim. These are not confidence intervals for differences between agents. The axis multiplies Brier differences by 1,000 for readability; it does not show probability percentage points or returns.

### 2. Robustness checks do not confirm the incremental claim

![Saved Model 3-versus-S&P-only Brier improvements at -1.5%, -2% and -3% loss thresholds; all nine fail the improvement criterion, and B's -3% interval is entirely negative.](assets/figures/incremental_vix_robustness.png)

The same incremental comparison fails at all three thresholds in all three runs. At -3%, B's interval lies entirely below zero: the saved procedure favors the S&P-only benchmark for that fitted pipeline. This is stronger than merely failing to demonstrate a positive improvement, but it remains conditional on a sample containing only 11 extreme events.

The alternative thresholds were pre-specified robustness checks. They do not replace the primary -2% target. **Do not compare absolute Brier levels across thresholds:** event prevalence changes. The figure compares paired improvements, using the same display scale and the original intervals. All 63 prescribed comparisons, including Model 1 and S&P-only versus frequency benchmarks, are retained in the [saved comparison table](results/audit/saved_comparisons.csv).

### 3. The highest-risk groups have event frequencies above the test average

![Primary Model 3 calibration in validation-defined risk groups: predicted probabilities and observed frequencies differ, group sizes vary, and B's second group is empty.](assets/figures/primary_model3_calibration.png)

Each point represents a non-empty group defined by cut points frozen from **validation** probabilities. Marker area reflects group size; G1–G5 are model-specific groups, not equal-sized test quintiles. The diagonal represents equality of mean predicted probability and observed frequency. These are descriptive estimates, without bin-level uncertainty intervals or a formal calibration test.

For the highest-risk group, G5:

| Run | G5 observations | Mean forecast | Observed event frequency | Events in G5 |
|---|---:|---:|---:|---:|
| Workflow | 299 | 6.29% | 8.36% | 25 / 40 |
| Agent A | 279 | 9.62% | 9.32% | 26 / 40 |
| Agent B | 174 | 12.32% | 9.77% | 17 / 40 |

All three G5 event frequencies exceed the overall 3.19% test frequency. However, the models use different cut points and group sizes, so this table is not an agent ranking or a comparison at a common operating threshold. The workflow underestimates the observed frequency in this group; A and B overestimate it. B's G2 is empty because frozen cut points coincide; groups were not redefined using test outcomes. Small or zero-event groups do not identify a true risk of exactly zero.

The [plotted group data](results/audit/model3_risk_groups.csv) use A's corrected diagnostic table. No new fitting, calibration or test rebinning was performed for this README.


## What went wrong and what was checked

The error analysis traces implementation, diagnostic and reporting episodes: A's risk-bin boundary convention; B's development benchmark and serialization repairs; B's F1 handling of tied probabilities; and C's withdrawn validation criticism and incorrect result transcription. It distinguishes effects on forecasts, diagnostics and communication.

The current audit records are indexed in [results/audit/README.md](results/audit/README.md). The final bias matrix records 38 no-identifiable, 13 not-assessable and one suspected classification (B09 for C), with no supported attribution. These are retrospective coverage judgements, not independent experiments or bias prevalence estimates.

Current conclusions incorporate the final S1 corrections. A's S&P-only control fails its frequency comparisons at -2% and -1.5%; the workflow has three non-Model-3 passing comparisons at -3%. The consolidated table covers all 63 prescribed comparisons. Selected before/after evidence supporting the error analysis is indexed in [results/error_evidence/INDEX.md](results/error_evidence/INDEX.md), rather than duplicated intermediate reports.

## Repository map

| Location | Purpose |
|---|---|
| `README.md`, `REFLECTION.pdf`, `ERROR_ANALYSIS.md` | Main professor-facing documents |
| `code/` | Final analytical/audit code, dependency files, verification and reporting tools |
| `prompts/` | Readable original prompt extracts and their provenance |
| `protocol/` | Research rules, permanent agent instructions, data dictionary and audit definitions |
| `data/` | Original sources and inputs necessary to reproduce the delivered work |
| `results/` | Frozen forecasts, final metrics, models, audit and selected error evidence |
| `assets/figures/` | Figures embedded in this page |

The delivered structure consolidates inputs after analysis; it does not recreate historical access restrictions. Intermediate Word reports, redundant ZIPs and duplicate project snapshots are not required to read the final study. The short verification/provenance record is under `results/verification/`.

## Verification and reproduction

The [code guide](code/README.md) gives working directories, environment setup and entry points for each component. To verify saved numerical results from the repository root, using Python 3.10 or later and a **new** output directory:

```bash
python code/verification/verify_saved_results.py --repo-root . --output-dir local_checks/reader_check
```

This check recomputes 45 Brier Scores and reconciles 63 comparison rows. It is not a model-fitting rerun or proof of historical isolation. Original-prediction verification, raw-data checks, interval recomputation and fitting are separate operations and must be identified as such.

Regenerate the reporting figures with the documented plotting dependency:

```bash
python code/reporting/build_readme_figures.py --project-root .
```

The [verification record](results/verification/README.md) states what was actually executed and its limits. [SOURCES.csv](results/verification/SOURCES.csv) maps retained files to original sources and records packaging adaptations. Generated local checks are not part of the frozen results.

## Limits

The study concerns one financial problem and few runs. Rare events, crisis clustering and validation-based selection limit inference; bootstrap uncertainty is conditional on fitted models. Differences in search, calibration, refitting, LLM and researcher intervention do not identify a causal autonomy/LLM effect or an agent winner.

The record does not establish complete historical blinding, isolation, transcripts or provider-call logs. C did not execute its a07 full fitting rerun. Documented human supervision is retained without claiming a personally recomputed headline score not separately evidenced. Improved probability forecasts do not establish trading profitability or a causal VIX effect.

The Blackboard ZIP must represent the same final Git commit as the public repository, including code, data and evidence—not only these main documents.
