\# AI Agents for Financial Risk Assessment

\## Can the VIX Provide Early Warning Signals of Significant S\&P 500 Losses?



\*\*Course:\*\* 20595 Business Analytics — Individual AI Project  

\*\*Protocol:\*\* Version 3.0, 10 November 2026  

\*\*Status:\*\* Pre-specified research protocol. Freeze before analyst modelling; record approved amendments separately.  

\*\*Scope:\*\* This file defines the \*research protocol\* shared by the supervised workflow and independent analysts A and B. Operating permissions, decision logs and file-handling rules belong in `AGENTS.md`; the audit rubric and human verification instructions belong in separate, non-analyst documents.



\## 1. Research question, business purpose and falsification



\*\*Business scenario.\*\* At the close of a trading day, a financial risk manager wants to estimate the probability of a significant S\&P 500 loss on the \*next trading day\* using information already available in the VIX and historical S\&P 500 prices. This is a retrospective assessment of \*risk probabilities\*, not a trading strategy or a causal study.



\*\*Financial research question:\*\* Can VIX-based indicators identify an increased probability of next-day S\&P 500 losses of at least 2%?



\*\*AI research question:\*\* Can independent AI agents produce reliable, reproducible and methodologically defensible assessments of this risk?



\*\*H1:\*\* VIX information improves out-of-sample probabilistic forecasts (i) relative to event-frequency benchmarks and (ii) incrementally relative to S\&P 500-only predictors, under matched modelling procedures.



\*\*H0:\*\* These improvements are not demonstrated on the pre-specified chronological test set.



\*\*Pre-specified quantitative decision rule.\*\* The confirmatory comparisons use \*paired Brier-score improvements\*, calculated on exactly the same test outcome dates:



\- `Delta\_BS(model, benchmark) = BS(benchmark) - BS(model)`, so positive values favour the model.

\- `BSS(model, benchmark) = 1 - BS(model) / BS(benchmark)`; positive values favour the model.

\- Use a \*\*95% two-sided percentile moving-block bootstrap confidence interval for `Delta\_BS`\*\*, constructed by resampling paired \*per-date squared-error differences\* in chronological order: \*\*block length 20 trading sessions, 2,000 resamples, random seed 20595\*\*. Form overlapping blocks, sample blocks with replacement, concatenate and truncate to the original test length; report the number of usable bootstrap draws and any failure. This is uncertainty across observed test dates conditional on the fitted models, not full model-estimation uncertainty.



Evaluate the following pre-specified sequence, without changing its order after seeing the test:



1\. \*\*Against the fixed training-frequency baseline:\*\* `Delta\_BS > 0` \*and\* the bootstrap 95% CI lower bound is `> 0`.

2\. \*\*Against the expanding-window frequency baseline:\*\* same rule.

3\. \*\*For incremental VIX information:\*\* Model 3 versus an \*\*algorithm-matched S\&P-only model\*\*; same rule.



Claim \*\*strong support for H1\*\* only if all three tests pass in this order. If some, but not all, pass, report \*partial evidence\* and state exactly which comparisons passed. If none pass, report H1 as \*not supported\*. Do not reinterpret a positive point estimate with a CI crossing zero as confirmed. Brier-score improvements and statistical evidence do \*\*not\*\* by themselves establish financial or trading usefulness. Report calibration and robustness outcomes as pre-specified diagnostics, not subjective additional pass/fail gates.



\## 2. Raw data and information boundaries



\*\*Raw sources (read-only):\*\*



\- `data/raw/sp500.xls` — S\&P 500 (`^GSPC`) historical prices obtained via yfinance. Despite the extension, the supplied file is CSV-formatted text with a multi-row header: inspect and parse the contents, not the extension. Use the \*\*daily S\&P 500 closing index level\*\*, not a total-return series.

\- `data/raw/VIX\_History.csv` — Cboe historical VIX index values. Use the \*\*daily VIX close\*\*. VIX is an implied-volatility index, not a probability of a negative S\&P 500 return.



\*\*Outcome period:\*\* 3 January 2000 through 31 December 2025, subject to actual available dates and full feature-window eligibility. The VIX series extends outside this period; earlier VIX observations \*\*may be used solely as historical inputs\*\* for VIX changes and rolling features at the beginning of 2000. They must not create pre-2000 S\&P 500 outcomes. Do \*\*not\*\* use 2026 observations for any primary feature, label, model choice or evaluation.



