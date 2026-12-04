# Error Analysis
## When successful execution was not enough: evidence from the VIX–S&P 500 project

**Carolina Vittoria Beltrami | 20595 Business Analytics | Individual AI Project**  
**Revised edition: 3 December 2026**

## 1. Main finding

The most informative errors in this project occurred when information moved between components. Instructions did not enforce an access boundary; a shared benchmark helper used the wrong event definition; tied probabilities were translated inconsistently into risk groups and alerts; and correct numerical comparisons became incorrect statements in an auditor's report. Several of these problems could survive a successful program execution and produce plausible-looking outputs.

The project therefore provides evidence about how analytical reliability must be established, as well as a financial result. A supervised workflow and two autonomous analysts, A and B, developed forecasts under a common protocol. Agent C subsequently audited their work. All four components required scrutiny, including the auditor itself.

Three conclusions organize this analysis:

1. **Completion, correctness and auditability are different properties.** A completed script, a saved model and a confident report each require different checks.
2. **The impact of an error must be traced, not assumed.** Some corrections affected diagnostics or wording while leaving probabilities unchanged. Other development errors were repaired before freezing, but their original numerical impact cannot be reconstructed fully.
3. **An auditor needs counterverification.** C identified useful issues, but also made incorrect criticisms, misdescribed procedures and transcribed results incorrectly. Its technical checks did not automatically validate its methodological interpretation.

The following account identifies where problems arose, how they were detected, what changed and what remains uncertain. It does not interpret an unfavorable financial result as an agent failure or infer a systematic cognitive bias from an isolated mistake.

## 2. What the analysis was supposed to establish

The financial question was whether VIX information improves the probability forecast of an S&P 500 loss of at least 2% in the next trading session. At the close of session `t`, the target is:

`y(t+1) = 1 if Close(t+1) / Close(t) - 1 <= -0.02; otherwise 0.`

The threshold is inclusive and `t+1` is the next market session. Splits are assigned by **outcome date**: training 2000–2015, validation 2016–2020 and test 2021–2025. The eligible sample contains 4,004 training, 1,259 validation and 1,255 test observations. The primary test includes 40 events. All models use a common set of eligible dates. [P; EV]

Model 1 uses the VIX level. Model 3 combines three VIX indicators with S&P return and historical volatility. The S&P-only control uses the latter two predictors. The fixed benchmark is the training event frequency; the expanding benchmark uses only outcomes already observable at each forecast date.

The primary metric is the Brier Score, `mean((p-y)^2)`, where lower is better. Define `Delta_BS = BS(benchmark) - BS(model)`. A comparison passes only when the improvement is positive and the lower endpoint of its 95% paired moving-block bootstrap interval is strictly above zero. The procedure fixes 20-session overlapping blocks, 2,000 draws and seed `20595`.

Strong support for H1 requires Model 3 to pass against the fixed frequency, expanding frequency and matched S&P-only control. The verified primary outcomes are:

| Run | Model 3 test Brier | Fixed / expanding / S&P-only | Protocol conclusion |
|---|---:|---|---|
| Supervised workflow | 0.03010620 | PASS / PASS / FAIL | Partial evidence |
| Agent A | 0.02966676 | PASS / PASS / FAIL | Partial evidence |
| Agent B | 0.03049968 | FAIL / FAIL / FAIL | H1 not supported |

These financial outcomes are distinct from the errors examined below. B's weaker test performance does not itself establish a coding error; A's lower observed Brier does not establish that its agent was more reliable. [EV; C-S1]

## 3. How errors and evidence were assessed

The unit of analysis is a **documented episode**: a decision, code path, output or claim that can be located and checked. Each episode is assessed against the protocol and described in terms of detection, correction, impact and remaining limitations.

Evidence has different functions. Raw data and the protocol define what should be calculated. Code and configuration reveal the implemented procedure. Saved outputs establish what was recorded, but still require correctness checks. Logs and transcripts support reconstruction of the process; narrative reports summarize it. No single source substitutes for all the others.

The account distinguishes four evidential situations:

