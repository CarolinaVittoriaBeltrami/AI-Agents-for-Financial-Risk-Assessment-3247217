# AI Agents for Financial Risk Assessment
## Can the VIX provide early warning signals of significant S&P 500 losses?

**Carolina Vittoria Beltrami | 20595 Business Analytics | Individual AI Project**

This project investigates a financial question and an analytical-process question: **does VIX information improve next-session loss-probability forecasts, and how should AI-generated analysis be verified?** A supervised workflow and two autonomous analysts address the same forecasting problem; a critical auditor examines their calculations, methods and conclusions.

**Main result:** no run establishes the incremental predictive value of the specified VIX features over the matched S&P-only control. Workflow and Agent A provide partial primary evidence against frequency benchmarks; Agent B's Model 3 does not pass the required primary comparisons. The project also documents errors in implementation, diagnostics and reporting, including errors made by the auditor.

[Submission guide](#submission-guide) · [Results](#results-at-a-glance) · [Code](#agent-code-and-repository-map) · [Verification](#verification-and-reproduction) · [Limitations](#evidence-authority-and-limitations)

## Submission guide

| Professor's requirement | Material in this repository |
|---|---|
| **Code of the agents** | [Workflow](runs/workflow/), [Agent A](runs/agent_a/), [Agent B](runs/agent_b/) and [Agent C](runs/agent_c/), including analytical/audit scripts, instructions and available configurations |
| **Clear README** | This page: research design, visual results, repository map and verification instructions |
| **Error analysis** | [ERROR_ANALYSIS.md](ERROR_ANALYSIS.md): what went wrong, how it was detected, corrections, demonstrated impact and unresolved limits |
| **One-page reflection** | [REFLECTION.pdf](REFLECTION.pdf), with editable text in [REFLECTION.md](REFLECTION.md) |

For detailed numerical results, read [RESULTS_SUMMARY.md](RESULTS_SUMMARY.md). Original sources and their provenance are indexed in `submission/SOURCE_MAP.csv`. The final repository combines materials that were separated during development; this combined layout does not represent the historical analysts' access permissions.

## Results at a glance

### 1. The primary financial result is partial or unsupported, not a confirmed VIX advantage

The test period is **2021–2025: 1,255 dates and 40 losses of at least 2%**, an event frequency of **3.19%**. All forecasts use the same test dates.

| Run | Model 3 Brier | vs fixed | vs expanding | vs S&P-only | H1 interpretation |
|---|---:|---|---|---|---|
| Workflow | 0.03010620 | PASS | PASS | FAIL | Partial evidence |
| Agent A | 0.02966676 | PASS | PASS | FAIL | Partial evidence |
| Agent B | 0.03049968 | FAIL | FAIL | FAIL | Not supported |

The Brier Score is the mean squared error of the predicted probabilities; **lower is better**. It is not classification accuracy or a financial return. Fixed and expanding benchmark Brier Scores are 0.03109167 and 0.03101003, respectively. Full metrics for Model 1, Model 3 and the controls are available in the results summary and [saved metric table](assets/data/saved_metrics.csv).

![Primary Model 3 paired Brier improvements with saved 95% intervals: workflow and A pass both frequency comparisons; all three runs fail the incremental S&P-only comparison.](assets/figures/primary_brier_improvement.png)

**How to read the figure.** Each dot is `Delta_BS = BS(benchmark) - BS(Model 3)` within that run. Positive values favor Model 3. The vertical lines are the saved 95% paired moving-block bootstrap intervals. A comparison passes only when the improvement and the interval's lower endpoint are strictly positive. Strong support for H1 requires all three comparisons to pass, in the order shown. Some but not all passing gives partial evidence.

The rightmost comparison group is decisive for the **additional value of VIX information beyond the included S&P features**: all three intervals include zero. The first two comparison groups show an advantage over simpler frequency forecasts for workflow and A, but that is a different claim. These are not confidence intervals for differences between agents. The axis multiplies Brier differences by 1,000 for readability; it does not show probability percentage points or returns.

### 2. Robustness checks do not confirm the incremental claim

![Saved Model 3-versus-S&P-only Brier improvements at -1.5%, -2% and -3% loss thresholds; all nine fail the improvement criterion, and B's -3% interval is entirely negative.](assets/figures/incremental_vix_robustness.png)

The same incremental comparison fails at all three thresholds in all three runs. At -3%, B's interval lies entirely below zero: the saved procedure favors the S&P-only benchmark for that fitted pipeline. This is stronger than merely failing to demonstrate a positive improvement, but it remains conditional on a sample containing only 11 extreme events.

The alternative thresholds were pre-specified robustness checks. They do not replace the primary -2% target. **Do not compare absolute Brier levels across thresholds:** event prevalence changes. The figure compares paired improvements, using the same display scale and the original intervals. All 63 prescribed comparisons, including Model 1 and S&P-only versus frequency benchmarks, are retained in the [saved comparison table](assets/data/saved_comparisons.csv).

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

The [plotted group data](assets/data/primary_model3_risk_groups.csv) use A's corrected diagnostic table. No new fitting, calibration or test rebinning was performed for this README.

## Research design

At the close of trading session `t`, estimate:

`P(Close(t+1) / Close(t) - 1 <= -0.02 | information available by t)`

The loss threshold is inclusive. `t+1` is the next S&P 500 trading session, not the next calendar day. Partition membership follows **outcome_date**, not feature_date.

| Partition | Outcome years | Eligible observations | Events at -2% | Use |
|---|---|---:|---:|---|
| Training | 2000–2015 | 4,004 | 189 | Fit models and training-only transformations |
| Validation | 2016–2020 | 1,259 | 50 | Select configurations, calibration and any alert thresholds |
| Test | 2021–2025 | 1,255 | 40 | Evaluate frozen forecasts |

The first eligible outcome is 2 February 2000. All models use a common eligibility mask requiring the target and all five Model 3 features. The first test outcome, 4 January 2021, uses features dated 31 December 2020.

| Forecast specification | Information used |
|---|---|
| Model 1 | Current VIX closing level |
| Model 3 | VIX level, proportional VIX change and VIX relative to its trailing 20-observation mean; S&P return and trailing 20-return sample standard deviation |
| S&P-only | The two S&P features from Model 3, with matched algorithm family |
| Fixed frequency | Event frequency in common-sample training data, held constant |
| Expanding frequency | Event frequency updated only with outcomes observable by the forecast date |

The sources are daily S&P 500 price-index observations from Yahoo Finance/yfinance and VIX observations from Cboe. `sp500.xls` is CSV text with multiple header rows. Genuine earlier VIX history may initialize features; observations in 2026 are excluded from the predictive analysis. The VIX is an implied-volatility index, not a direct probability of a loss.

The confirmatory intervals use paired squared-error differences, overlapping 20-session blocks, 2,000 resamples and seed `20595`. The plots display those saved intervals; they do not rerun or alter the procedure. Calibration and alert diagnostics do not replace the Brier-based decision rule.

## Human oversight and verification

The supervised workflow was conducted **step by step under human supervision**. The researcher reviewed each proposal, made or approved the substantive decisions and authorized stages of the work before execution; the decision log records verbatim researcher authorizations for script creation and execution, the modelling plan and the freeze and evaluation arrangements (`runs/workflow/results/workflow/decisions.md`, DEC-001 through DEC-013, and the closure record). In that run, the language model proposed and wrote code, while approvals, substantive choices and stage authorizations were human.

The two autonomous agents worked differently by design: A and B operated autonomously inside authorized workspaces and access restrictions, with the researcher arranging evaluations, requesting maintenance and approving deliveries (see the [human-oversight summary](submission/HUMAN_OVERSIGHT.md)).

Three verification activities are kept distinct throughout this repository:

1. **Human procedural oversight and approval** — documented for the workflow (decision log and closure) and for the researcher-managed evaluation, maintenance and delivery stages of A and B.
2. **Numerical checks executed through scripts or AI-assisted tools** — the workflow's synthetic audit checks, the independent evaluator, C's recomputation and the later document checks.
3. **A separate numerical recomputation personally performed by the researcher** — the recorded confirmation that three report claims were manually checked exists in the closure section, but the checklist notes that no separate evidence file documents that check.

The limitation stated in [Verification and reproduction](#verification-and-reproduction) and in the [error analysis](ERROR_ANALYSIS.md) concerns activity 3 specifically. It does not mean the project lacked human control: activity 1 is documented. Conversely, documented oversight is not upgraded into evidence of an independently recomputed headline Brier Score.

## Agent code and repository map

The language model directs work and writes code; statistical estimators in Python produce the financial probabilities. Model 1 and Model 3 are feature-set names, not algorithm names.

| Component | Methodological role | Code and records |
|---|---|---|
| Workflow | Human-approved stages; logistic search; no added calibration; training-only final fits | [runs/workflow/](runs/workflow/) |
| Agent A | Autonomous development; several algorithm families and calibration variants; primary uncalibrated random forests; training-only final fits | [runs/agent_a/](runs/agent_a/) |
| Agent B | Separate autonomous development; separate calibration selection; primary Model 3 uses isotonic calibration; declared training-plus-validation refit | [runs/agent_b/](runs/agent_b/) |
| Agent C | Supervised technical audit, methodological comparison and retrospective bias assessment; no competing forecasting model | [runs/agent_c/](runs/agent_c/) |

| Repository location | What it contains |
|---|---|
| `protocol/` | Common protocol, data dictionary, operating instructions, taxonomy and audit ontology |
| `runs/` | Original project snapshots with their code, instructions, dependencies and run records |
| `evidence/results/` | Saved evaluation outputs, freeze/correction evidence and diagnostics |
| `evidence/audit/` | Main audit, S1 supplements, corrected reports and structured records |
| `evidence/reports/` | Original process reports; historical originals remain unchanged |
| `assets/figures/` | PNGs embedded above, plus SVG versions |
| `assets/data/` | Plotted values, source paths and original-source SHA-256 hashes |
| `scripts/build_readme_figures.py` | Reproducible figure generation from saved data |
| `submission/` | Verification scripts, document-review records, source map and assembly/reproduction documentation |

### Where to start reading

Current principal entry points and authoritative records (relative links; the snapshots under `runs/` keep their own historical introductions, which may refer to the original private repositories):

| What | Where |
|---|---|
| Workflow analysis entry point (final fit/predict stage) | [`runs/workflow/src/workflow/fit_and_predict.py`](runs/workflow/src/workflow/fit_and_predict.py) |
| Workflow report and decision log | [`runs/workflow/results/workflow/report.md`](runs/workflow/results/workflow/report.md) · [`decisions.md`](runs/workflow/results/workflow/decisions.md) |
| Agent A analytical scripts and final report | [`runs/agent_a/code/agent_a/`](runs/agent_a/code/agent_a/) · [`runs/agent_a/final_report.md`](runs/agent_a/final_report.md) |
| Agent B analytical scripts and delivery guide | [`runs/agent_b/delivery/frozen/bundle/src/agent_b/03_develop_models.py`](runs/agent_b/delivery/frozen/bundle/src/agent_b/03_develop_models.py) · [`runs/agent_b/REPRODUCIBILITY.md`](runs/agent_b/REPRODUCIBILITY.md) |
| Agent C **main audit** (authoritative) | [`evidence/audit/C_authorized_20261122_172107/audit_report_v3.md`](evidence/audit/C_authorized_20261122_172107/audit_report_v3.md) · [`audit_records_v3.json`](evidence/audit/C_authorized_20261122_172107/audit_records_v3.json) |
| Corrected test reporting (current) | [`methodological_comparison_v3.md`](evidence/audit/S1_supplement_20261127_124513/methodological_comparison_v3.md) · [`audit_addendum_v3.md`](evidence/audit/S1_supplement_20261127_124513/audit_addendum_v3.md) |
| Detailed methodology retained by reference | [`methodological_comparison_v2.md`](evidence/audit/S1_supplement_20261127_124513/methodological_comparison_v2.md), Sections 1–7 and 9 |
| Current bias matrix and supplementary records | [`bias_coverage_v2.csv`](evidence/audit/S1_supplement_20261127_124513/bias_coverage_v2.csv) · [`audit_records_addendum_v3.json`](evidence/audit/S1_supplement_20261127_124513/audit_records_addendum_v3.json) |
| Consolidated 63-comparison table | [`b05_saved_comparisons_table.csv`](evidence/audit/S1_supplement_20261127_124513/outputs/b05_saved_comparisons_table.csv) |
| Human oversight summary | [`submission/HUMAN_OVERSIGHT.md`](submission/HUMAN_OVERSIGHT.md) |

**Current versus superseded.** The main audit is `audit_report_v3.md` with `audit_records_v3.json`. S1's `methodological_comparison_v3.md` and `audit_addendum_v3.md` correct the supplement's test reporting; Sections 1–7 and 9 of methodological v2 remain operative by explicit reference. `bias_coverage_v2.csv` and the v3 addendum records are current. Older versions (`audit_report.md`/`_v2`, methodological v1, `bias_coverage.csv`, addendum v1/v2 records) are retained as historical evidence with their original status and must not displace the corrected results. Each snapshot directory under `runs/` contains its own status notes (for example, Agent A's distinction between authoritative and superseded diagnostics).

## What the agent audit found

The audit concerned methods and interpretations as well as numerical reproduction. It also exposed problems in its own work:

| Example | What was corrected | Demonstrated impact |
|---|---|---|
| A's risk groups | Pipeline and evaluator treated equality at cut points differently | Diagnostic assignments changed; forecasts and primary inference did not |
| B's development | Wrong event labels in robustness expanding benchmarks; nonportable serialized component | Repairs before final freezing; the original benchmark effect is not fully reconstructable |
| B's F1 helper | Candidate splits incorrectly separated tied probabilities | Validation F1 corrected; the nine actual selected alert thresholds stayed unchanged |
| C's review and reporting | Unsupported criticism of B's validation and incorrect transcription of saved comparisons | Criticism withdrawn and narrative corrected without changing original test forecasts |

The [revised error analysis](ERROR_ANALYSIS.md) traces detection, correction and residual uncertainty. C's final taxonomy records 38 “No identifiable bias,” 13 “Not assessable” and one “Suspected” classification, the latter B09 for C. No attribution is classified as supported by evidence. These are retrospective coverage judgements, not independent experiments, bias prevalence estimates or proof that bias is absent.

Current numerical reporting follows S1's final correction: **A's S&P-only frequency comparisons fail at -2% and -1.5%; the workflow has three non-Model-3 passing comparisons at -3%.** The broader claim that no comparison passes anywhere at -3% is incorrect.

## Verification and reproduction

### Check the saved analytical outputs

With the original evaluation evidence placed at the repository paths above, use Python 3.10 or later from the repository root:

```bash
python submission/verify_saved_results.py --repo-root . --output-dir replay/saved_results_check
```

Use a new output directory. This standard-library check recomputes 45 Brier Scores from saved evaluated predictions, reconciles 63 comparison rows and decision flags, and checks schemas, dates and probabilities. It does not reconstruct target labels from raw prices, rerun bootstrap intervals, fit models or certify historical isolation. Original fitting/evaluation dependencies and runnable commands belong to each run's environment records and `submission/REPRODUCTION.md`.

### Regenerate the README figures

Using Matplotlib from the recorded [figure-rendering environment](requirements-figures.txt):

```bash
python scripts/build_readme_figures.py --project-root .
```

This reads the packaged CSVs and writes only reporting assets. To refresh the plotted data directly from the original saved evidence:

```bash
python scripts/build_readme_figures.py --project-root . --results-dir evidence/results
```

The [data notes](assets/data/README.md) identify all sources, transformations and checks. Figures summarize already saved results; no model, interval or decision threshold is changed. The new plot-rendering environment is separate from the historical forecasting environments.

## Evidence authority and limitations

The main technical audit is `C_authorized_20261122_172107/audit_report_v3.md`. S1's `methodological_comparison_v3.md` and `audit_addendum_v3.md` correct the later test reporting; methodological v2 Sections 1–7 and 9 remain operative by explicit reference. The current bias matrix is `bias_coverage_v2.csv`, supplementary records are v3, and `outputs/b05_saved_comparisons_table.csv` is the consolidated comparison source. Exact archive locators are provided in the error analysis and assembly source map.

The study is a retrospective assessment on one financial problem. Rare events, crisis clustering and validation-based selection limit inference. Bootstrap uncertainty is conditional on fitted models. Differences in LLM, search, calibration, refitting and researcher intervention prevent causal attribution to autonomy or to a particular LLM; a lower observed Brier does not establish an agent winner.

Numerical agreement does not prove complete historical blinding or filesystem isolation. A/B transcript completeness remains limited, C's exported session has a declared cutoff, and C did not perform the a07 full fitting rerun. Researcher approval and AI-assisted recomputation do not constitute independent human numerical verification. No causal VIX effect, trading profitability or general agent reliability on new tasks is established.

The complete code, data and evidence must be inside the final repository rather than available only through private external links. The Blackboard ZIP and repository should represent the same final Git commit. Publication and fresh-download checks are documented in the final submission receipt when performed.
