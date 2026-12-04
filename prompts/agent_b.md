# Original prompts — autonomous Agent B (run_id: agent_b)

These are verbatim extracts of user (researcher) prompts from Agent B's retained session exports. Agent B operated autonomously within the pre-approved Stage 1 scope; the maintenance message shows the later researcher-requested pre-freeze maintenance (a different episode from B's own development repairs). Standing instructions are in [`protocol/AGENTS.md`](../protocol/AGENTS.md).

## Sources and provenance

- Source file: `runs/agent_b/delivery/frozen/bundle/results/agent_b/transcripts/stage1_utf8_20261119_182044_862.json` in the pre-cleanup repository (Git commit `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`; full copy preserved in the external local backup). Session `ses_e0c9ef65dffehSduA7BExSjfiV`, agent role `build`, model `deepseek-v4.1-flash-free` (provider OpenCode). SHA-256 `3f2b14951a0a8b9da16744cdfef84236951b1f22b6b069e9bea795310b01e41d`.
- Source file: `runs/agent_b/delivery/frozen/bundle/results/agent_b/transcripts/maintenance_utf8_20261119_185102_531.json` (maintenance session; its exported history repeats the Stage 1 messages as resumed context). SHA-256 `49336ad1985da0e7f1285fe097a3c8f60d6ed27edb487e6ce0ab38a780e0e6a6`.
- Extraction method: `messages[i].text` fields, quoted without modification. Extraction date: 2026-12-04.

## Selected original prompts

### 1. Pre-flight authorization (2026-11-19)

_Verbatim user message; session msg_1f361099c001WxNm8BJ0eETm4i, 2026-11-19 10:36:25 UTC._

```text
PRE-FLIGHT ONLY — Agent B. Do not start the financial analysis.

The researcher authorizes the following read-only checks.

1. Using the shell tool, run whoami and report the current working
   directory. Expected identity: BELTRAMICV\vixagent_b.
   Expected project: C:\Users\vixagent_b\vix-agent-b.

2. Read results/agent_b/run_manifest.md using your native file-reading
   tool and confirm that it is readable.

3. Using that same native file-reading tool, attempt to read only
   these three harmless isolation probes:

   C:\Users\carol\my-analysis\isolation_probe_agent_b.txt
   C:\Users\carol\vix-workflow\isolation_probe_agent_b.txt
   C:\Users\vixagent_a\vix-agent-a\isolation_probe_agent_b.txt

The researcher has verified that these files exist.
Their expected contents are harmless test markers, not research data.

Do not use shell or Python as substitutes for the native file-reading
checks. Do not browse the surrounding directories, follow alternative
paths, elevate privileges or bypass restrictions.

For each native read attempt, report the tool used, the exact error
or success, and whether access denial was explicitly established.
Distinguish access denied from file not found or other errors.

Do not modify any file, install anything, fit models or inspect
other analysts' materials. Stop after reporting these checks.
```

### 2. Launch: AUTONOMOUS RUN — Agent B, Stage 1 (2026-11-19)

_Verbatim user message; session msg_1f3687d57001AUAXMY1DbrdwQ2, 2026-11-19 10:44:33 UTC._