\*\*Date processing:\*\* Parse, sort and check duplicate dates in each source; join by the \*actual trading date\*, not row order. VIX rolling statistics and VIX percentage changes use the ordered native VIX observations available by feature date `t` (including genuine pre-2000 history); S\&P 500 rolling statistics use ordered S\&P 500 trading sessions. VIX values for a feature date must be observed on that same date: no unapproved filling or nearest-date alignment. Record any unmatched, missing or duplicate dates and row counts. Derivations go under `data/derived/`; never edit `data/raw/`.



\*\*No outcome counts or event prevalences for validation/test are provided as tuning hints in this protocol.\*\* The historical project memorandum contains some post-period descriptive counts; they must not influence model, feature, calibration or threshold selection. Since these counts were already inspected during planning, do not describe the holdout as completely blind. Keep test labels and test performance hidden from analysts until their pipelines and probability files are frozen wherever practical; otherwise explicitly document the limitation.



\## 3. Target, prediction date and frozen chronological splits



Let `P\_t` be the S\&P 500 closing index level on trading day `t` and `t+1` the \*\*next S\&P 500 trading session\*\*, not the next calendar day.



`r\_(t+1) = P\_(t+1) / P\_t - 1`  

`y\_(t+1) = 1 if r\_(t+1) <= -0.02; else 0`.



The primary event is therefore an \*\*inclusive next-session loss of 2% or more\*\*. At close `t`, use only information timestamped at or before `t`; `feature\_date = t`, `outcome\_date = t+1`. Store return quantities as \*\*decimals\*\* (`-0.02` means -2%). A prediction at the close of `t` is not an assumption of retroactive execution at that price.



\*\*Split assignment is ALWAYS by `outcome\_date`, never `feature\_date`:\*\*



| Partition | Outcome dates | Use |

|---|---|---|

| Train | 2000-01-01 to 2015-12-31 | Fit parameters and training-only transformations |

| Validation | 2016-01-01 to 2020-12-31 | Select methods, hyperparameters and calibration without test leakage |

| Test | 2021-01-01 to 2025-12-31 | One final evaluation after freezing the pipeline |



\*\*Boundary examples:\*\* A forecast made on the final S\&P 500 session of 2015 whose outcome is the first session of 2016 belongs to \*\*validation\*\*, not training. A forecast made on the last session of 2025 has its outcome in 2026 and is \*\*excluded\*\*, even if a 2026 closing price exists. A forecast made on the penultimate trading session of 2025 with an outcome on 31 December 2025 may be included in test if all required features exist. The first eligible outcome is determined from full historical feature windows, not assumed to be 3 January 2000.



No random split is permitted. No predictor may incorporate `P\_(t+1)`, `VIX\_(t+1)`, the next-day target or any future observation. All imputers, scalers, class weights, feature selectors and resampling procedures must be fitted without access to validation/test labels except for explicitly permitted training/validation model selection. If calibration is used, reserve chronological calibration data or use time-aware out-of-fold predictions: do \*\*not\*\* fit a calibration map on the same observations subsequently presented as its unbiased validation evaluation. Decide the precise calibration protocol using train/validation \*\*before\*\* the test. Any final training-plus-validation refit must be declared and frozen before test scoring.



\## 4. Exact required feature configurations and common sample



\*\*The names Model 1 and Model 3 are project-specific feature-set labels, NOT algorithms. There is no required Model 2.\*\* Both agents must estimate both configurations (or report non-compliance). For the \*confirmatory\* comparisons, use exactly the required features; extra features belong to a clearly labelled exploratory extension.



\*\*Model 1 — VIX-only:\*\*



\- `vix\_close\_t = VIX close on feature\_date t`.



\*\*Model 3 — Expanded VIX plus market:\*\*



1\. `vix\_close\_t`.

2\. `vix\_change\_t = VIX\_t / VIX\_(previous VIX session) - 1`.

3\. `vix\_relative20\_t = VIX\_t / mean(last 20 observed VIX-session closes ending at t) - 1`.

4\. `sp500\_return\_t = P\_t / P\_(previous S\&P 500 session) - 1`.

5\. `sp500\_realized\_vol20\_t = sample SD (ddof=1) of the last 20 S\&P 500 daily returns ending at t`, \*\*not annualised\*\*.