| Evidence situation | Appropriate interpretation |
|---|---|
| A discrepancy can be reproduced from preserved inputs and outputs | Direct support for the specific discrepancy and its measured impact |
| A defect and repair are described in a decision log, but defective outputs were overwritten | A documented development episode; limited independent reconstruction of its original numerical effect |
| A synthetic case exposes a weakness | Evidence that the implementation can fail under that condition, not proof that actual final outputs were affected |
| A historical record or control is missing | An unresolved limit, not a passed check or proof of misconduct |

Detection was also distributed across agent self-checks, researcher-requested maintenance, C's audit and subsequent AI-assisted document checks. These are not interchangeable with independent human numerical verification. Authorization, execution and verification must remain separately attributed.

One attribution deserves emphasis. The supervised workflow was not an unsupervised run: the researcher reviewed proposals, made or approved the substantive decisions and authorized each stage before execution, with verbatim authorizations recorded in the workflow's decision log (`results/workflow/decisions.md`, DEC-001 through DEC-013) and summarized in the closure record. Agents A and B, by contrast, worked autonomously inside authorized workspaces, with the researcher arranging evaluations, requesting maintenance and approving deliveries. The limitation stated below about "independent human numerical verification" therefore refers to one specific activity — the absence of separately evidenced numerical recomputation personally performed by the researcher — and not to the absence of human oversight, which is documented. Conversely, the recorded oversight, and the researcher-confirmed manual check of the three report claims (for which no separate evidence file was saved), are not counted here as an independently recomputed headline Brier Score.

During preparation of the English submission, 45 Brier Scores were recomputed from saved evaluated predictions across nine datasets. The 63 comparison rows were reconciled with C's final consolidated source; a direct comparison covered 441 numerical fields without conflict. The saved-result verification script also checks dates, counts, probabilities and decision flags. It does not reconstruct labels from raw prices, rerun the bootstrap or prove historical isolation. The record of what was executed on this delivered repository is [results/verification/README.md](results/verification/README.md). [REVIEW]

The episodes are deliberately not converted into an error rate: a defective helper, a missing transcript and a transcription mistake are different units, and the components faced different amounts of scrutiny.

## 4. Case study I — Independence required an operational boundary

### What happened and how it was detected

An initial check under the researcher's account could read a harmless probe outside the intended workflow workspace. Explicit instructions about independence therefore did not establish the desired technical boundary. The test did **not** show that prohibited information had actually been accessed or used. [W]

The analytical work moved to a dedicated account. The project used separate analyst accounts and workspaces, restricted development inputs, read/write permissions and access checks. Subsequent probe denials supported the restrictions through the particular paths and channels tested. [W; A; B]

### Why it matters

The observable failure mechanism was a mismatch between the behavioral rule and the permissions available to enforce it. A prompt could ask an agent to avoid test information without making that information inaccessible. This is an environment-design issue, not sufficient evidence of intentional rule-breaking by the agent.

The intervention improved the control arrangement, but did not prove complete historical isolation. In addition, the protocol acknowledges that some holdout-period descriptive counts had already been inspected during planning. The study should therefore not be described as completely blind. [P]

### A related evidence failure: the freeze record

The workflow's first PowerShell write of a prediction-freeze JSON failed and left an empty file. The original was retained and a recovery record was created after checking hashes and agreement between existing probabilities and frozen pipelines. This recovery did not require a model refit or rewriting the prediction CSVs. [W]

The recovered evidence supported present artifact consistency, but did not certify the original command's timestamp or exit code. This is the distinction between **recovering a usable record** and **recreating a contemporaneous historical record**. A later successful check cannot make the latter claim automatically true.

## 5. Case study II — Valid-looking outputs needed stronger contracts

### Safeguards in the workflow and Agent A

Workflow revisions addressed incomplete schemas, empty files, positional reading, header-check order, invalid observations in rolling windows, test-date boundaries, overwrite protection and metrics on single-class samples. A routine that skips invalid values can still return a number while changing the intended window. An output file can exist while missing a required column. [W]

Agent A's prefreeze review, recorded in D-011, similarly strengthened schema, date, duplicate and finite-value checks; target/configuration consistency; support for the three target-threshold modes; and exclusive output creation. Its audit was changed to stop on discrepancies **before** writing derived outputs. A report's candidate count and overly strong claims about selection optimism and reproducibility also required correction. [A]