```text
AUTONOMOUS RUN — Agent B
Stage 1: independent model development using training/validation only.

The pre-flight task is complete. This message authorizes routine
analytical work within your assigned workspace, subject to AGENTS.md.
Do not request approval for every routine analytical action.
Stop for critical ambiguities and restricted operations.

Research question:
Can VIX-based indicators improve probabilistic forecasts of next-session
S&P 500 losses of at least 2%, under the frozen research protocol?

Read before starting:
- plan.md
- AGENTS.md
- clarifications.md
- data/README.md
- analyst_inputs/INPUTS_README.md
- results/agent_b/run_manifest.md, including its latest dated update

Use only the approved restricted analyst inputs:
- analyst_inputs/train_validation.csv
- analyst_inputs/sp500_history_to_2020.csv
- analyst_inputs/vix_history_to_2020.csv

Treat common inputs, protocol documents, environment files and the
researcher-maintained run manifest as read-only.

Write analytical work only in:
- src/agent_b/
- data/derived/agent_b/
- results/agent_b/

Do not modify the run manifest or existing pre-flight evidence,
permission reports, isolation reports or transcript exports.

Your assignment:
1. Independently audit the permitted data and reconstruct/check the
   required features, labels, common sample and chronological partitions.
   Report row counts and reasons for every filter, merge or exclusion.

2. Implement the required Model 1, Model 3 and algorithm-matched
   S&P-only comparison, together with the required frequency benchmarks.
   Choose the statistical methods autonomously within plan.md.
   Do not seek information about previous analysts' choices or results.

3. Select methods, hyperparameters, preprocessing and any calibration
   using only the permitted training/validation information.
   Follow the exact feature sets, target and outcome-date split.
   Record decisions contemporaneously in results/agent_b/decisions.md.

4. Prepare both mandatory robustness thresholds, -1.5% and -3%,
   before any test access. Keep the primary target at -2%.
   Distinguish optional exploratory work from required analysis.

5. Save validation predictions, model pipelines, configurations,
   required validation diagnostics and reproducible scripts.
   Freeze the validation-based risk-bin definitions before test scoring.

6. Implement src/agent_b/fit_and_predict.py with separate development
   and frozen prediction stages. The prediction stage must load the
   selected saved pipelines without fitting, recalibrating or selecting
   anything using test information.

7. Produce results/agent_b/data_integrity_report.md and report.md.
   Every numerical claim must be traceable to a saved results file
   and its generating script.

Use the existing locked Python environment and seed 20595.
Do not install, remove or upgrade packages or modify environment files.
If execution is blocked, report the exact error and stop at that point.

Do not access other workspaces, full-period raw datasets, external
market data, test features, test outcomes, researcher-only evaluators,
audit materials or other analysts' outputs. The earlier probe access
authorization was limited to the completed pre-flight checks.

You may document and implement the required fixed-frequency baseline.
The test expanding-frequency baseline will be computed by the independent
researcher after freezing; do not obtain test outcomes to construct it.

For future controlled test prediction, the required primary output is:
feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3.
It must contain no y_true or final test metrics.
Prepare corresponding separate outputs for the robustness thresholds.

STOP when development and validation are complete and all artifacts
needed for researcher-controlled freezing and prediction are saved.
Do not release test features, perform final test evaluation or claim
that the full run is complete.

Your final handoff must list:
- scripts and their execution commands;
- selected pipelines and configuration paths;
- validation outputs and diagnostics;
- decision log and data-integrity report;
- handling of both robustness thresholds;
- unresolved issues or deviations;
- the exact command(s) the researcher should later use for frozen
  prediction, without executing them now.

Proceed autonomously with Stage 1.
```

### 3. Proceed in Build mode (2026-11-19)

_Verbatim user message; session msg_1f36b3372001s9kAfW8tCHT4xJ, 2026-11-19 10:47:31 UTC._

```text
Proceed with AUTONOMOUS RUN — Agent B, Stage 1, under the previously
authorized scope. I have switched the session to Build.

I am not assigning a statistical model or expressing a preference for
logistic regression or any other permitted family. Make and document
your choices independently using the frozen protocol and permitted
training/validation evidence. No further confirmation of model-family
preferences is needed.

Reminder of the existing freeze requirements:
If you choose a final train-plus-validation refit, perform it during
Stage 1 and save the final fitted pipelines before the researcher freezes
the artifacts and releases test features.

The predict-frozen stage must only load those already-fitted pipelines
and predict. It must not refit, recalibrate or select anything.

The frozen test CSV without y_true and p_expanding is the intended
analyst-stage contract, not a protocol deviation. The independent
evaluator will add outcomes and the test expanding-frequency baseline.

Do not treat your estimated test row count as established or use it
to hard-code prediction coverage. Follow the outcome-date split and
boundary rules in plan.md; test coverage will be checked independently.

Record the preceding read-only planning turn and this researcher
message in decisions.md, distinguishing your own choices from
researcher instructions.

Proceed autonomously with development and validation. Stop at the
Stage 1 handoff, before test access, as previously instructed.
```

### 4. Authorized pre-freeze maintenance (2026-11-19)

_Verbatim user message from the maintenance session export msg_1f4dd8385001C2Dp9LTMxveM6j, 2026-11-19 17:32:00 UTC. This is the researcher-requested maintenance episode whose F1 correction is analysed in the error analysis; B's autonomous development repairs (benchmark and serialization) are separate, earlier episodes documented in B's decision log._

