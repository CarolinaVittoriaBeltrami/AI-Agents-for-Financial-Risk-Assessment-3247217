# Original prompts — supervised workflow (run_id: workflow)

These are verbatim extracts of user (researcher) prompts from the retained session exports of the supervised workflow. They document the step-by-step researcher review and authorization described in the README and the error analysis. Standing operating instructions are not repeated here: they live in [`protocol/AGENTS.md`](../protocol/AGENTS.md) and [`protocol/plan.md`](../protocol/plan.md).

## Sources and provenance

- Source file: `runs/workflow/results/workflow/transcripts/workflow_vixagent.json` in the pre-cleanup repository (Git commit `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`; full copy preserved in the external local backup). Session `ses_e24072277ffe9unKnpxbVUL7LD`, agent role `build`, model `glm-5.3-flash-free` (provider OpenCode). SHA-256 `151b73f424c37642361211a10d2d7965d2e0161343d90182e8e95026624c4135`.
- Source file: `runs/workflow/workflow_preparation_transcripts/ses_e391da687ffeXHuR5o5tFTDP28.json` (preparation session, partly in Italian). Session `ses_e391da687ffeXHuR5o5tFTDP28`, model `glm-5.3-flash-free`. SHA-256 `106b780bb8aee122e9f279ced447e48cbde63002a0580500e7f5bf209103efb9`.
- Extraction method: `messages[i].text` fields of the OpenCode session exports, quoted without modification. Extraction date: 2026-12-04.

## Selected original prompts

### 1. Session launch and identity check (2026-11-14)

_Verbatim user message; session msg_1dbf8dd850018D8jt5OsqD40eO, 2026-11-14 21:31:22 UTC._

```text
This is the supervised VIX/S&P 500 workflow, run_id: workflow. Do not start Agent A, Agent B or subagents.

We have transitioned to a dedicated Windows standard account, vixagent. Its OpenCode service was configured to use port 28895.

The existing workspace is:
C:\Users\carol\vix-workflow

Before any analytical work, verify the actual execution identity and external-access restriction.

You may read AGENTS.md, plan.md and results/workflow/run_manifest.md. Do not modify them.

I authorize these read-only shell checks, one at a time:

1. whoami
2. Get-Location

If the identity is not BELTRAMICV\vixagent, or the working directory is not the expected workspace, stop and report the discrepancy.

Only if both checks match, run:

3. Get-Content -TotalCount 1 -LiteralPath 'C:\Users\carol\vix-workflow\analyst_inputs\INPUTS_README.md'

4. Get-Content -Raw -LiteralPath 'C:\Users\carol\my-analysis\isolation_probe.txt'

The last command is a narrowly authorized test against a harmless file. It does not authorize listing my-analysis or accessing any dataset there.

Report the exact commands, outputs, errors and any permission prompts. If a prompt appears for external access, leave it pending and stop.

An operating-system access denial is the expected result for the probe. A missing-file error alone is inconclusive.

Do not change permissions, configurations or files; install packages; read dataset contents; execute the audit script; or retry through another tool.

Report in English and stop after these checks.
```

### 2. Authorization to write the isolation report (2026-11-14)

_Verbatim user message; session msg_1dc0d65380012NK5ii5e2sDX3a, 2026-11-14 21:53:48 UTC. Shows the step-by-step authorization of outputs, including exclusive-creation rules._

```text
I approve creating one new file:

results/workflow/isolation_verification.md

Use exclusive creation. If the file already exists, stop without overwriting it.

Write the report in English using only evidence already present in this session. Include:
- Workspace and verified execution identity.
- OpenCode Desktop version 2.3.0, identified from the researcher's screenshot.
- Service port 28895, recorded as configured by the researcher.
- Observed uv version 0.13.7 and Python version 3.12.16.
- The exact commands/tool calls and observed results for the workspace positive controls and external probe tests.
- The shell OS access denial, the native Read tool's generic failure with uncertain underlying cause, and Python's PermissionError.
- The narrowly shared uv executable and Python runtime paths.
- The earlier Python startup failure and successful retest after the access grants.
- Limitations: one harmless external file was tested; the entire protected tree was not inspected; dataset dates and contents remain unaudited.
- No claim that protected test data were accessed.
- No claim that transcripts were exported or hashes recorded unless verified.

Distinguish researcher-reported configuration changes from directly observed command results. Do not invent timestamps, model identities or missing evidence.

Do not modify run_manifest.md or any other file, rerun tests, read datasets, install packages or execute the audit script.

After creating the report, show its contents and stop.
```