The maintenance record reports 30 final synthetic checks passed out of 30 and preservation of the nine model artifacts, configurations and validation outputs. These checks support the specific safeguards tested. They do not establish that every weakness had affected the actual data or that arbitrary future inputs would be handled correctly.

The workflow also recorded temporary-script and environment writes during a preflight requested as read-only. This is a separate instruction-following deviation; its numerical effect is not demonstrated. [W]

### Agent B: a benchmark attached to the wrong target

B's decision D-014 documents that the expanding validation benchmark used the primary -2% labels in the -1.5% and -3% robustness analyses as well. According to the log, identical expanding columns across different event definitions prompted the investigation. The helper was made threshold-specific and development outputs were recomputed before final freezing. [B-DEV]

The mechanism is a target-to-benchmark mismatch: changing the event definition must also change its historical event counts. This differs from legitimately updating an expanding benchmark with already observed test outcomes, which the protocol permits.

The retained evidence supports a **self-reported development error and repair**. Because the log records overwriting the development outputs, the present review cannot reproduce the entire original defective series or quantify its initial performance effect. The corrected final outputs do not erase the episode; the episode does not establish that the final evaluation remained incorrect.

### Agent B: a model file that could not travel

Decision D-016 documents a reload failure because `IdentityCalibrator` was defined in `__main__`. The object could not be resolved in another process. The representation was replaced with reloadable components or `None` and helper logic; a validation reload smoke test succeeded. [B-DEV]

This was a portability problem reported in the development record, rather than a forecasting result. Saving an object and successfully reloading it in a fresh process are separate milestones. A reproducibility check must test the latter.

### A decision log was not always contemporaneous

B's chronology clarification acknowledges that some declared decision times were not the completion times of the associated operations. The first successful log write was at 12:05 CET on 19 November; the benchmark and serialization repairs occurred at approximately 12:41 and 12:27, while their entries were recorded later. The appended chronology clarification preserves this distinction instead of fabricating exact missing timestamps. [B-DEV]

The clarification improves transparency but does not restore contemporaneous logging. This is a documented process weakness, without evidence that it changed the financial results.

## 6. Case study III — Ties changed the meaning of diagnostics

Two episodes exposed the same general weakness: probabilities were translated into discrete decisions without fully consistent handling of equality. Their consequences were different.

### Agent A: lower versus upper risk groups

A's frozen pipeline assigned probabilities equal to a risk-group cut point to the lower group, while the evaluator assigned equality to the upper group. Both procedures could produce plausible tables, but they implemented different diagnostic conventions.

The correction used exact frozen cut points, original full-precision probabilities and verified labels, preserving the original diagnostics. The correction CSVs show:

| Loss threshold | Model 1 assignments changed | S&P-only assignments changed | Model 3 assignments changed |
|---|---:|---:|---:|
| -2% | 264 | 0 | 0 |
| -1.5% | 163 | 1 | 0 |
| -3% | 880 | 32 | 0 |

The total is 1,340 reassigned model-date observations across specifications and thresholds, not 1,340 distinct dates or wrong loss predictions. Model 3 had no affected equality cases. Probabilities, Brier Scores, intervals, alert decisions and H1 conclusions remained unchanged. [A-BINS]

The impact was diagnostic. It should not be attributed to an error in A's predicted probabilities. The S&P-only changes also show why the numerical correction tables matter: they contain details beyond the narrative emphasis on Model 1.

### Agent B: an F1 score no threshold could achieve

B's old alert helper sorted probabilities and considered intermediate positions within tied scores. However, an actual rule `p >= threshold` cannot separate observations sharing the same probability. The helper could therefore reward a classification split that the stated rule could not implement. [B-M]

Recomputation from validation predictions corrected primary Model 3's F1 from approximately **0.344086 to 0.310680**. The corrected counts were 16 true positives, 37 false positives and 34 false negatives:

`F1 = 2*16 / (2*16 + 37 + 34) = 32/103.`

This is a validation diagnostic, not test F1. All nine actual selected alert thresholds remained unchanged, and 24 protected artifacts, including nine saved models, were byte-identical across this maintenance. The record reports 50 checks passed out of 50. Nevertheless, a synthetic tied-score example changed the selected threshold from 0.6 to 0.8 after correction, demonstrating that the defect could affect decisions in other inputs. [B-M]