\*\*S\&P-only controls:\*\* exactly predictors 4 and 5 from Model 3, without any VIX variables.



\*\*Rolling eligibility:\*\* VIX relative-to-average requires 20 consecutive \*observed VIX-session\* closes ending at `t`; realized S\&P 500 volatility requires 20 valid daily S\&P 500 returns ending at `t` (hence at least 21 consecutive observed S\&P 500 closes). No partial-window imputation, centred windows or look-ahead. Genuine pre-2000 VIX observations are \*\*permitted for VIX rolling windows\*\*; pre-2000 S\&P 500 prices are \*\*not assumed available\*\* in the provided source. Report the calculated first and last eligible feature/outcome dates.



\*\*Mandatory common sample:\*\* Build a single date-level eligibility mask \*\*before model comparison\*\*, requiring an observable target and \*\*all five Model 3 features\*\*. Train, validation and test, Model 1, Model 3, S\&P-only and both baselines must use the \*\*same eligible outcome dates within each partition\*\*. Model 1 must \*\*not\*\* receive its additional earlier observations in the primary comparisons. Log all missing/removed dates and the reason. Any additional optional feature that would shrink this sample cannot change the primary comparison set.



\## 5. Benchmarks, model freedom and fair comparisons



\*\*Baseline A — fixed event frequency (mandatory):\*\* Estimate one constant event probability as the proportion of positive targets in the \*\*common-sample training observations only\*\*. Use this unchanged for every validation and test prediction.



\*\*Baseline B — expanding-window event frequency (mandatory):\*\* For a forecast made at close `t`, estimate the event rate from \*\*all common-sample outcomes whose `outcome\_date <= t`\*\*, beginning with the historical training observations. Update the count only after an outcome actually becomes observable; \*\*never\*\* include the target at `t+1` or later. This sequential use of previously observed validation/test outcomes is part of the \*pre-specified online benchmark\*, \*\*not\*\* hyperparameter tuning. If test outcomes are sealed from analyst workspaces, compute this benchmark inside the independent post-freeze evaluator and do not expose its test scores during modelling.



\*\*Baseline C — S\&P-only model (mandatory):\*\* Use only the two required S\&P features. For a valid incremental-VIX claim, compare Model 3 against an S\&P-only model trained with the \*\*same algorithm family\*\*, comparable hyperparameter-search budget, chronological selection/calibration procedure and matched prediction dates. If hyperparameters differ, justify the difference. This is a comparison of incremental \*predictive information\*, not causal VIX effects.



\*\*Model 1 and Model 3:\*\* Each independent analyst may choose among \*\*logistic regression, random forest, or gradient boosting\*\* and must explain the choice. Agents A and B have the \*same freedoms\*: no algorithm is preassigned to either one. They may choose preprocessing, hyperparameters, class-imbalance handling and a calibration procedure using train/validation only, subject to the fixed core predictors and shared sample. A common logistic-regression control on both feature sets may be included as extra analysis, but cannot replace independently selected models.



\*\*Required comparisons on identical test outcome dates:\*\* Model 1 versus Baselines A and B; Model 3 versus Baselines A and B; S\&P-only versus Baselines A and B; Model 3 versus the algorithm-matched S\&P-only specification. Evaluate identical target definitions and never compare scores computed on different observations.



\## 6. Metrics, uncertainty and pre-specified reporting



\*\*Primary metric:\*\* `BS = mean((predicted\_probability - y\_true)^2)` on the common test dates; \*\*lower is better\*\*. Report `Delta\_BS` and `BSS` using each specified benchmark, applying the fixed bootstrap procedure in Section 1 to the paired loss differences. Avoid confusing percentage points with decimal probabilities.



