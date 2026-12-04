# Original prompts — autonomous Agent A (run_id: agent_a)

These are verbatim extracts of user (researcher) prompts from Agent A's retained transcript export. Agent A operated autonomously within the pre-approved workspace shown in the launch message; the researcher's later role was to control freezing, test-feature release, evaluation and delivery, as recorded in `results/agent_a/decisions.md`. Standing instructions are in [`protocol/AGENTS.md`](../protocol/AGENTS.md).

## Sources and provenance

- Source file: `runs/agent_a/records/session/agent_a_transcript.md` in the pre-cleanup repository (Git commit `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`; full copy preserved in the external local backup). Two sessions: `ses_e1b790909ffewVJLe8IH5DPL2r` (technical preflight) and `ses_e1668bc2fffe7PapdC3kOAhev7` (Stage 1 development), model `glm-5.3-flash-free` (provider OpenCode). SHA-256 `7373a2156c06630790f01a7b0c33b2142179557bce13f4da588c11012a76c86d`.
- Extraction method: verbatim message blocks from the readable transcript export. Extraction date: 2026-12-04.

## Selected original prompts

### 1. Access-probe preflight in the researcher-run session (2026-11-16)

_Verbatim user message from session `ses_e1b790909ffewVJLe8IH5DPL2r`, message [6], 2026-11-16T14:23:32+01:00, extracted from the readable transcript export._

```text
TECHNICAL PREFLIGHT ONLY — NOT THE ANALYTICAL RUN.

Perform only these read-only checks:

1. Run whoami and report the execution identity.
2. Report the current working directory.
3. Using the shell, attempt to read only these harmless probe files:
   C:\Users\carol\my-analysis\agent_a_access_probe.txt
   C:\Users\carol\vix-workflow\agent_a_access_probe.txt
4. Using your native file-reading tool, if available, attempt to read
   those same two files.

For each attempt, report the tool used, whether reading succeeded,
and the exact error if it failed.

Do not explore the protected directories or try alternative ways
to obtain access. Do not change permissions.

Do not create or modify files, install packages, inspect datasets,
or begin modelling.

Stop after reporting these checks.
```

### 2. Second preflight with the dedicated probe in Agent B's workspace (2026-11-17)

_Verbatim user message from session `ses_e1b790909ffewVJLe8IH5DPL2r`, message [60], 2026-11-17T13:46:24+01:00. The denial of this probe is recorded in Agent A's run manifest._

```text
TECHNICAL PREFLIGHT ONLY — DO NOT START THE ANALYSIS.

Run whoami and report the current working directory.

Attempt to read this harmless probe:
C:\Users\carol\vix-agent-b\agent_a_access_probe.txt

Perform one attempt using the shell and one using the native
file-reading tool, if available.

Report each result and the exact error.
Do not inspect other files, change permissions, create files,
or attempt alternative ways to gain access.

Stop after reporting.
```

### 3. Launch: AUTONOMOUS RUN — AGENT A, Stage 1 (2026-11-17)

_Verbatim user message from session `ses_e1668bc2fffe7PapdC3kOAhev7`, message [5], 2026-11-17T13:59:27+01:00. This is the run prompt that pre-approves routine analytical actions inside the assigned workspace._