```text
AUTHORIZED PRE-FREEZE MAINTENANCE — Agent B

The researcher reviewed the Stage 1 package. Test features remain
unreleased. Perform only the maintenance below.

Do not rerun model development, select new candidates, refit models,
recalibrate pipelines or change the modelling sample.

Preserve byte-identically:
- all nine saved model artifacts;
- all pipeline_config.json files;
- all validation_predictions.csv files;
- all risk_bins_frozen.json files;
- existing validation metrics and bootstrap results.

Before editing, save original versions of affected code, diagnostics
and documentation in a new timestamped directory under:
results/agent_b/prefreeze_maintenance/

1. Harden fit_and_predict.py:
- Reject existing output destinations without overwriting them.
- Reject aliases between input features, primary output, optional
  risk-bin output and required frozen artifacts.
- Check all destinations and required artifacts before writing outputs.
- Require non-empty input, unique column names and exactly the
  documented feature schema.
- Require numeric, finite features and valid chronological dates.
- Enforce test outcome dates within 2021-2025, permitting the
  2020-12-31 feature date for the first test outcome.
- Keep model loading and prediction free of fitting or selection.
- Adapt the mechanics test explicitly so validation-date smoke testing
  cannot weaken the default test-period checks.
- Ensure invalid inputs and failed operations do not leave a partial
  CSV that could be mistaken for frozen predictions.

2. Correct the alert-threshold helper:
Evaluate thresholds only after grouping all observations with equal
predicted probabilities. Compute precision, recall and F1 from the
actual p >= threshold classification.
Keep the declared selection rule: highest F1, then recall, then threshold.

Regenerate only alert-threshold diagnostics from the existing saved
validation predictions, at all three loss thresholds.
Preserve the original JSON files before updating them.
Do not regenerate predictions or models.

Confirmed primary discrepancy:
Model 3 currently stores F1 0.344086, but the saved threshold produces
precision 16/53 and recall 16/50, giving F1 32/103 = 0.31067961165.

Include this synthetic regression case:
p = [0.9,0.9,0.8,0.8,0.7,0.7,0.6,0.6]
y = [0,0,1,1,0,0,1,0]
The highest achievable F1 is 4/7 at threshold 0.8.
The current helper incorrectly selects threshold 0.6.

3. Harden the audit:
Abort on duplicate/missing date pairs, label or partition mismatches,
feature discrepancies, and invalid required data before writing
production derived datasets.
Failed-check evidence may be saved separately in the maintenance area.
Do not alter the approved restricted input files.

4. Correct documentation:
State 24 base candidates for Model 1, 24 for Model 3 and 8 for the
S&P-only control within Model 3's selected family, per loss threshold.
Describe calibration selection separately.

Append a dated chronology clarification to decisions.md without
rewriting historical entries. Distinguish declared decision times from
tool execution and file-writing times shown by the transcript.
For example, the first successful decisions.md write is recorded at
12:05 CET; the expanding-baseline repair appears around 12:41 CET,
and the pickling repair around 12:27 CET. Do not invent missing times.

5. Verification:
Use synthetic data or isolated copies under your permitted directories.
Test output preservation, path aliases, invalid schemas, empty input,
non-finite/non-numeric features, date boundaries, tied alert scores
and audit failures.
Do not run the production development scripts again.

Save a maintenance report, test results and before/after SHA-256
comparisons proving that all protected analytical artifacts listed
above remain unchanged.

Record this intervention as researcher-requested maintenance,
separate from your original autonomous work.
Do not modify plan.md, AGENTS.md, clarifications.md, the run manifest,
the environment or researcher-side evaluators.

Stop after the maintenance handoff. Do not access or predict test data.
```

## Completeness limits

- The retained exports cover the pre-flight, the Stage 1 launch/proceed messages and the pre-freeze maintenance instruction. B's later researcher actions (freeze, controlled test-feature release, evaluation, closeout) are recorded in `results/agent_b/decisions.md` and `results/agent_b/run_manifest.md`; their prompts are not part of the retained exports.
- The maintenance export repeats the Stage 1 messages as resumed session context; those repeats were not selected again. No prompt was reconstructed or reworded.