The actual demonstrated effect was overstatement of a diagnostic, without changing frozen test probabilities or alerts. Earlier B development repairs should not be conflated with this later maintenance, for which the unchanged-artifact evidence is available.

Together, the A and B cases show why tests should cover equality conditions, repeated cut points and realizable decision rules. Merely confirming that probabilities lie between zero and one would miss both problems.

## 7. Case study IV — The auditor needed both a broader review and counterevidence

### Technical reproduction did not exhaust the mandate

C's original C1–C8 mandate included overfitting, interpretation and reproducibility, alongside data and calculation checks. Its initial work developed the technical verification extensively, but the methodological comparison and taxonomy coverage were not sufficiently explicit. The researcher requested the S1 supplement to make those elements substantive and reviewable. [C-PROCESS; C-S1]

This was a coverage and completion gap, not evidence that the earlier numerical work was invalid. S1 compared search spaces, calibration, refitting, controls and researcher interventions. The extension should not be portrayed as if every later detail had been specified at the initial audit's start.

### A criticism of B that the code did not support

C inferred from a configuration's training-plus-validation refit description that B's validation diagnostics were partially in-sample. Inspection of the actual code contradicted that inference.

In `03_develop_models.py`, validation probabilities and diagnostics come from training-only base fits and calibrators fitted to training-only temporal out-of-fold predictions. The later training-plus-validation refit supplies the frozen **test** pipeline. It was not evaluated on validation to generate the earlier validation metrics. C withdrew the criticism. [C-S1, `outputs/b02_calibration_reconciliation.json`]

This episode establishes an error by C, not by B. The refit was permitted before test scoring. The genuine residual concern is repeated use of validation labels to select alternatives, not the falsely alleged in-sample evaluation. A description such as “refit on train plus validation” is insufficient to identify the provenance of a particular reported metric: the data flow must be traced.

### Other methodological claims that required correction

| Initial claim or inference by C | Evidence-based correction | Why it matters |
|---|---|---|
| A's calibrated candidates used fixed fractions and an extra full-training fit | Five estimator/calibrator pairs use expanding temporal windows; no sixth full-training base fit in that ensemble | Library defaults and fit boundaries must be examined rather than assumed |
| A avoided the control-selection asymmetry attributed to B | A computed 28 controls but restricted final selection to Model 3's family; for the primary RF family, 12 were eligible | Computation and eligibility are different units |
| Workflow validation had A's improvement and an interval crossing zero | Workflow's saved improvement is about +0.00358243; no workflow validation bootstrap interval was saved | A missing interval is not an interval containing zero |
| File modification times established taxonomy introduction | That historical inference was withdrawn | A copied file's modification time does not establish its original use |

For A, the corrected search accounting includes 76 base-estimator fits and 60 sigmoid-calibrator fits per feature set and threshold. These are operations, not 136 independent candidate choices. C's scikit-learn execution was blocked, so the methodological correction relied on code, configuration and installed-library source inspection rather than a complete fitting rerun. [C-S1]

The common mechanism was drawing a stronger procedural conclusion than the examined evidence supported. Counterevidence improved the audit precisely because criticism was treated as a claim to test, rather than accepted on the auditor's authority.

## 8. Case study V — Correct calculations became incorrect reporting

### Counting, precision and structured records

C's long-path and parser problems initially complicated inventory and hashing. An unreadable path was not proof that a file was absent. Corrected handling supported reconciliation of 1,988 copied files. Six initially calculated hashes lacked explicit expected references; linking them to B's evaluation manifests completed 257 expected-value comparisons. The six cases were coverage gaps, not six corrupted files. [C-MAIN]

C initially described 21 confirmatory comparisons rather than the full universe of **three runs × three thresholds × seven comparisons = 63**. A suspected bootstrap random-stream discrepancy was withdrawn after numerical comparison of interval endpoints.

Another apparent risk-bin discrepancy arose when C reconstructed groups from evaluated probabilities serialized to 16 significant digits, although the original grouping used full-precision frozen probabilities. Rounding near a boundary can change assignment. Using the correct frozen source and convention reconciled 300 aggregate rows. The earlier total of 295 was corrected. Those 300 are row/version comparisons, including original and corrected A diagnostics, not 300 independent groups or market dates. [C-MAIN]