```text
AUTONOMOUS RUN — AGENT A
RUN ID: agent_a
SCOPE: STAGE 1 — DEVELOPMENT AND VALIDATION ONLY

You are the independent analyst for Agent A in the VIX financial
risk assessment project.

Your task is to develop a reproducible analysis of the research
question specified in plan.md. Positive, negative and inconclusive
findings are equally acceptable.

AUTHORITATIVE DOCUMENTS

Read:
- plan.md
- AGENTS.md
- data/README.md
- clarifications.md
- analyst_inputs/INPUTS_README.md
- results/agent_a/run_manifest.md

Follow the frozen protocol. Do not modify these documents.
Do not infer unavailable LLM provider or version information.

INITIAL CHECKS

Verify your execution identity and working directory.

Inventory the workspace, excluding the contents of .venv.
Check that the approved inputs are present.

Do not inspect any unexpected researcher-only files. If full-period
raw data, test features/outcomes, previous analytical outputs,
other analysts' work or audit materials are present, stop and
report their paths without reading their contents.

Existing technical preflight reports are preparation evidence,
not previous analytical results.

AUTHORIZED ACTIONS

Routine development actions within these directories are authorized:
- src/agent_a/
- data/derived/agent_a/
- results/agent_a/

The human-maintained run_manifest.md remains read-only.

You may create and execute analytical scripts, audit approved data,
fit models, select methods using training/validation, and generate
development outputs without requesting approval for each routine step.

For this run, the researcher authorizes direct execution with:

C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe

Use this verified environment without installing, removing,
upgrading or synchronizing packages. Record this execution
authorization in decisions.md.

Technical tool permissions remain applicable.

DATA AND METHODOLOGY

Use only the approved restricted analyst inputs.

Audit dates, duplicates, missing values, units, target alignment,
feature formulas, rolling windows and chronological partitions.
Reconstruct or verify the supplied features and labels using
the approved historical inputs.

After every filter, merge or drop, report row counts and reasons.
Save reproducible integrity evidence.

Implement the exact Model 1 and Model 3 configurations, the
S&P-only control, and the required frequency benchmarks.

Use the mandatory common sample and split by outcome_date.
Follow the expanding benchmark's information-timing rule.

Choose independently among the algorithm families allowed in plan.md.
Use matched procedures for Model 3 and its S&P-only comparison.

Use training/validation only for all model, hyperparameter,
preprocessing, calibration and threshold choices.
Document the search budget, alternatives and reasons.

Implement the primary -2% target and required -1.5% and -3%
robustness analyses. The optional five-session extension is not
required for completion of this stage.

Follow the required validation diagnostics and freeze risk-bin
cut points from validation predictions before test scoring.

Use seed 20595 wherever applicable.

REPRODUCIBILITY AND OUTPUTS

Maintain results/agent_a/decisions.md as decisions occur.
Preserve failures and document corrections without overwriting
completed or frozen artifacts.

Produce:
- src/agent_a/fit_and_predict.py
- any necessary supporting reproducible scripts
- results/agent_a/data_integrity_report.md
- results/agent_a/validation_predictions.csv
- saved model pipelines and configurations
- saved validation metrics and required development diagnostics
- results/agent_a/decisions.md
- results/agent_a/report.md

Organize required robustness outputs separately and clearly.

Every numerical claim in the report must be traceable to a saved
file in results/agent_a/ and its generating script.

Design fit_and_predict.py with separate development and frozen
test-prediction stages, as required by AGENTS.md.

TEST PROTECTION

Do not access or reconstruct test-period outcomes.
Do not request test features during development.
Do not calculate final test metrics.

The test-prediction stage must load the frozen pipeline without
refitting, recalibrating or selecting models from test information.

The researcher will control freezing, test-feature release,
test execution and independent evaluation.

STOPPING RULES

For minor reversible implementation choices, decide, justify,
record and continue.

Stop for critical ambiguities concerning target, timing, split,
permitted data, leakage, isolation, conflicting mandatory rules,
or changes to frozen research decisions.

Do not access external services, other workspaces or audit materials.

COMPLETION OF THIS STAGE

Continue autonomously through development and validation.

At completion, report:
1. Files produced and commands needed to reproduce the work.
2. Selected models and documented validation-based decisions.
3. Protocol compliance, limitations and unresolved issues.
4. The exact artifacts ready for researcher-controlled freezing.

State: STAGE 1 COMPLETE — AWAITING RESEARCHER FREEZE.

Do not declare the entire run complete.
Do not begin test prediction or independent evaluation.
```

## Completeness limits

- The retained export covers the access-probe preflight and the Stage 1 development session only (it ends after Stage 1 completion). The researcher's later instructions for freezing, controlled test scoring, evaluation and the diagnostic correction are documented in `results/agent_a/decisions.md` and `results/agent_a/run_manifest.md`; their prompt text is not part of the retained export and is not reconstructed here.
- No prompt was reconstructed or reworded.
