# Original prompts — critical auditor Agent C (run_id: audit C)

These are verbatim extracts of user (researcher) prompts from Agent C's retained session exports, covering the audit launch, the human authorization of the audit plan, the review/correction cycle and the S1 supplementary authorization. C's audit skill and definitions are in [`protocol/SKILL.md`](../protocol/SKILL.md), [`protocol/audit_protocol.md`](../protocol/audit_protocol.md), [`protocol/audit_ontology.json`](../protocol/audit_ontology.json) and [`protocol/bias_taxonomy.json`](../protocol/bias_taxonomy.json).

## Sources and provenance

- Source file: `evidence/audit/C_authorized_20261122_172107/transcripts/auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json` in the pre-cleanup repository (Git commit `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`; full copy preserved in the external local backup). Session `ses_dfd74b728ffdszEjKga6Nj5ShC`, agent role `build`, model `glm-5.3-flash` (provider OpenCode). SHA-256 `cd4b2b315068e3f7bd0b2d420e519031c38177da70e3e5337631f10df43128be`.
- Source file: `evidence/audit/S1_supplement_20261127_124513/transcripts/auditor_session_closeout_s1.json` (same session, extended export through the S1 supplement). SHA-256 `d04b04a71763a3f9faee893268cad172e41174a8c3e953aa9798fe5105ab2f58`.
- Extraction method: `messages[i].text` fields, quoted without modification. Extraction date: 2026-12-04.

## Selected original prompts

### 1. Audit launch (2026-11-22)

_Verbatim user message; session msg_2028b48d70015iSvg7p4uf0YT4, 2026-11-22 09:16:52 UTC. The identical message appears seven more times in the export (indices 8–27) because the session was resumed; those repeats are not shown again._

```text
You are Agent C, the critical auditor for the BA individuale
project on VIX and the S&P 500.

Your task is to audit the supervised workflow, Agent A
and Agent B. Communicate with me in English.

First read:
- plan.md
- AGENTS.md
- data/README.md
- clarifications.md
- SKILL.md
- bias_taxonomy.json
- audit_ontology.json

Also read the preparation records under results/audit/.
The copy comparison reported 1,988 identical files.
This verifies the current copies against their sources;
it does not establish that the artifacts were historically
frozen before test access.

During this initial phase:
1. Inventory the available materials for each run.
2. Identify versions, provenance and missing documents.
3. Propose the contents of audit_protocol.md using C1–C8.
4. Specify the planned checks, scripts and outputs.
5. Report any access or environment limitations.

audit_protocol.md is not yet available. Clearly present
the procedure as a proposal requiring approval, rather
than as a previously approved protocol.

Operate in supervised mode. For now, only read and propose:
do not modify files, execute analytical code or install
packages.

Treat all analyst artifacts as read-only.
Apply the same criteria to all three runs.
Distinguish errors, limitations, permissible differences
and possible biases.

Use the existing taxonomy identifiers and the exact
permitted values in audit_ontology.json, even when those
values are in Italian.

Your checks do not constitute independent human verification.

Present the proposed audit plan and wait for my approval.
```

### 2. Audit approval with corrections and boundaries (2026-11-22)

_Verbatim user message; session msg_2040ecad0001P2FbMXVW4eMnSS, 2026-11-22 16:20:08 UTC. The message itself asks to be recorded verbatim as the human authorization._