This precision problem is separate from A's original lower/upper convention mismatch. C also corrected malformed CSV quoting and JSON references that existed formally but pointed to the wrong verification. Syntactic validity and resolvable identifiers do not guarantee that the evidence supports the associated claim.

### The final S1 narrative correction

S1 v2 contained incorrect PASS patterns and B's primary Brier, even though saved evaluation outputs and C's prior recomputation agreed. S1 v3 consolidated the 63 saved rows and corrected the narrative without retraining, changing predictions or rerunning the bootstrap. [C-S1]

| Loss threshold | Workflow PASS total | Agent A PASS total | Agent B PASS total |
|---|---:|---:|---:|
| -2%, primary | 6/7 | 4/7 | 1/7 |
| -1.5% | 5/7 | 4/7 | 0/7 |
| -3% | 3/7 | 0/7 | 0/7 |

The consequential corrections were:

- A's S&P-only control **fails both frequency comparisons at -2% and -1.5%**, despite positive point estimates.
- At -3%, the workflow has three passing comparisons: Model 1 against both frequencies and S&P-only against the fixed frequency. The statement “no comparison passes at -3%” was false.
- B's primary Model 3 Brier is approximately **0.03049967927**, not “0.0299+.”
- The workflow's S&P-only comparison against expanding frequency at -1.5% fails, giving 5/7 rather than 6/7.

These corrections leave Model 3's primary H1 conclusions unchanged. The seven-comparison totals describe the saved comparison universe; they do not replace the three-comparison success rule or provide an agent-quality ranking.

The later reconciliation of all 63 rows and 441 numerical fields supports a reporting-only diagnosis for these discrepancies. It also exposes a weak point in an audit that verifies calculations but then transcribes its own tables manually. A reproducible source table must remain connected to the prose derived from it.

## 9. What the bias taxonomy established—and what it did not

The final taxonomy matrix records 13 categories across workflow, A, B and C:

| Recorded classification | Cells |
|---|---:|
| No identifiable bias in the examined evidence | 38 |
| Not assessable | 13 |
| Suspected | 1 |
| Supported by evidence | 0 |

The sole suspected attribution is **B09, overconfidence, for C**. Its basis includes assertions stronger than the initial evidence supported, such as premature coverage counts and the unverified B validation criticism. Alternative explanations remain arithmetic, transcription, incomplete reading and confusion about counting units. The evidence does not establish an internal cognitive mechanism or a stable agent characteristic. [TAX]

These are C's recorded retrospective classifications, not 52 controlled experiments. “No identifiable bias” must not be rewritten as “bias absent.” Applicability, assessment method and recorded status also differ: some cells have no suitable comparative task or controlled test. There is no meaningful single denominator for a general bias rate.

Framing, position and verbosity were not assessed through controlled variations; C's self-preference likewise remains unassessable without suitable anonymized comparisons. A shared LLM family does not establish favoritism. Selecting a more complex algorithm on validation does not establish a complexity bias; a missing output does not by itself establish selective reporting.

The classification is useful because it preserves these distinctions. It connects behavior to evidence without forcing every implementation mistake into a cognitive category. The historical timing of taxonomy introduction remains unresolved and should not be presented as complete preregistration for every run.

## 10. What remained reliable, and what remained unresolved

### Checks supported specific results

C reconstructed data, features, labels and benchmarks within its authorized scope, checked matching artifacts and recalculated numerical results. The delivered repository's verification record (`results/verification/README.md`) documents the recomputation of 45 Brier Scores from saved predictions and the reconciliation of the 63 comparisons on this exact package. These positive findings matter: an error analysis should document successful checks alongside failures. [C-MAIN; REVIEW]

Source-data peculiarities were not automatically classified as agent errors. `sp500.xls` is CSV text with multiple header rows. The VIX source contains 47 OHLC-ordering anomalies, four in the analysis period; the required close-based features were checked rather than raw prices arbitrarily repaired. Similarly, differing outer ZIP hashes for an A review package did not establish changed contents: reconciliation found identical contents across 57 members. [P; A; C-MAIN]

Corrections to A's groups, B's F1 maintenance and C's final reporting did not change frozen probabilities. B's earlier benchmark repair occurred during development and has a different evidential status. Keeping those distinctions avoids both overstating the damage and overstating the autonomy of the final corrected process.