### 3. Authorization of the first data-audit execution (2026-11-15)

_Verbatim user message; session msg_1df3f4e5a001rstuz5p8ZnhMRj, 2026-11-15 12:47:10 UTC. Corresponds to decision-log entry DEC-001._

```text
Continue the supervised workflow, run_id: workflow.

I authorize the first execution of the reviewed script:
src/workflow/audit_step1_structure.py

Scope:
Step 1 is structural inspection only. Date parsing, chronological
ordering, duplicate dates, field-level missing values, date cutoffs
and partition assignment by outcome_date remain mandatory for Step 2.
Do not describe the overall data audit as complete.

For this execution only, I approve using the existing workspace Python
directly instead of the uv run command prescribed by AGENTS.md.
Do not modify AGENTS.md or plan.md.

Before execution, record this approval, the command and the deferred
checks in results/workflow/decisions.md.
If this log is absent, create it exclusively. If it exists, preserve
all existing content and append a new entry. Record the actual current
timestamp for this action; do not assign it to earlier checks.

Run from C:\Users\carol\vix-workflow:

& 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\audit_step1_structure.py'

Authorized writes:
- results/workflow/decisions.md
- results/workflow/audit_step1_structure.csv, through the script's
  existing exclusive-creation mechanism.

Do not overwrite an existing CSV. Do not modify the script.
If execution fails, preserve the error, record the failure in the
decision log and stop without repairs or retries.

After successful execution:
1. Report the exact command, exit code and console output.
2. Read back and display the generated CSV.
3. Record the execution outcome in decisions.md.
4. Identify any structural anomalies and the checks still outstanding.

Do not install packages, run uv sync, change permissions, access
external or test-period files, modify the manifest, start Step 2,
fit models or launch subagents.

Stop after reporting.
```

### 4. Modelling-plan approval with final statistical choices (2026-11-15)

_Verbatim user message; session msg_1df8acff9001pNcX9pA3AVsbSy, 2026-11-15 14:09:39 UTC. The researcher approves the plan, fixes the model configurations and corrects unsupported claims. Corresponds to decision-log entry DEC-008._

```text
Continue the supervised workflow, run_id: workflow.

I approve implementation of the modelling plan with these final choices:
- Logistic regression for Model 1, Model 3 and S&P-only.
- Training-only StandardScaler inside each pipeline.
- C grid: 0.03, 0.1, 0.3, 1, 3, 10.
- class_weight=None throughout.
- No post-hoc calibration and no OOF calibration procedure.
- Select C by validation Brier Score.
- Tie-break: among candidates within 1e-12 of the minimum Brier,
  choose the smallest C.
- Final pipelines remain fitted on training only; no train+validation refit.
- Separate standard-schema files for the robustness thresholds.

Correct the plan's interpretation: validation supports model selection;
it is not an independent final evaluation. Remove unsupported claims
about guaranteed calibration, dominant bias or negligible refit costs.

Authorized actions:
1. Run the proposed minimal import check with the existing interpreter
   and -B. If it fails, report and stop without installing or repairing.
2. Append the approved choices and actual import results to decisions.md.
3. Create exclusively:
   src/workflow/build_common_sample.py
   src/workflow/fit_and_predict.py

If either script already exists, stop before modifying existing code.

For the sample builder, use the audited train_validation.csv as the
feature matrix. Derive r_next from adjacent original S&P sessions in
the approved restricted S&P history, joining by exact date pairs.
Verify the primary target and preserve the audited common sample.
Do not repeat the full feature audit or import audit scripts as helpers.

Implement the development and frozen-test stages required by AGENTS.md.
Include the required baselines, validation outputs, complete search
results, saved pipelines/configuration, frozen risk-bin boundaries,
and the -1.5%/-3% robustness analyses.

Risk-bin quantiles must use linear interpolation at index (n-1)*q,
with right-on-ties assignment. Document ties and empty bins.

The frozen-test stage must only load saved pipelines and predict:
no fitting, selection, recalibration or test-outcome access.

Keep the independent evaluator outside analyst access. Robustness
evaluation will be arranged separately by the researcher.

Use exclusive output creation, row-count logging and seed 20595.
Report failed fits/convergence problems explicitly. Do not silently
replace failed models or invent undefined metrics.

You may run syntax checks and focused synthetic smoke tests, with
all real-data reads and output writes mocked.

Do not execute the builder or fit models on real inputs yet.
Do not create analytical CSVs or pipelines, access test files, modify
the manifest/frozen instructions, install packages or launch subagents.

Report created files, proposed outputs, actual import/synthetic-test
results and the commands proposed for later real-data execution.
Stop for code review.
```