\*\*Required secondary metrics:\*\* Average Precision (\*\*AP\*\*, reported explicitly as the PR-curve summary), ROC-AUC, observed event prevalence, a reliability/calibration plot and a risk-quantile table (\*\*five bins\*\* per model, with cut points frozen at the 20th, 40th, 60th and 80th percentiles of that model's \*validation predicted probabilities\* before test scoring; report ties, combined/empty bins and bin counts). Report overall mean predicted probability versus observed prevalence. These are diagnostics; no ex-post change to the success rule is permitted. If an alert threshold is reported, select it on validation only and then report precision and recall at that frozen threshold. Accuracy alone is not sufficient for rare-event prediction.



\*\*Uncertainty:\*\* Apply the exact paired moving-block procedure in Section 1 for all confirmatory Brier comparisons. State the block length, draw count, seed, CI endpoints and underlying per-date loss difference. Temporal dependence, crisis clustering and rare-event counts limit inference. Optionally report sensitivity to block lengths \*\*10 and 40\*\*, labelled exploratory; do not use sensitivity to select a more favourable primary CI.



\*\*Reproducible prediction contract:\*\* After the analysts have frozen pipelines, the final evaluable CSV must contain \*\*one row per common test outcome date\*\*, chronological and unique, with:



`feature\_date, outcome\_date, y\_true, p\_fixed, p\_expanding, p\_sp500\_only, p\_model1, p\_model3`.



`feature\_date < outcome\_date`, `outcome\_date` must be the immediate next S\&P 500 trading session, `y\_true` must be 0 or 1, every probability must be numeric in `\[0,1]`, and there must be \*\*no nulls or duplicate dates\*\*. All columns use the same target. \*\*Before unsealing the test\*\*, analysts may save the same file \*without `y\_true`\*, freezing their predictions; the independent evaluator joins `y\_true` afterward and produces the complete audited CSV. A separately written, pre-run validator must check the completed files before results are accepted.



\## 7. Pre-specified robustness and optional extension



\*\*Daily loss thresholds:\*\* Repeat the same protocol for \*\*-1.5% and -3%\*\* next-day close-to-close returns, keeping the primary threshold at -2%. Present both robustness results regardless of which performs best. Keep primary test dates and fixed comparison procedures wherever an observable label exists; describe any necessary exceptions. Sparse events may prevent reliable conclusions for the -3% threshold.



\*\*Secondary five-session event (exploratory, NOT a replacement target):\*\* At close `t`, define `y5\_t = 1` if \*\*any\*\* close in the next five S\&P 500 trading sessions is at least 2% below `P\_t`: `min\_{k=1..5}(P\_(t+k)/P\_t - 1) <= -0.02`; otherwise 0. Require all five future closes to be observable. This is \*\*not\*\* simply the fifth-day return. Its overlapping forward windows require purging boundary cases whose labels extend into a later partition; explain the exclusion rule and resulting counts. Do not tune the primary model using this exploratory outcome.



\## 8. What is frozen, and what is outside this file



\*\*Frozen before independent agent runs:\*\* research questions, daily target/horizon, split by outcome date, feature definitions, common-sample rule, two event-frequency baselines, S\&P-only incremental comparison, allowed algorithm families, primary decision rule, fixed block-bootstrap settings, required secondary metrics, robust thresholds, and test protection.



\*\*Autonomous within train/validation:\*\* algorithm choice, hyperparameters, permitted feature scaling/imputation, class-imbalance response, appropriate calibration, and explicitly labelled extra analyses. Log decisions and potential deviations \*outside this file\*.



\*\*Out of scope for `plan.md`:\*\* detailed agent roles/permissions, `decisions.md` template, filesystem isolation, package-install approvals, completion checklist, Critic C's C1-C8 rubric, independent human-verification instructions and `mistakes.md` processes. Put operating rules in a short `AGENTS.md`, the critique rubric in `audit\_protocol.md`, and independent checks in `verification\_protocol.md`. Do not expose analysts to other agents' prior outputs, the shared `mistakes.md`, audit results or verification conclusions. Separate physical workspaces are preferable to mere fresh sessions.



\*\*Implementation constraints to reflect in `AGENTS.md`:\*\* Use the existing project environment and `uv.lock`; record exact Python/package versions from the environment and ask permission before adding/upgrading a package (e.g., `scikit-learn`). Use fixed seeds (`20595` unless otherwise documented), a separate per-run `decisions.md`, and a clear done criterion: frozen runnable code, all required prediction columns/outputs, diagnostics and decisions, plus a passed pre-specified CSV validator. For a safety-critical ambiguity (timing, split, allowed data, test access or modifying frozen rules), STOP and ask the human; for minor reversible implementation choices, decide, justify and log. Do not declare an analyst run complete if any mandatory output is missing.



\*\*Interpretation:\*\* A model's forecast associations are not causal evidence. Better Brier Scores do not guarantee profitable execution or decision value. An inconclusive or negative financial result is academically acceptable when transparently verified. No model result is 'validated' until the agreed independent checks have actually been performed.