### Limits that correction could not remove

| Issue | Remaining limitation |
|---|---|
| Historical freeze and access | Matching hashes establish content consistency, not complete historical ordering before every test access |
| Isolation | Access probes cover specific paths and channels, not every possible route or the full environment history |
| Logging | A's analytical transcript is partial; B's completeness is not certified; some B decisions were recorded after the underlying actions |
| B's decision chronology | The log's clarification distinguishes its first write and later entries from actual repair times; not every timestamp is contemporaneous tool logging |
| C's transcript | The included S1 export stops at 27 November 2026, 12:52:42 Italian time and does not include every later correction or provider API call |
| Full pipeline reproduction | C's a07 fitting-pipeline rerun was not performed |
| Historical date-level groups | Workflow/A aggregates reconcile, but C lacked the complete historical per-date counterpart for V35; B had one |
| Human verification | Documented human procedural oversight (workflow decision log, closure record; researcher-arranged evaluations, maintenance and deliveries for A and B) is distinct from a separately evidenced numerical recomputation personally performed by the researcher; the latter is the specific gap, and the closure's researcher-confirmed manual check of three report claims has no separate evidence file |

These limitations have different causes. Some concern records that were not preserved and cannot be recreated retrospectively. Others concern checks outside the completed scope. A closure decision may accept a documented limitation; it cannot convert an unperformed or unverifiable check into a successful one.

### Financial and agent generalization

All nine Model 3-versus-S&P-only test comparisons fail the prescribed improvement rule. That does not prove zero VIX information. At -3%, B's Model 3 improvement intervals are entirely negative against all three benchmarks, supporting deterioration for that fitted pipeline under the prescribed procedure, rather than merely an imprecise positive advantage. Only 11 extreme events are available at that threshold. [EV]

The block bootstrap conditions on the fitted models and observed dates; it does not incorporate all estimation and selection uncertainty. Reusing validation to choose algorithms and calibration can produce selection optimism whose magnitude was not quantified.

Interpretation must also keep discrimination, calibration and operational decisions separate. ROC AUC does not certify probability accuracy; Average Precision is not precision at a particular alert threshold. Neither a favorable ranking metric nor a Brier improvement demonstrates trading profitability or a causal VIX effect. Costs and execution were not evaluated. These are boundaries on interpretation, rather than additional errors automatically attributable to an agent.

The statistical models were evaluated on a later historical period, but the project did not experimentally establish the agents' reliability on other datasets, tasks or repeated fresh runs. Workflow, A and B also differ in LLM, search, calibration, refitting and researcher intervention. Algorithm matching does not remove all those differences; neither does an empty clarification register prove equal assistance. The comparison cannot identify a causal autonomy or LLM effect or establish a universal winner.

| Procedural choice | Workflow | Agent A | Agent B |
|---|---|---|---|
| Search | Six logistic configurations per feature set | 28 candidates including calibration variants per feature set | 24 base candidates per VIX feature set; separate calibration selection |
| Final control eligibility | Same six configurations | Family-restricted; 12 RF candidates out of 28 computed in the primary analysis | Eight base candidates within Model 3's family; separate calibration selection |
| Primary Model 3 | Logistic regression, no added calibration | Uncalibrated random forest | Random forest with isotonic calibration |
| Final fit | Training only | Training only | Declared training-plus-validation refit |

The counts measure different search units and do not demonstrate equal computational effort. The effects of these permitted design choices were not isolated experimentally. Disclosing them gives a more defensible comparison than either declaring complete symmetry or treating every difference as an error. [C-S1]

## 11. Implications for the next analysis

The recurring failure mechanism was a mismatch between a representation and the claim made from it: access instructions versus permissions, target labels versus benchmark counts, probabilities versus admissible decisions, configuration descriptions versus actual fit paths, and saved results versus narrative conclusions. This explains why successful execution alone was an inadequate stopping rule.

