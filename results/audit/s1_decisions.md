# decisions.md — Agent C supplementary audit S1_supplement_20261127_124513

Decision ID: DEC-S1-001
Date/time: 2026-11-27T12:45:13+01:00
Run ID: S1_supplement_20261127_124513
Agent role: Agent C — critical auditor
Task: Record the human authorization verbatim
Decision: Record the researcher's supplementary-audit authorization verbatim below. It governs scope, targeted checks, the methodological comparison, taxonomy application, integrity rules, deliverables and publication.
Alternatives considered: None.
Reason: AGENTS.md Section 6.1; auditor skill requires verbatim recording of human responses.
Information available when deciding: The authorization message received in the session.
Expected consequence: All supplementary work is evaluated against this authorization.
Files affected: results/audit/S1_supplement_20261127_124513/decisions.md
Human approval required: Yes
Human response (verbatim, if applicable): The complete verbatim text follows between the markers.

--- BEGIN VERBATIM HUMAN AUTHORIZATION (2026-11-27) ---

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

Do not claim that all biases are absent because none has been
supported in the episodes examined.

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

--- END VERBATIM HUMAN AUTHORIZATION ---

Approval status: Approved.

---

Decision ID: DEC-S1-002
Date/time: 2026-11-27T13:20:00+01:00
Run ID: S1_supplement_20261127_124513
Agent role: Agent C — critical auditor
Task: Supplementary-audit execution decisions
Decision: (1) The completed numerical audit is NOT rerun; targeted checks only (S1-T1..T8). (2) Targeted model reproduction is recorded as infeasible: the only sklearn interpreter (vix-workflow .venv) is blocked by application-control policy (os error 4551) and installing packages is prohibited; the S1-T1 reconciliation rests on code-level and data-level evidence (b02). (3) The Agent C v1-v3 caveat on Agent B's post-refit validation diagnostics is WITHDRAWN: code evidence (03_develop_models.py L396-474 vs L532-562) shows Agent B's reported validation numbers come exclusively from train-only fits; the correction is documented as an Agent C error (SE-01/SE-F-01) with no Agent B implication. (4) The methodological comparison (methodological_comparison.md) covers all ten requested dimensions with (a)-(e) structure, normalizes budgets (base configurations vs calibration alternatives vs fitting folds), and makes no causal attribution and no winner. (5) Taxonomy coverage is a 52-cell matrix (13 categories x 4 agents) with one 'Sospetto' (B09/agent_c, C's own documented pattern of unverified completeness statements) and explicit 'Non valutabile' cells for categories requiring controlled experiments; proposed experiments are listed but NOT executed. (6) Prior audit versions and publication records are preserved; no prior file is modified.
Alternatives considered: Rerunning the numerical audit for identical outputs (rejected by authorization); attributing A/B outcome differences to refit policy or LLM (rejected: no controlled comparison).
Reason: DEC-S1-001 points 2-6.
Information available when deciding: original artifacts, code, saved outputs, decision logs, session store.
Expected consequence: audit_report_v3.md remains unchanged on disk; the correction is documented in the supplement (addendum) rather than silently editing published conclusions.
Files affected: results/audit/S1_supplement_20261127_124513/** only.
Human approval required: Covered by authorization (routine permitted work).
Human response (verbatim, if applicable): null
Approval status: Authorized; pending human review.

---

Decision ID: DEC-S1-003
Date/time: 2026-11-27T12:58+01:00
Run ID: S1_supplement_20261127_124513
Agent role: Agent C - critical auditor
Task: Publication of the supplement
Decision: The complete supplement directory was published additively to the existing private repository CarolinaVittoriaBeltrami/vix-agent-c-audit via the GitHub REST Git Data API (token from Credential Manager, never printed; no git/gh binary installed; no force-push; no amend; visibility unchanged). Publication included: all deliverables, scripts, outputs and logs, the final session export (287 records, cutoff 2026-11-27T12:52:42+01:00, SHA-256 d04b04a7...; as-of-export completeness only), delivery_inventory.json and delivery_manifest.sha256, and a README section identifying the current supplementary report and the one superseded statement. Verification: remote tree == local delivery exactly (blob-level); prior audit files unchanged; fresh zipball download with 28/28 manifest rows hash-verified; owner/private/default-branch checks passed. Final commit 354259cd196e2b6a800e477ddbd7caaab158a0b8 (linear history: closeout deliver -> S1 supplement -> alignment). Receipt: results/audit/publication_20261127_125811_800868/receipt_supplement_s1.json. The researcher approval is not independent human numerical verification.
Alternatives considered: creating a new repository (prohibited); publishing only a summary (prohibited).
Reason: DEC-S1-001 point 7.
Information available when deciding: repository API responses, zipball download, local manifest.
Expected consequence: delivery complete; all human-verification decisions remain pending.
Files affected: remote repository; results/audit/publication_20261127_125811_800868/** (receipt only).
Human approval required: Covered by authorization (publication pre-approved).
Human response (verbatim, if applicable): null
Approval status: Executed; pending human review.

---

Decision ID: DEC-S1-004
Date/time: 2026-11-27T14:10:00+01:00
Run ID: S1_supplement_20261127_124513
Agent role: Agent C - critical auditor
Task: Focused correction of the supplementary audit (closeout-feedback round)
Decision: Six focused corrections performed from existing artifacts (no audit restart, no retraining, no package installation, no security changes, no rerun of completed numerical analyses):
1. Delivery integrity: DEC-S1-003 had been appended to decisions.md AFTER manifest generation (delivered ZIP 27/28 matching). All payload files (including this decisions.md entry) are frozen BEFORE manifest regeneration; the new additive delivery supersedes the mismatched one; prior packages preserved.
2. Workflow validation results: C v1.0 comparison attributed Agent A's incremental validation delta (+0.000416, CI crosses 0) to the workflow. Verified from the workflow's saved outputs: validation_diagnostics.csv/model_config.json give S&P-only 0.038894284061889266 and M3 0.0353118538908932 -> delta +0.00358243017 (point estimate); NO workflow validation CI was ever saved (no CI columns; no validation_bootstrap.csv in the workflow results); the workflow's only saved incremental CI is the test one (FAIL). The workflow significance claim is withdrawn; significance is not inferred from the point estimate.
3. Validation/test interpretation: per-comparator/per-threshold/per-partition tables added. At -2% (test) A and B both fail the incremental comparison; their differing pass patterns concern the frequency benchmarks (B's M1 passes fixed only). B's robustness statements separated by partition: validation (-1.5% incremental interval excludes zero) vs test (-1.5%: 0/7, M3-vs-fixed borderline CI [-0.0000178, +0.004425]; -3%: 0/7).
4. Agent A calibration and budgets: sklearn 1.9.1 recorded in selected_config.json environment. The v1.0 claims '5 OOF fits + 1 full-training fit' and 'each fold trains on ~4/5' are WITHDRAWN: sklearn 1.9.1 calibration.py (read-only source) shows ensemble='auto' -> True, the fitted object holds 5 (estimator, calibrator) pairs with base fits on EXPANDING TimeSeriesSplit windows (~1/6..5/6), prediction averaged, and no separate full-training fit. Corrected accounting: per feature set/threshold 76 base fits (16 raw-or-LR + 12x5) + 60 calibrator fits; raw winners' candidate fit IS the final fit; plus 2 logistic-control fits.
5. M3-vs-SP fairness: Agent A's final S&P-only selection is family-restricted (develop_models.py L125 pick('sp500_only', family=best_m3['family'])): 12 of 28 computed candidates eligible (when family=RF) vs M3's 28. The corrected conclusion: the final-selection asymmetry exists structurally in BOTH A (12/28 eligible) and B (8/8), and is absent only in the workflow; A's report wording 'same grid/budget' describes computation, not final eligibility. No causal performance effect inferred.
6. Taxonomy traceability: bias_coverage_v2.csv with precise artifact paths/sections, a basis column (observed episode / artifact comparison / unassessable for missing transcripts or controls), B05/agent_a aligned with the narrative (recovered partial records 11+50 messages; V26 limit), and each row carrying its governing SV identifier.
Versioned corrected documents: methodological_comparison_v2.md, bias_coverage_v2.csv, audit_addendum_v2.md, audit_records_addendum_v2.json (4 withdrawn claims recorded, SV-09..SV-12 added, 0 reference errors). Prior versions preserved. Publication: additive, payload frozen before manifest, receipt outside the payload.
Alternatives considered: silently editing v1 files (rejected: versioning required); re-running numerical analyses (rejected: outside the correction scope).
Reason: researcher focused-correction instruction (verbatim in DEC-S1-001 lineage; recorded here as governing).
Information available when deciding: saved outputs, library source, code, file inventory.
Expected consequence: corrected delivery commit; v1 documents preserved on disk and in repository history.
Files affected: results/audit/S1_supplement_20261127_124513/** (new v2 files, manifest, inventory); remote repository (additive commit); receipt directory.
Human approval required: Covered by the closeout-correction instruction.
Human response (verbatim, if applicable): null
Approval status: Executed; pending human review.

---

Decision ID: DEC-S1-005
Date/time: 2026-11-28T10:30:00+01:00
Run ID: S1_supplement_20261127_124513
Agent role: Agent C - critical auditor
Task: Reporting-only correction of the S1 comparison tables
Decision: Reporting-only correction (no retraining, no bootstrap rerun, no prediction change, no audit restart). One consolidated table built from the 63 existing saved comparison rows (original confirmatory_tests.csv and metrics.csv of all 9 run-threshold datasets), cross-checked against the prior recomputation (a09_comparison_map.csv): 63/63 verified, 0 conflicts between saved sources and recomputation. Saved PASS totals confirmed: workflow 6/7, 5/7, 3/7; Agent A 4/7, 4/7, 0/7; Agent B 1/7, 0/7, 0/7 for -2%, -1.5%, -3%. Agent B primary test Model 3 Brier confirmed 0.030499679270367466. Agent C's v2.0 narrative section 8/10 corrected in methodological_comparison_v3.md (workflow -1.5% SP-only vs expanding FAIL; workflow -3% three PASS: M1 vs fixed, M1 vs expanding, SP-only vs fixed; Agent A -2%/-1.5% SP-only vs fixed and expanding FAIL; B M3 Brier figure). Conflicts documented: none between saved sources and recomputation; all discrepancies were transcription errors in C's v2.0 narrative. Counts do not replace the pre-specified H1 rule (ordered outcomes unchanged and previously verified). Prior versions preserved. Publication: additive, payload frozen before manifest regeneration, receipt outside the payload.
Alternatives considered: choosing between conflicting values (rejected: no source conflict exists; conflicts were in C's narrative and are documented, not chosen).
Reason: researcher reporting-correction instruction of 2026-11-28.
Information available when deciding: 9 confirmatory_tests.csv, 9 metrics.csv, a09_comparison_map.csv, a06_summary.json.
Expected consequence: v3.0 documents; corrected delivery commit; v2 preserved in history.
Files affected: results/audit/S1_supplement_20261127_124513 (v3 files, b05 scripts/outputs, manifest, inventory); remote repository (additive commit); receipt directory.
Human approval required: Covered by the researcher instruction.
Human response (verbatim, if applicable): null
Approval status: Executed; pending human review.