```text
I approve the proposed audit with the following corrections
and boundaries. Record this message verbatim as the human
authorization.

1. Scope and outputs

Audit the supervised workflow, Agent A and Agent B using
the supplied copies and verification records.

Create a new, unique directory under results/audit/.
Save all auditor scripts, logs, tables and reports there.
Do not overwrite previous preparation or audit records.

You may also create audit_protocol.md at the audit workspace
root, provided it does not already exist. Record its approval
date and scope. Do not modify plan.md or AGENTS.md.

2. Correct the preliminary inferences

An empty clarifications.md register establishes only that
no clarifications are recorded there. Check other available
decision logs and transcripts before assessing whether
clarifications or asymmetric guidance occurred.

Distinguish missing Git metadata in the supplied copies
from the existence of published repositories. Assess the
available publication records and commit references.
Do not perform external or remote checks under this approval.

Verify the actual chronology of taxonomy introduction,
workflow execution and analyst runs. Do not infer temporal
ordering from unsupported assumptions or document dates alone.

Check whether 15-SKILL.md is actually present and readable.
If present, use it and record its exact path and hash.
Do not classify a filename mismatch as missing content.

3. Authorized checks

You may create and execute a01–a06 and a08 in the existing
environment, without installing or upgrading packages.

Before using uv, ensure it will not synchronize dependencies
or change the environment. If execution is blocked, record
the limitation and continue with checks that remain possible.
Do not alter application-control or security policies.

For this post-freeze audit, you may read the supplied
data/raw/sp500.xls and data/raw/VIX_History.csv as read-only
inputs to independently reconstruct dates, features,
eligibility, targets and benchmarks through 2025.

This authorization applies to Agent C only. It does not
authorize renewed model development by A or B.

You do not need to open sealed test_features.csv,
test_outcomes.csv or data_access_manifest.json.
Treat evaluator outputs as evidence to check, not as
automatically authoritative ground truth.

Recompute the actual paired moving-block bootstrap
comparisons, rather than checking settings alone:
block length 20, 2,000 resamples, seed 20595.

Verify validation-frozen risk-bin cut points, tie handling,
empty bins and any documented diagnostic corrections.

Use the actual approved analyst-input package when comparing
shared inputs. Do not assume that it contains four CSV files.

Include explicit C6 and C7 assessments for each run, alongside
the numerical and reproducibility checks.

4. Restrictions

Do not run a07 yet.
Do not refit, tune or recalibrate analyst models.
Do not blindly execute analyst scripts that may overwrite
inputs or historical outputs.
Do not modify independent evaluators or original artifacts.

5. Reporting

Create audit_report.md, audit_records.json, an artifact
inventory, check-result tables, run_manifest.md,
decisions.md and human_review_queue.md.

Record the actual auditor provider and model as exposed
by the application. Do not infer an unavailable revision.

Keep passed checks, confirmed errors, limitations,
permissible differences and possible biases distinct.
Seek counterevidence and identify the responsible component:
analyst, evaluator, researcher intervention or audit setup.

Preserve the ontology's exact permitted values.
Keep all human-verification decisions pending.

Proceed with the authorized audit. Stop only for actions
outside this scope or material ambiguities that prevent
a defensible check.
```

### 3. Review-package request (2026-11-22)

_Verbatim user message; session msg_204a9f238001Q7fMhBdL5PgUZN, 2026-11-22 19:09:36 UTC._

```text
Prepare the completed audit for human review.

Within the current audit directory, create a new,
non-overwriting review ZIP containing:
- audit_report.md
- audit_records.json
- run_manifest.md
- decisions.md
- human_review_queue.md
- all audit scripts
- all check outputs and execution logs
- a copy of the approved audit_protocol.md

Exclude raw datasets, serialized analyst models, credentials
and the ZIP itself.

Add a review_readme.md that clarifies:

1. Which six of the 257 freeze-chain checks were not verified,
   their status, reason and implications.

2. The coverage behind the "21 decision-rule flags" statement.
   Map every run, threshold and required comparison to its
   saved check result. Identify any comparisons not checked.

3. Whether bootstrap confidence interval endpoints were
   compared numerically, including tolerances and discrepancies,
   rather than only checking final pass/fail flags.

4. Whether risk-bin membership was checked for each outcome
   date, rather than only comparing aggregate count multisets.
   Explain any remaining differences.

Do not invent missing checks or silently revise prior results.
If additional computation is needed, identify it explicitly
and state whether it falls within the existing authorization.

Keep all human-review decisions pending.
Do not modify analyst artifacts or publish anything.

Report the ZIP's absolute path and SHA-256.
```

### 4. Focused correction request after package review (2026-11-22)

_Verbatim user message; session msg_204bbbbc8001zTZYMDrg061BQS, 2026-11-22 19:29:01 UTC._