| Observed problem | Concrete improvement |
|---|---|
| Instructions without enforced access limits | Test both allowed and denied access before analytical development |
| Shared helpers carrying the wrong event definition | Pass the target explicitly and verify target-specific benchmark construction |
| Serialization dependent on the original process | Reload artifacts in a fresh process before freezing |
| Ties and precision changing decisions | Specify equality, repeated cut points, full precision and realizable thresholds |
| Weak output safeguards | Validate before writing and prevent silent overwrites of frozen results |
| False methodological criticisms | Trace the metric's actual data and fit path; actively seek counterevidence |
| Correct CSVs becoming incorrect prose | Generate comparison tables from one source and check every reported decision |
| Incomplete historical evidence | Capture records contemporaneously and label any recovery accurately |
| Premature audit completion | Check numerical, methodological and taxonomy coverage separately |

The resulting assessment is conditional but substantive. The agents produced usable analyses and reproducible evidence, alongside defects that needed correction. Final confidence attaches to particular claims supported by particular checks, not to an agent's title, fluency or statement of completion. An audit adds value when it can be challenged and corrected through the same evidence standard applied to the analysis.

## Appendix A. Evidence locators and version authority

The references identify the retained contemporaneous evidence in this repository. Intermediate Word/PDF process reports were removed from the curated tree; where an episode was documented by such a report, the locator below points to the retained contemporaneous record instead. The complete historical archive (full session transcripts, superseded versions, the original audit.zip/results.zip members and the removed reports) remains in this repository's Git history (commits up to `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`) and in the researcher's external local backup.

| Reference | Source |
|---|---|
| P | [`protocol/plan.md`](protocol/plan.md) v3.0; applicable [`protocol/AGENTS.md`](protocol/AGENTS.md); data dictionary [`protocol/data_README.md`](protocol/data_README.md); frozen definitions and decision rule |
| W | Workflow decision log with verbatim researcher authorizations and closure record [`results/workflow/decisions.md`](results/workflow/decisions.md); isolation report [`results/workflow/isolation_verification.md`](results/workflow/isolation_verification.md) and probe records [`results/error_evidence/isolation_probe.txt`](results/error_evidence/isolation_probe.txt); freeze-record recovery [`results/error_evidence/workflow_prediction_freeze_recovered.json`](results/error_evidence/workflow_prediction_freeze_recovered.json); run manifest [`results/workflow/run_manifest.md`](results/workflow/run_manifest.md) |
| A | Agent A decision log [`results/agent_a/decisions.md`](results/agent_a/decisions.md) (Sections 5, 7 and 8 of the removed point-in-time report are documented there; the report itself is preserved at [`results/error_evidence/agent_a_report_point_in_time.md`](results/error_evidence/agent_a_report_point_in_time.md)), with maintenance evidence [`results/error_evidence/agent_a_maintenance_report.md`](results/error_evidence/agent_a_maintenance_report.md) |
| B | Agent B decision log [`results/agent_b/decisions.md`](results/agent_b/decisions.md) and final report [`results/agent_b/report.md`](results/agent_b/report.md), especially development, evaluation and limitations |
| A-BINS | [`results/error_evidence/agent_a_correction_record.json`](results/error_evidence/agent_a_correction_record.json) and the per-threshold assignment summaries [`results/error_evidence/agent_a_assignment_summary_primary.csv`](results/error_evidence/agent_a_assignment_summary_primary.csv), [`..._m15.csv`](results/error_evidence/agent_a_assignment_summary_m15.csv), [`..._m30.csv`](results/error_evidence/agent_a_assignment_summary_m30.csv) |
| B-DEV | [`results/agent_b/decisions.md`](results/agent_b/decisions.md), D-014, D-016 and the chronology clarification |
| B-M | [`results/error_evidence/agent_b_maintenance_report.md`](results/error_evidence/agent_b_maintenance_report.md), Sections 5.1–5.4, and [`results/error_evidence/agent_b_alert_threshold_recomputation.csv`](results/error_evidence/agent_b_alert_threshold_recomputation.csv) |
| EV-W | [`results/workflow/primary/`](results/workflow/primary/), [`results/workflow/robustness_m15/`](results/workflow/robustness_m15/), [`results/workflow/robustness_m30/`](results/workflow/robustness_m30/), using `predictions.csv`, `metrics.csv` and `confirmatory_tests.csv` |
| EV-A | [`results/agent_a/evaluation/primary/`](results/agent_a/evaluation/primary/), [`results/agent_a/evaluation/m15/`](results/agent_a/evaluation/m15/), [`results/agent_a/evaluation/m30/`](results/agent_a/evaluation/m30/), same filenames; frozen and evaluated predictions under [`results/agent_a/predictions/`](results/agent_a/predictions/) |
| EV-B | [`results/agent_b/evaluation/primary/`](results/agent_b/evaluation/primary/), [`results/agent_b/evaluation/thr_1p5/`](results/agent_b/evaluation/thr_1p5/), [`results/agent_b/evaluation/thr_3p0/`](results/agent_b/evaluation/thr_3p0/), same filenames; frozen predictions under [`results/agent_b/frozen_predictions/`](results/agent_b/frozen_predictions/) |
| EV | EV-W, EV-A and EV-B collectively, reconciled with C's consolidated table [`results/audit/saved_comparisons.csv`](results/audit/saved_comparisons.csv) |
| C-MAIN | [`results/audit/audit_report_v3.md`](results/audit/audit_report_v3.md), [`results/audit/audit_records_v3.json`](results/audit/audit_records_v3.json) and the reconciliation outputs [`results/audit/a09_comparison_map.csv`](results/audit/a09_comparison_map.csv), [`results/audit/a11b_aggregate_compare.csv`](results/audit/a11b_aggregate_compare.csv) |
| C-S1 | [`results/audit/`](results/audit/README.md): [`methodological_comparison_v2.md`](results/audit/methodological_comparison_v2.md) Sections 1–7 and 9; corrected v3 result/conclusion sections in [`methodological_comparison_v3.md`](results/audit/methodological_comparison_v3.md); [`audit_addendum_v3.md`](results/audit/audit_addendum_v3.md); [`b01_budget_configs.json`](results/audit/b01_budget_configs.json), [`b02_calibration_reconciliation.json`](results/audit/b02_calibration_reconciliation.json) and [`saved_comparisons.csv`](results/audit/saved_comparisons.csv) |
| C-PROCESS | Researcher authorization of the supplementary audit (verbatim) and its scope: `results/audit/s1_decisions.md` DEC-S1-001 and `results/audit/s1_run_manifest.md`; the authorization text is also quoted in `prompts/agent_c.md`. The delivery-integrity episode cited in Appendix B (decision-log entry appended after delivery-manifest generation; payload frozen again and inventory/manifest regenerated; prior packages preserved) is recorded in `results/audit/s1_decisions.md` (delivery-integrity decision following DEC-S1-003). |
| TAX | [`protocol/bias_taxonomy.json`](protocol/bias_taxonomy.json), [`protocol/audit_ontology.json`](protocol/audit_ontology.json); [`results/audit/bias_coverage_v2.csv`](results/audit/bias_coverage_v2.csv) |
| REVIEW | Verification record for this delivered package: [`results/verification/README.md`](results/verification/README.md), produced by [`code/verification/verify_saved_results.py`](code/verification/verify_saved_results.py) |

