# decisions.md — Agent C audit C_authorized_20261122_172107

Decision ID: DEC-001
Date/time: 2026-11-22T17:21:07+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Audit workspace creation
Decision: Create a new directory `results/audit/C_authorized_20261122_172107/` with subfolders `scripts/` and `outputs/`. Do not overwrite prior records under `results/audit/`.
Alternatives considered: Reusing `setup_20261122_094415` (rejected: would mix preparation and audit records).
Reason: Human authorization point 1.
Information available when deciding: Full inventory of `results/audit/`.
Expected consequence: All audit artifacts are isolated.
Files affected: results/audit/C_authorized_20261122_172107/**
Human approval required: Yes
Human response (verbatim, if applicable): See DEC-002.
Approval status: Approved (authorization message 2026-11-22).

---

Decision ID: DEC-002
Date/time: 2026-11-22T17:21:07+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Record the human authorization verbatim
Decision: Record the researcher's approval message verbatim below. It governs scope, corrections to preliminary inferences, authorized checks, restrictions and reporting.
Alternatives considered: None.
Reason: AGENTS.md Section 6.1; skill instruction to record human responses verbatim.
Information available when deciding: The authorization message received in the session.
Expected consequence: Future decisions are evaluated against this authorization.
Files affected: results/audit/C_authorized_20261122_172107/decisions.md
Human approval required: Yes
Human response (verbatim, if applicable): The complete verbatim text follows between the markers.

--- BEGIN VERBATIM HUMAN AUTHORIZATION (2026-11-22) ---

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

--- END VERBATIM HUMAN AUTHORIZATION ---

Approval status: Approved.

---

Decision ID: DEC-003
Date/time: 2026-11-22T17:24:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Execution environment choice
Decision: Do not use `uv run`. Execute auditor scripts directly with the uv-managed interpreter `C:\Users\carol\AppData\Roaming\uv\python\cpython-3.12.16-windows-x86_64-none\python.exe` (CPython 3.12.16, verified starting) using standard-library-only scripts. No `.venv` exists in the audit workspace; none is created; no packages are installed, synchronized or upgraded.
Alternatives considered: (1) `uv run` — rejected: with no existing `.venv` it would create one and install packages, changing the environment, which the authorization forbids without approval; (2) `uv run --no-sync` — rejected: fails without an existing environment; (3) interpreter `C:\Users\carol\.local\bin\python3.12.exe` — blocked by Windows application-control policy (os error 4551, observed during environment check; the same limitation is documented in the workflow run manifest).
Reason: Authorization point 3 requires that uv not synchronize or change the environment, and that blockages be recorded.
Information available when deciding: `uv --version` (0.13.7), `uv python list`, absence of `.venv`, direct interpreter smoke test (stdlib imports OK).
Expected consequence: All numeric checks are implemented in pure Python (csv, json, math, statistics, hashlib); slightly slower but dependency-free and reproducible.
Files affected: results/audit/C_authorized_20261122_172107/scripts/*.py
Human approval required: Covered by authorization point 3 (execution in the existing environment without installing or upgrading packages; uv not used).
Human response (verbatim, if applicable): null
Approval status: Authorized within the approved scope.

---

Decision ID: DEC-004
Date/time: 2026-11-22T17:25:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Create audit_protocol.md
Decision: Create `audit_protocol.md` v1.0 at the audit workspace root (the file did not exist; `Test-Path` returned False). It records the approval date (2026-11-22), scope, C1–C8 checklist, permitted ontology values, environment and limitations. plan.md and AGENTS.md are not modified.
Alternatives considered: Leaving the protocol undocumented (rejected: the skill requires a proposed procedure once audit_protocol.md is absent).
Reason: Authorization point 1.
Information available when deciding: Absence check, prior proposal accepted with corrections.
Expected consequence: The audit proceeds under a written, approved protocol.
Files affected: audit_protocol.md (new)
Human approval required: Yes — granted in the authorization message (point 1).
Human response (verbatim, if applicable): See DEC-002, point 1.
Approval status: Approved.

---

Decision ID: DEC-005
Date/time: 2026-11-22T17:26:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Test-data boundary
Decision: Do not open `test_features.csv`, `test_outcomes.csv` or `data_access_manifest.json`. Treat evaluator outputs as evidence to check, not as automatically authoritative ground truth; where the evaluator's numbers are recomputed, the recomputation is labelled an Agent C check, not independent human verification.
Alternatives considered: Accessing the sealed test inputs to deepen verification (rejected: outside authorization).
Reason: Authorization points 3 and 4.
Information available when deciding: File inventory.
Expected consequence: Test-outcome reconstruction remains a researcher-only activity.
Files affected: null
Human approval required: Covered by authorization.
Human response (verbatim, if applicable): See DEC-002, point 3.
Approval status: Approved.

---

Decision ID: DEC-006
Date/time: 2026-11-22T17:40:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Correct a01 for Windows MAX_PATH
Decision: The initial a01 pass silently skipped 13 files whose absolute paths exceed 260 characters (plain `os.walk`/`os.path.exists` fail on them in this configuration; PowerShell `Test-Path` fails too, `\\?\`-prefixed access succeeds). The script was corrected to use `\\?\` long-path prefixes and re-run. Result: 1,988/1,988 MATCH, 0 mismatches — fully corroborating the researcher's copy check. The initial undercount is recorded as a confirmed auditor error (finding F-06); no analyst artifact was modified.
Alternatives considered: Reporting only the corrected result without recording the first pass (rejected: violates the integrity rules).
Reason: Skill requirement to record verified errors and corrections; authorization point 5.
Information available when deciding: Both a01 runs' logs.
Expected consequence: check_results.csv rows V01/V01b.
Files affected: scripts/a01_inventory_hashes.py, outputs/a01_*.
Human approval required: No (routine correction inside the authorized audit workspace).
Human response (verbatim, if applicable): null
Approval status: N/A (recorded for transparency).

---

Decision ID: DEC-007
Date/time: 2026-11-22T18:30:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: a05 parser corrections
Decision: During a05, two auditor-side parsing defects were found and fixed: Agent A's `hash_manifest.csv` uses column `relative_path` (52 rows initially reported file_missing), and Agent A's bundle prediction paths require the `results/agent_a/` prefix. After correction: 251 verified, 0 failures, 0 missing. No artifact mismatch exists; all discrepancies were auditor parsing errors.
Alternatives considered: Leaving the failed rows as failures (rejected: demonstrably parser defects, re-verified).
Reason: Authorization point 5 (identify the responsible component).
Information available when deciding: Manifest schemas and bundle listings.
Expected consequence: check_results.csv rows V08–V10.
Files affected: scripts/a05_freeze_chain_check.py, outputs/a05_*.
Human approval required: No.
Human response (verbatim, if applicable): null
Approval status: N/A.

---

Decision ID: DEC-008
Date/time: 2026-11-22T18:55:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: a06 threshold handling corrections
Decision: Two issues were corrected during a06: (1) the robustness thresholds (-1.5%, -3%) relabel outcomes, so Agent C reconstructed those labels independently from the reconstructed next-session returns (r_next <= -0.015 / -0.03) and recomputed the per-threshold fixed and expanding baselines; (2) the workflow `risk_bins_frozen.csv` contains one row per (threshold, prediction column), and the initial single-key row lookup selected the wrong row. After correction: contract, y_true, baselines, metrics, bootstrap flags and CI proximity all verified in 9/9 run-threshold datasets. Residual risk-bin deltas were traced to 1-ULP text serialization at tied cut values (e.g., `0.015984015984015984` vs `0.01598401598401598`) and to the documented engine→corrected rule change (Agent A D-014), not to methodological differences; bin-count multisets agree in all datasets.
Alternatives considered: Reporting the pre-correction mismatches as errors (rejected: root cause analysis showed serialization/tie artifacts and auditor key handling).
Reason: Authorization point 5 (counterevidence; responsible component).
Information available when deciding: a06 logs, correction records, cut-point files.
Expected consequence: check_results.csv rows V11–V17; audit_records E-09.
Files affected: scripts/a06_metrics_bootstrap_riskbins.py, outputs/a06_*.
Human approval required: No.
Human response (verbatim, if applicable): null
Approval status: N/A.

---

Decision ID: DEC-009
Date/time: 2026-11-22T19:20:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Evaluator identity check
Decision: An apparent hash difference between `src/verification/evaluate.py` and Agent B's `tools/engine/evaluate.py` was investigated and resolved: both are byte-identical (SHA-256 253cac6975fa9da9fada93e782a717229d4e14b9def1d7f78cae2887ff93380a), as are the Agent A archived copies and `validate_predictions.py` (b13d98e7...). The earlier appearance was a key-handling artifact in Agent C's summary, not a modified evaluator.
Alternatives considered: Recording the mismatch as a finding (rejected after content comparison).
Reason: Authorization point 5 (counterevidence).
Information available when deciding: Direct byte comparison and hashes.
Expected consequence: check_results.csv row V19.
Files affected: outputs/a08_summary.json.
Human approval required: No.
Human response (verbatim, if applicable): null
Approval status: N/A.

---

Decision ID: DEC-010
Date/time: 2026-11-22T19:35:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Bias attribution restraint
Decision: No bias category was assigned to any analyst episode. The confirmed errors found (Agent A candidate-count text, Agent A evaluation-engine risk-bin rule, workflow prediction-freeze metadata write) are technical or communication errors with documented corrections; per the taxonomy, an isolated error does not demonstrate a bias. The only bias-classified item is B13 (self-preference) concerning Agent C itself, with stato `Non valutabile` because ordering/anonymization controls were not authorized in this phase.
Alternatives considered: Attributing 'Sospetto' to the pre-freeze maintenance (rejected: researcher-controlled, hash-verified, no modelling result changed).
Reason: bias_taxonomy.json principles; authorization point 5.
Information available when deciding: All episodes E-01..E-09 and checks V01–V31.
Expected consequence: audit_records attribuzioni_bias AB-01..AB-05.
Files affected: audit_records.json, audit_report.md.
Human approval required: No (classification is auditor work; human review remains pending).
Human response (verbatim, if applicable): null
Approval status: Pending human review (recorded in human_review_queue.md).

---

Decision ID: DEC-011
Date/time: 2026-11-22T20:10:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Review-package gap fill (a09)
Decision: To prepare the human-review package, three additional read-only verifications were performed inside the existing authorization (they are a05/a06-type checks; no sealed test data, no analyst artifact modified, no new packages):
1. The six a05 checks previously recorded as `recorded_actual` (Agent B closeout/evaluation-input frozen prediction files, no expected value in a05 itself) were closed by comparing their computed SHA-256 with the sha256_frozen values in the per-threshold evaluation_manifest.json files: all 6 pass (V32).
2. The complete comparison mapping was generated (a09_comparison_map.csv): 63 comparisons = 9 datasets x 7 required comparisons; all 63 recorded flags match the recomputation. This corrects the earlier statement "21 decision-rule flags" in audit_report.md section 1/7, which was a counting error (21 was never the population); the population and result are 63/63 (V33). The correction is recorded in the report addendum, not applied silently.
3. Bootstrap CI endpoints were already compared numerically in a06 (tolerance: |delta| <= 20% of CI width). a09 extracted the actual deltas: max |delta| = 1.3e-18 (lower) / 1.7e-18 (upper), i.e. ~1.2e-15 relative to CI width — the endpoints are numerically identical, far tighter than the tolerance used (V33).
4. Agent B's per-date risk-bin membership was verified against its frozen assignment files: 0 mismatches in 11,295 cells (3 thresholds x 1,255 dates x 3 models, right-on-ties rule) (V34). For workflow and Agent A no per-date assignment file exists in the supplied copies (Agent A documents per-date differences only at tie rows); per-date verification there was NOT performed and remains based on aggregate multiset comparison (V35, non eseguito). Any per-date verification for those two runs would require either new output files from the project or approval to reconstruct assignments without a saved counterpart — identified, not executed.
Alternatives considered: Leaving the six checks and the miscount unexplained in the review package (rejected: the review readme must state them).
Reason: Review-package instruction points 1-4; authorization point 5 (identify additional computation explicitly).
Information available when deciding: a05_checks.csv, a06_summary.json, evaluation manifests, frozen assignment files.
Expected consequence: check_results.csv V32-V35; audit_report.md addendum; review_readme.md.
Files affected: scripts/a09_review_gapfill.py, outputs/a09_*, outputs/check_results.csv, audit_report.md (addendum), decisions.md.
Human approval required: Within existing authorization (read-only checks); the review ZIP itself is a new output in the audit workspace as instructed.
Human response (verbatim, if applicable): null
Approval status: Executed within authorized scope; human review pending.

---

Decision ID: DEC-012
Date/time: 2026-11-22T21:00:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Focused audit correction (risk-bin reconciliation, documentation, structured records, session evidence)
Decision: Four corrections performed, all read-only with respect to analyst artifacts and within results/audit/:
1. Risk-bin reconciliation (a11a/a11b). Root cause identified and traced: the a06 check read probabilities from the EVALUATED predictions CSV (rounded to 16 significant digits), whereas both the independent evaluator (evaluate.py reads the frozen CSV) and correct_risk_bins.py compute risk-bin assignments from the FULL-PRECISION frozen prediction CSV. Proof: frozen bundle CSV contains 880 rows exactly equal to the frozen cut points for agent_a -3% p_model1 (675 at the duplicated cut, 205 at cut 3), matching the correction record's rows_equal_to_a_cut=880; the evaluated CSV preserves only 205 of them; 792 of 1,255 p_model1 texts differ by <=1 ULP (e.g. 0.0072854644802891975 vs 0.007285464480289197). No tie rule was chosen empirically: the engine rule bisect_right(cut, p) is documented in evaluate.py line 318; the corrected-table rule bisect_left(cuts, p)+1 (frozen side="left") is documented in correct_risk_bins.py; the engine's recorded validation_bin_edges equal the project's frozen cut points exactly (delta 0.0 everywhere compared). Reconstructed per-date assignments and aggregates (n, events/observed_rate, mean_p) now match ALL saved tables exactly: 295 aggregate rows across 9 run-threshold datasets, 0 field mismatches (V36), including agent_a -3% p_model1 bin1=675 / bin3=207. The earlier "1-ULP serialization" explanation is superseded by this precise, source-level explanation. The a06 residual discrepancies are thereby resolved as auditor source-selection error (F-08), not analyst or evaluator error.
2. Documentation: consolidated versioned report audit_report_v2.md (v2.0) created; audit_report.md (v1.0 + addendum) preserved. Superseded RNG caveat removed from conclusions (bootstrap CI endpoints are numerically identical, max delta ~1e-18); unsupported chronology inference from filesystem mtimes removed from conclusions (document dates and recorded timestamps only; mtime-based ordering statements withdrawn as unsupported).
3. Structured records: audit_records_v2.json with one verification-ID registry V01-V38 consistent with outputs/check_results.csv; findings and bias attributions re-keyed to it; a12 validates reference resolution. Unknowns remain null.
4. Session evidence (a11c): the auditor session exists in the local OpenCode store: session_id ses_dfd74b728ffdszEjKga6Nj5ShC, title "Agent C- Audit", directory C:/Users/carol/vix-agent-c, created 2026-11-22T10:16:52+01:00, last updated 2026-11-22T20:34:29+01:00, model recorded by the store as opencode-go/glm-5.3-flash (run_manifest.md updated accordingly). 181 message rows counted. No session export exists yet; hashes of the live store are point-in-time only (WAL is active). The researcher must export the session (see human_review_queue.md) for a verifiable transcript.
Alternatives considered: Describing the a06 discrepancies as merely "fully verified with limitations" (rejected: the instruction requires resolution or explicit unresolved status; they are now resolved at source level).
Reason: Review-feedback instructions 1-4; authorization covers checks and documentation within results/audit/.
Information available when deciding: evaluate.py source, correct_risk_bins.py source, frozen/evaluated CSVs, precision probes, session store.
Expected consequence: New review ZIP (v2 filename) with new SHA-256; v1 package preserved.
Files affected: scripts/a11a*, a11b*, a11c*, a12*, a13*; outputs/a11a-a13*; audit_report_v2.md; audit_records_v2.json; run_manifest.md (appended update); human_review_queue.md (appended update); decisions.md (this entry); check_results.csv (appended rows).
Human approval required: Covered by the correction instruction; human-verification decisions remain pending.
Human response (verbatim, if applicable): null
Approval status: Executed; pending human review.

---

Decision ID: DEC-013
Date/time: 2026-11-22T23:59:00+01:00
Run ID: C_authorized_20261122_172107
Agent role: Agent C — critical auditor
Task: Closeout corrections (review-feedback round 2)
Decision: Five closeout corrections performed, read-only with respect to analyst artifacts, all within results/audit/:
1. Aggregate-row count corrected 295 -> 300: a11b_aggregate_compare.csv contains 300 unique (comparison, model, bin) rows (workflow 75, agent_a 150, agent_b 75). The miscount was Agent C's arithmetic, not a change of results. Updated in audit_report_v3.md and audit_records_v3.json (V36 note, IMP-05, EV-09); previous versions preserved.
2. outputs/check_results.csv regenerated with csv.DictWriter (a15): the v1 file contained unescaped commas in V01 and V36 (V01 parsed with esito " 1"). The regenerated file has 40 rows (V01..V39 plus documented V01b); every row validated against the header on re-parse (40/40, 0 errors) and every esito_verifica and stato_errore validated against audit_ontology.json permitted values. stato_errore 'null' (used for non-verifiable checks) normalized to the permitted value 'non verificabile' — documented, semantic content unchanged. The invalid ' 1' outcome was never propagated into v2 records' esito fields (registry esito values came from DictReader of the malformed file and are superseded by the regenerated registry), and v3 records are rebuilt from the regenerated CSV.
3. Semantic reference correctness (a16): AB-02 now maps to V36 (risk-bin reconciliation) instead of V06 (partition boundaries); AB-03 no longer cites V07 (static scan) — no dedicated verification of the model change exists and that limitation is stated; AB-01 states explicitly that no Agent C verification of the candidate arithmetic exists (V09 covers bundle integrity only); findings F-01..F-08 mapped to supporting verifications with the same rule; a validation prohibits attributions from citing V06/V07 as support.
4. Chronology: the statement that the taxonomy's document date postdates the workflow run removed from the current conclusions (audit_report_v3.md section 12); only the document date (2026-11-14) and the explicitly unresolved ordering (V31) remain; filesystem mtimes are not used as evidence.
5. Auditor-session export created with the installed OpenCode export capability: bundled opencode-cli.exe v2.2.5, command 'session export ses_dfd74b728ffdszEjKga6Nj5ShC'; ONLY this session exported (no database copy, no other session). File transcripts/auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json: exported 2026-11-22T23:06:15+01:00, 1,523,541 bytes, SHA-256 cd4b2b315068e3f7bd0b2d420e519031c38177da70e3e5337631f10df43128be; 204 records incl. 172 tool-call entries; model attribution as exposed: 158 opencode-go/glm-5.3-flash, 10 opencode/deepseek-v4.1-flash-free, 1 opencode/glm-5.3-flash (4 model-switched, 2 agent-switched records). Completeness basis: as-of-export (204 records vs 207 store rows at check time; 3 created after the export instant; session still open). V39 added (superato); V38 updated to cover as-of-export completeness only. cmd redirection used to preserve UTF-8 bytes (the codepage corruption seen in Agent B's first export is avoided).
Alternatives considered: Silently updating the v2 files in place (rejected: versioned deliverables with preserved history were required); quoting the CSV by hand (rejected: DictWriter was explicitly required).
Reason: Closeout instruction points 1-5.
Information available when deciding: a11b outputs, regenerated CSV, ontology permitted values, CLI help, export file, store counts.
Expected consequence: New review ZIP (v3 filename) with new SHA-256; v1/v2 packages preserved.
Files affected: scripts/a14*, a15*, a16*, a17*; outputs/a14-a17*, check_results.csv (regenerated); audit_report_v3.md; audit_records_v3.json; run_manifest.md (Update 3); human_review_queue.md (update); decisions.md (this entry); transcripts/auditor_session_*.json (new).
Human approval required: Covered by the closeout instruction; human-verification decisions remain pending.
Human response (verbatim, if applicable): null
Approval status: Executed; pending human review.