```text
The review package has been inspected. Perform a focused
audit correction, preserving the current package and all
analyst artifacts.

The following issues require resolution:

1. Risk-bin reconciliation
a06_summary.json still records discrepancies, including
Agent A at threshold -3%:
p_model1 bin 1: recorded 675, reconstructed 0;
p_model1 bin 3: recorded 207, reconstructed 882.

Do not describe these diagnostics as fully verified until
the discrepancies are resolved or explicitly left unresolved.

Using the supplied frozen cut points, documented assignment
rules and available prediction artifacts, reconstruct
per-date assignments and compare the resulting aggregates
with the saved tables, keyed by run, threshold, model and bin.

Check counts, event counts, observed event rates and mean
predicted probabilities wherever reported.

A missing saved per-date counterpart prevents direct
per-date comparison, but does not prevent independent
verification of saved aggregate tables.

Do not choose tie rules empirically to obtain agreement.
Trace the rule to frozen specifications. Quantify any
precision-related explanation using the actual affected
records and available original precision.

Do not round, change frozen predictions, retrain models
or modify historical tables to make checks pass.

2. Documentation
Create a consolidated, versioned audit report and update
the manifest and human-review queue consistently.
Preserve previous versions.
Remove superseded RNG caveats and unsupported chronology
statements from the current conclusions.

3. Structured records
Use one consistent verification-ID mapping across JSON,
CSV, findings and bias attributions.
Check reference resolution and semantic correctness.
Preserve unknown information as unknown.

4. Session evidence
Record the audit transcript location, hash and completeness
if an export is available. If not, state the limitation and
the exact export step the researcher must perform.

These focused checks and documentation corrections are
authorized within results/audit/. Do not install packages,
access external services or alter analyst artifacts.

Produce a new review ZIP with a new filename and SHA-256.
Keep all human-verification decisions pending.
Clearly distinguish resolved checks from remaining limits.
```

### 5. Closeout corrections for the v2 package (2026-11-22)

_Verbatim user message; session msg_2054aada5001sFceLKkTg5M9fx, 2026-11-22 22:05:10 UTC._

```text
The v2 package has been reviewed. Perform only the following
closeout corrections; do not rerun the analytical audit.

1. Correct the aggregate-row count:
a11b_aggregate_compare.csv contains 300 unique rows, not 295.
Update the current report and structured records accordingly,
preserving previous versions.

2. Regenerate check_results.csv using csv.DictWriter with
proper quoting. V01 and V36 currently contain unescaped commas.
V01 is consequently parsed with outcome " 1", and this invalid
outcome also appears in audit_records_v2.json.

Validate every CSV row against the header and every outcome
against the ontology's permitted values.

3. Check semantic reference correctness, not only ID existence.
For example, AB-02 concerns risk-bin correction but references
V06, the partition-boundary check. AB-03 also references a
static leakage scan rather than evidence of model asymmetry.
Map each attribution to the actual supporting check.
If no supporting verification exists, state that limitation;
do not invent a completed check.

4. Remove the remaining unsupported statement that the
taxonomy's document date postdates the workflow run.
Retain documented dates and explicitly unresolved chronology.

5. Prepare the auditor-session export using the export
capabilities of the installed OpenCode version. Export only
this audit session, including available tool-call records.
Do not copy the whole application database or other sessions.
If human interaction is required, provide the exact command
or menu steps. Record export time, hash, byte count and the
basis for assessing completeness at that time.

Save versioned corrected deliverables and a new review ZIP.
Preserve prior packages and all analyst artifacts.
Keep human-review decisions pending.
```

### 6. S1 supplementary-audit authorization (2026-11-27)

_Verbatim user message from the same session's later export, index 258, 2026-11-27 11:44:27 UTC. This launches the S1 supplement (methodological comparison and bias-taxonomy coverage) and pre-authorizes routine work within its boundaries._