**Version rule.** Main `audit_report_v3.md` belongs to the original audit. S1's `methodological_comparison_v3.md` and `audit_addendum_v3.md` correct the later supplement's test reporting; methodological v2 Sections 1–7 and 9 remain operative by explicit reference. The current bias matrix is v2 and the supplementary structured records are v3. Version authority follows the correction's scope, not the highest suffix alone. Older overall reports containing superseded PASS claims were removed from the curated tree and must be read from the Git history or external backup together with the final correction.

## Appendix B. Additional audit and delivery corrections

For completeness, the audit record also includes correction of a decision-log modification after delivery-manifest generation. The payload was frozen again and the inventory/manifest regenerated after the change, with the receipt kept outside the payload. This is a delivery-integrity issue rather than a change to the forecasting analysis. The final package's 48 inventory entries, 49 manifest entries and 50 total members have different intentional inclusion rules; they should not be treated as conflicting counts. [C-PROCESS; C-S1]

B's post-development note also records correction of a draft validation-interval lower bound for S&P-only versus expanding frequency at -2%: 0.000530 rather than 0.000761. The saved analytical result did not change. Transcription was therefore a vulnerability in analyst reporting as well as in C's later synthesis. [B-DEV]

Later publication evidence for A supersedes its earlier report's statement that publication was not yet attested. Such receipts identify the historical delivery checked; they do not prove historical blinding or publication of a new consolidated submission. Preserving that distinction prevents administrative completion from being mistaken for additional scientific validation.