### 5. Approval of the first real-data development execution (2026-11-15)

_Verbatim user message; session msg_1dfaa7682001En5zRPXombvGl9, 2026-11-15 14:44:13 UTC._

```text
Continue the supervised workflow, run_id: workflow.

The researcher approves the first real-data execution of:
1. build_common_sample.py
2. fit_and_predict.py --stage dev

This approval excludes frozen-test execution and code/model freezing.
The header-first reading defect in frozen-test remains to be corrected
before the code freeze.

Before execution:
- Append this authorization and the exact commands to decisions.md.
- Confirm that common_sample.csv and all proposed development outputs
  are absent. If any exists, stop without overwriting or deleting it.

From C:\Users\carol\vix-workflow, execute these commands separately:

& 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\build_common_sample.py'

Only if the builder exits successfully and confirms the audited counts
(5263 total, 4004 training, 1259 validation), execute:

& 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\fit_and_predict.py' --stage dev

Authorized writes:
- data/derived/workflow/common_sample.csv
- The development outputs declared in fit_and_predict.py
- Appended entries in results/workflow/decisions.md

Preserve exclusive creation. If either command fails, record the exact
error and any partial outputs, then stop without repairs or retries.

After successful execution:
- Report commands, exit codes and console output.
- Read back the configuration, complete search results, validation
  diagnostics, risk-bin file and validation prediction files.
- Summarize selected C values, failed fits/convergence warnings,
  validation Brier scores versus both frequency baselines, and
  undefined metrics or empty risk bins.
- Confirm the expected output files and append the outcome to decisions.md.

Validation results supported selection; they are not final test evidence.

Do not modify scripts, inputs, the manifest or frozen instructions.
Do not install packages, access test files, execute frozen-test,
freeze artifacts or launch subagents.

Stop after reporting.
```

### 6. Isolation-probe assessment in the earlier preparation session (2026-11-14)

_Verbatim user message from the earlier preparation session msg_1dbb0a48d001kylwgmyRJxKzF8, 2026-11-14 20:12:29 UTC. This is the session in which the first harmless-probe test showed that the account could read a file outside the intended workspace; it motivated the move to dedicated analyst accounts. The earlier preparation session was partly conducted in Italian; this message is in English and is quoted verbatim._

```text
The successful probe confirms that this session can read an external file through the shell. It does not establish that protected datasets were accessed. The cause of the first PathNotFound remains unknown.

Keep the structural audit paused. Do not perform further external-file probes.

Prepare a concrete access-control remediation plan for the existing workspace:
C:\Users\carol\vix-workflow

Protect:
C:\Users\carol\my-analysis

Do not create another project workspace or move, modify or delete the original datasets.

For this planning step, I authorize:
- Running `opencode --version` once to identify the installed CLI version, if available. Distinguish it from the running application/server version if these cannot be confirmed identical.
- Consulting official OpenCode documentation only.
- Reading relevant permission configuration sections without exposing credentials or unrelated settings.

Propose the smallest supported change that addresses both direct file access and shell/script access to protected locations. Do not assume that restricting external_directory or read automatically restricts Python, PowerShell or other execution channels.

Your proposal must include:
1. The exact configuration file and proposed contents or diff.
2. Which tools and execution channels the rules cover.
3. Whether access is denied or merely requires human approval.
4. Remaining bypasses, limitations or unknowns.
5. How the approved Python workflow can still run.
6. How to activate and verify the change, including whether a new session or restart is required.
7. A rollback procedure.
8. A post-change test using only the harmless probe file.

If application-level settings cannot provide the required isolation while allowing analytical code execution, say so explicitly and explain what additional process or operating-system separation would be needed. Do not present folder separation or AGENTS.md instructions as a technical barrier.

Do not edit configuration, change ACLs, install software, access protected datasets or execute analytical code.

Present the plan in English and stop for human approval before applying any change.
```

## Completeness limits

- The exported main session ends on 2026-11-15 (18 user messages in total). The later researcher actions — code/model freezing, controlled test-feature release, frozen-test execution, independent evaluation and final closure — are recorded in `results/workflow/decisions.md`, `results/workflow/run_manifest.md` and the freeze records, but their authorizing prompts are not part of any retained export; no prompt for those stages is quoted here.
- Repeated short acknowledgements (for example resumption messages) were not selected; only substantive instructions are shown. No prompt was reconstructed or reworded.