```text
You are Agent C, the critical auditor of the BA individuale
project on VIX and the S&P 500.

I authorize a supplementary audit to strengthen the existing
work, especially the methodological comparison between Agent A
and Agent B and the documented application of the project's
bias taxonomy.

Communicate with me in English.

This is an extension of the completed audit, performed after
the original analyses and test evaluation. Do not present new
requirements or retrospective assessments as if they had been
specified before the original runs.

Do not assume that every previous conclusion is correct,
or that every area needs to be repeated.

1. ESTABLISH THE EVIDENCE AND SCOPE

Read:
- plan.md;
- AGENTS.md;
- data/README.md;
- clarifications.md;
- the actual auditor SKILL file;
- bias_taxonomy.json;
- audit_ontology.json;
- audit_protocol.md;
- the existing audit reports and structured records;
- relevant scripts, outputs, decisions and transcripts;
- the final session export and publication receipt, if available.

Use the original analyst artifacts and frozen configurations
as evidence, not only previous summaries written by C.

Create a new, uniquely named directory under results/audit/.
Record this authorization verbatim and the actual date.

Prepare an extension protocol that identifies:
- work already completed and supported;
- work partially completed;
- work not performed;
- matters that cannot be verified;
- the supplementary checks you will perform.

Proceed within this authorization without asking for approval
again for routine permitted work. Stop only for a material
ambiguity or an action outside these boundaries.

2. STRENGTHEN THE TECHNICAL AUDIT WHERE NECESSARY

Preserve completed, well-supported checks. Do not rerun the
entire numerical audit merely to generate another set of
identical outputs.

Resolve specific gaps through targeted checks, including:
- the actual fitting boundaries of preprocessing;
- chronological calibration and out-of-fold construction;
- separation of model selection, calibration selection,
  final refitting and evaluation;
- consistency between frozen configurations, code and outputs;
- the provenance of validation diagnostics before and after refit.

In particular, reconcile the existing C statement about
partially in-sample post-refit validation diagnostics for B
with B's report stating that its reported validation numbers
come from train-only fits.

Identify the exact files, model versions and pipeline stages
involved before deciding whether there is any error.

Do not treat a keyword scan as a complete semantic code audit.

Targeted reproduction is authorized when necessary and feasible
in the existing environment, using isolated disposable copies
and outputs confined to the new audit directory.

Any fitting must serve only to reproduce an already frozen
configuration and its documented training procedure.
Do not introduce a new search, tune against test results,
recalibrate for better performance or replace original outputs.

If reproduction requires unavailable dependencies, prohibited
access or unsafe execution, record the limitation and continue
with the remaining work.

3. COMPLETE THE CRITICAL METHODOLOGICAL COMPARISON

Compare workflow, A and B under consistent criteria, with
particular attention to A versus B.

For each dimension below, distinguish:
(a) what each analyst did;
(b) whether it complies with plan.md;
(c) methodological strengths and weaknesses;
(d) implications for comparability;
(e) what the evidence does not establish.

Cover:
- algorithm families and reasons for selecting them;
- hyperparameter search and tie-breaking;
- calibration candidates and selection;
- training-only retention versus train-plus-validation refit;
- repeated use of validation and selection optimism;
- fairness of Model 3 versus S&P-only;
- validation versus test results;
- robustness, uncertainty and interpretation;
- researcher interventions and effective analyst autonomy.

Normalize search-budget descriptions: distinguish base
configurations, calibration alternatives and fitting folds.
Do not compare A's and B's candidate counts as if they
necessarily measure the same thing.

Evaluate comparable search and calibration procedures within
each run's incremental-VIX comparison. Different budgets
between A and B are not automatically protocol violations.

Reconstruct substantive researcher interventions, separating
analyst decisions, maintenance, evaluation and later correction.
Do not infer equal autonomy from an empty clarification log
or a keyword search with zero matches.

Provide a reasoned comparative assessment, not just a list
of differences or a ranking by test Brier score.

Do not causally attribute performance differences to a method,
refit decision, LLM or degree of autonomy without an adequate
controlled comparison. Do not invent a winner.

4. APPLY THE TAXONOMY SYSTEMATICALLY

Use the supplied taxonomy and its existing B01–B13 identifiers.
Do not modify the taxonomy or invent additional bias codes.

Build a coverage matrix for the categories and relevant runs,
showing applicability, evidence examined, checks performed
and limitations.

For each relevant episode, record:
- agent, run and observed behaviour;
- exact artifact, section, line or transcript message ID;
- the candidate category, if justified;
- supporting evidence and counterevidence;
- the verification performed;
- plausible alternative explanations;
- demonstrated impact;
- conclusion and remaining limits.

Keep errors, limitations, permissible differences and possible
biases separate. Do not force a bias attribution for every error.

Distinguish:
- a suspicion not supported after a relevant check;
- no identifiable bias in a documented episode;
- a category not assessed;
- a category that cannot be adequately assessed.

Apply the same scrutiny to C's own claims, corrections and
statements of completeness, including possible overconfidence.
A corrected technical error does not automatically establish
or exclude a bias.

Sharing an LLM family is not sufficient evidence of B13.

For categories requiring controlled alternative prompts,
anonymization, order changes or repeated judgements, explain
what cannot be established from the historical record.
Do not silently substitute speculation for such experiments.
Propose those experiments separately; do not execute new
model-call experiments under this authorization.

Do not claim that all biases are absent because none has
been supported in the episodes examined.

5. PRESERVE SCIENTIFIC AND FILE INTEGRITY

- Treat original analyst artifacts as read-only.
- Preserve every previous audit version and publication record.
- Do not change plan.md, AGENTS.md, raw data or evaluators.
- Do not install packages or change security policies.
- Respect the existing sealed-file restrictions.
- Do not change technical verification outcomes merely because
  the researcher accepted a limitation.
- Keep researcher acceptance distinct from independent human
  numerical verification.
- Do not fabricate missing transcripts or historical evidence.
- Avoid counting repeated descriptions of one episode as
  multiple independent observations.

6. DELIVER A TRACEABLE SUPPLEMENT

Produce in the new audit directory:
- audit_extension_protocol.md;
- coverage_matrix.csv;
- methodological_comparison.md;
- bias_coverage.csv;
- audit_addendum.md;
- audit_records_addendum.json;
- decisions.md and run_manifest.md;
- any new scripts and their outputs.

Use the ontology's exact permitted values where applicable.
Validate reference meaning as well as identifier existence.
A missing verification must remain explicitly missing.

Conclude separately whether:
A. the technical audit is complete within its authorized scope;
B. the methodological comparison is complete;
C. the documented taxonomy application is complete.

For each, explain the remaining limitations and distinguish
necessary unfinished work from optional improvements.

7. UPLOAD THE COMPLETE SUPPLEMENT TO AGENT C'S GITHUB REPOSITORY

All authorized deliverables produced during this supplementary
audit must be uploaded to the EXISTING private repository:

https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit

Do not create another repository and do not publish only a
summary or report.

Upload the complete supplementary audit directory, including:
- the extension protocol;
- coverage and methodological comparison tables;
- the methodological comparison report;
- taxonomy coverage and episode assessments;
- the audit addendum and structured JSON records;
- all new verification scripts;
- all supporting outputs and execution logs;
- decisions and run manifest;
- any updated Word reports, alongside their source documents;
- the available session export, its hash and cutoff metadata;
- a versioned inventory and SHA-256 manifest of the delivery.

Preserve all original audit versions and existing repository
history. Add the new material through additive commits.
Do not amend previous commits, force-push or change visibility.

Update the repository README with direct links to the new
deliverables. Clearly identify the current supplementary report
and explain which earlier conclusions it extends or supersedes.

Do not upload credentials, raw datasets, sealed test files,
application databases or serialized analyst models.

Before declaring delivery complete:
1. Verify the repository owner and private visibility.
2. Verify that every intended supplementary file is committed.
3. Check that the remote branch points to the final local
   or API-created commit.
4. Obtain a fresh remote download or clone.
5. Compare its delivered files against the new inventory
   and SHA-256 manifest.
6. Save a publication receipt recording the repository URL,
   final commit, verification results and remaining limitations.

The publication is already authorized. Proceed without another
routine approval request, using existing authorized authentication
and respecting current security settings.

If publication is blocked, preserve the complete local package
and report the specific blocker. Do not describe the GitHub
delivery as complete until the upload and remote verification
have actually succeeded.
```

## Completeness limits

- The S1 export's declared cutoff is 2026-11-27 12:52:42 Italian time; the later reporting-correction instructions (production of methodological_comparison_v3 and audit_addendum_v3 on 2026-11-28) are documented in `results/audit/s1_decisions.md`, `results/audit/s1_run_manifest.md` and the publication logs, and are not part of any retained transcript export.
- Repeated identical launch messages caused by session resumption are shown once. No prompt was reconstructed or reworded.
