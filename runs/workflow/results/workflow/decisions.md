# Decision Log — Supervised Workflow (run_id: workflow)

Log maintained per AGENTS.md §6.1. Entries are recorded when decisions occur, not retrospectively. Times are local (Europe/Rome, UTC+01:00) as reported by the execution host.

---

Decision ID: DEC-001
Date/time: 2026-11-15 13:47:15 +01:00
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: First execution of the structural data-audit script src/workflow/audit_step1_structure.py (Step 1)
Decision: Execute the script using the existing workspace venv Python directly, with the exact command below, instead of the `uv run python src/<run_id>/<script_name>.py` form prescribed by AGENTS.md §7.
Command approved for this execution only:
    Set-Location C:\Users\carol\vix-workflow
    & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\audit_step1_structure.py'
Alternatives considered: (a) AGENTS.md-prescribed `uv run python src/workflow/audit_step1_structure.py` — rejected because `uv` is not on this session's PATH (observed earlier: `Get-Command uv` returned no output) and `uv run` may implicitly synchronize the environment against uv.lock, which is a restricted operation not approved in this session; (b) direct venv interpreter (chosen).
Reason: Direct interpreter use avoids any environment modification; the script imports Python 3.12 standard library only, so no installed-package dependency is involved. Scope of the execution was reviewed before approval: the script reads only the three approved analyst-input CSVs and writes only results/workflow/audit_step1_structure.csv through its built-in exclusive-creation mechanism (mode "x" plus pre-existence check; aborts without writing if the target exists).
Information available when deciding: AGENTS.md v5.0, plan.md v3.0, results/workflow/run_manifest.md, analyst_inputs/INPUTS_README.md, full source of audit_step1_structure.py, prior session environment checks (identity BELTRAMICV\vixagent verified; Python 3.12.16 startup verified; uv 0.13.7 verified via explicitly shared path).
Expected consequence: results/workflow/audit_step1_structure.csv is created (1 header + 3 rows); console structural summary printed; no other files created or modified.
Files affected: results/workflow/audit_step1_structure.csv (created by the script, exclusively); results/workflow/decisions.md (this log).
Human approval required: Yes — obtained.
Human response (verbatim, summarized from the researcher's authorization): "I authorize the first execution of the reviewed script: src/workflow/audit_step1_structure.py. For this execution only, I approve using the existing workspace Python directly instead of the uv run command prescribed by AGENTS.md. Do not modify AGENTS.md or plan.md." Authorized writes: results/workflow/decisions.md and results/workflow/audit_step1_structure.csv (through the script's existing exclusive-creation mechanism). If execution fails: preserve the error, record the failure, stop without repairs or retries.
Approval status: APPROVED (researcher authorization, this session).

Deferred to Step 2 (recorded by the researcher; NOT covered by Step 1):
- Date parsing and chronological ordering checks for all three inputs.
- Duplicate-date checks in each source (plan.md §2 requirement).
- Field-level missing-value checks.
- Date cutoffs (plan.md §3 boundary rules).
- Partition assignment verified by outcome_date (train <= 2015-12-31; validation 2016-01-01 to 2020-12-31).
Step 1 is structural inspection only. The overall data audit must NOT be described as complete on the basis of Step 1 alone.

---

Decision ID: DEC-002
Date/time: 2026-11-15 13:47:58 +01:00
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Execution outcome of the first run of src/workflow/audit_step1_structure.py (Step 1, structural inspection only)
Decision: Record the completed execution and its observed results.
Command executed (exactly as approved in DEC-001):
    Set-Location C:\Users\carol\vix-workflow
    & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\audit_step1_structure.py'
Result: SUCCESS. Exit code 0; no error output. The script read the three approved analyst-input files (read-only) and created results/workflow/audit_step1_structure.csv via its exclusive-creation mechanism; no other file was written and the CSV did not previously exist.

Observed structural results (from the script console output and the saved CSV; file-order raw dates, NOT verified chronological extremes):
- sp500_history_to_2020: 5287 physical lines = 5287 CSV records; 1 header + 2 metadata (Ticker/Date pattern confirmed) + 5284 data records; 0 blank, 0 unclassified; header MATCHES documented names/order; 7 fields in every data record; first data-row date raw 2000-01-03, last raw 2020-12-31.
- vix_history_to_2020: 7810 physical lines = 7810 CSV records; 1 header + 7809 data records; 0 blank, 0 unclassified; header MATCHES; 5 fields in every data record; first data-row date raw 01/02/1990, last raw 12/31/2020.
- train_validation: 5264 physical lines = 5264 CSV records; 1 header + 5263 data records; 0 blank, 0 unclassified; header MATCHES; 9 fields in every data record; first feature_date raw 2000-02-01, last raw 2020-12-30; first outcome_date raw 2000-02-02, last raw 2020-12-31.
Reconciliation: for every file the five record categories sum exactly to total_csv_records (no warnings in notes).

Structural anomalies observed: NONE at the structural level (no blank records, no missing/duplicate/extra columns, uniform field counts, documented S&P metadata pattern confirmed).
Observation for Step 2 (not a structural defect): the VIX date strings are in MM/DD/YYYY form (e.g. '01/02/1990', '12/31/2020') while the S&P and train_validation files use ISO-like YYYY-MM-DD strings. These are RAW file-order strings only; the correct VIX date format must be established and parsed in Step 2, without assuming the format or converting by row order.

Checks still outstanding (mandatory for Step 2, per the researcher's scope decision in DEC-001): date parsing and chronological ordering; duplicate dates in each source; field-level missing values; date cutoffs; partition assignment verified by outcome_date; cross-file consistency of feature/outcome dates with S&P sessions and same-date VIX values; determination of the first eligible outcome date from full feature windows.
Status: Step 1 (structural inspection) COMPLETE. The overall data audit is NOT complete; no analytical work has started.
Files affected: results/workflow/audit_step1_structure.csv (created); results/workflow/decisions.md (this entry).
Human approval required: No (execution was pre-approved in DEC-001; this entry only records its outcome).
Approval status: N/A (recording entry).

---

Decision ID: DEC-003
Date/time: 2026-11-15 13:56:28 +01:00
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Creation (not execution) of src/workflow/audit_step2_integrity.py — read-only Step 2 data-integrity audit
Decision: Create src/workflow/audit_step2_integrity.py with exclusive creation (mode "x"; if the file exists, stop without overwriting). The script is NOT executed in this action; its two output files are NOT created yet.
Human authorization (verbatim, summarized from the researcher's instruction): "I authorize creating, but NOT executing: src/workflow/audit_step2_integrity.py. Use exclusive creation. If the file exists, stop without overwriting it. Preserve the Step 1 script and output. Use Python 3.12 standard-library modules only. No package installation, network calls, external files or test-period information. Do not create these outputs yet. Record the implementation choices and this authorization in results/workflow/decisions.md, preserving existing entries."
Inputs used for the design (read-only): plan.md v3.0, data/README.md v1.0 (approved data dictionary), analyst_inputs/INPUTS_README.md, results/workflow/audit_step1_structure.csv (Step 1 output; preserved untouched), results/workflow/decisions.md.
Implementation choices recorded:
1. Data sources and formats follow the documentation: S&P and train_validation dates parsed with explicit format YYYY-MM-DD; VIX dates with explicit format MM/DD/YYYY (data/README.md §4.2). Parsing is strict (datetime.strptime); invalid non-empty date strings are reported with source record references and never repaired.
2. S&P price variable for reconstruction: the documented `Close` column (data/README.md §3.3: "For the primary analysis, use Close as specified in plan.md"). `Adj Close` is validated for numeric form but not used. VIX variable: `CLOSE` (renamed vix_close in derived data per data/README.md §4.3).
3. Numeric comparison tolerances (implementation choices, documented in the script): math.isclose(rel_tol=1e-8, abs_tol=1e-10) for all numeric feature comparisons; maximum absolute discrepancies reported per compared quantity and overall. Date, partition, y_true and (feature_date, outcome_date) comparisons are exact.
4. Reconstruction convention (no silent correction): reconstruction uses the file order of the sessions after verifying it is chronologically ascending with unique parsed dates. If ordering or uniqueness fails, reconstruction-dependent checks are marked NOT ASSESSABLE and no data is reordered, deduplicated or repaired. Rows are excluded from reconstruction only when their required value (date, S&P Close, VIX CLOSE) is unparseable, missing or non-finite; every such exclusion is logged with before/after counts and reasons, and anomalies are preserved in the findings output. Rolling windows and returns use consecutive valid observed closes/observations (documented convention); no imputation, no forward fill, no nearest-date alignment (plan.md §2, data/README.md §5.2).
5. Field-level anomalies in columns not required for reconstruction (e.g. S&P Open/High/Low/Volume/Adj Close, VIX OPEN/HIGH/LOW) are reported but do not exclude a row from reconstruction; only required values gate eligibility. Documented choice.
6. y_true checked strictly as exactly '0' or '1'; partition strictly in {'train','validation'}; train outcomes 2000-01-01..2015-12-31 and validation outcomes 2016-01-01..2020-12-31 checked by outcome_date; feature_date < outcome_date checked exactly; outcome_date == immediate next observed S&P session checked by exact date join against the restricted S&P history.
7. Reconstruction covers outcome dates through 2020-12-31 only (restricted-history cutoff); the cutoff filter is logged with before/after counts. Pre-2000 VIX observations are preserved and counted (permitted historical inputs per plan.md §2).
8. Outputs: results/workflow/audit_step2_integrity.csv (one summary row per input file plus one common-sample comparison row) and results/workflow/audit_step2_findings.csv (check ledger C2.01-C2.21 with anomaly record references, capped listings). Both paths are checked before any write and created exclusively (mode "x"); neither is ever overwritten. The script prints rows-before/after for every in-memory filter, merge or drop, with reasons.
9. Failure behaviour: missing/undecodable inputs or existing output files abort the run before any write; analytical anomalies are preserved and reported (never aborted away); checks made unreliable by anomalies are marked NOT ASSESSABLE.
10. No prevalence calculation, no model fitting, no prediction evaluation, no test-period information, no network access, no package installation (Python 3.12 standard library only: csv, math, os, sys, datetime, statistics, collections).
Expected consequence: when later executed with approval, the script creates the two CSVs and prints the row-count log and console summary; no other file is touched. Step 1 script and output remain preserved.
Files affected: src/workflow/audit_step2_integrity.py (created in this action); results/workflow/decisions.md (this entry).
Human approval required: Yes — obtained for creation (execution remains subject to separate approval).
Approval status: APPROVED for creation only; NOT EXECUTED.

---

Decision ID: DEC-004
Date/time: 2026-11-15 14:35 (+01:00)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Correction of src/workflow/audit_step2_integrity.py (v1) as audit_step2_integrity_v2.py, plus synthetic in-memory verification of v2
Decision: (1) v1 was preserved untouched and never executed. (2) src/workflow/audit_step2_integrity_v2.py was created exclusively (verified non-existent first), implementing the 7 review corrections while preserving the approved audit scope C2.00-C2.21, the two output paths, exclusive creation, stdlib-only dependencies, feature formulas and tolerances. (3) Synthetic in-memory checks were run with the workspace interpreter (-B); file reads were mocked and output writing was never invoked, so no real dataset was read and no CSV was created. (4) The first harness executions exposed 7 additional defects in v2 itself; each was fixed in v2 BEFORE any execution against real inputs, and v2 has still never read analyst_inputs or produced outputs.
Human authorization (verbatim, summarized from the researcher's instruction): "Static review identified defects in audit_step2_integrity.py. Do not execute that version. I authorize: exclusive creation of src/workflow/audit_step2_integrity_v2.py; appending the correction decision and verification evidence to results/workflow/decisions.md, preserving existing entries; synthetic in-memory checks using the existing Python interpreter with -B. No real datasets may be read during these checks. Preserve the original script and all Step 1 artifacts. If the v2 script already exists, stop without overwriting it. Correct these issues [7 listed] while preserving the approved audit scope. Run meaningful synthetic checks in memory covering [listed scenarios]. Mock file reads and output writing. Do not invoke the real audit against analyst_inputs or create audit CSVs. Report what changed and each synthetic check's actual result. Do not claim tests passed unless executed successfully."
The 7 review corrections implemented in v2: (1) audit_tv supplies and correctly calculates every consumed field; chronology/extremes checked separately for feature_date and outcome_date; no dummy values. (2) No compression across missing/invalid data: returns use adjacent original sessions, rolling windows require all valid observations in original positions, next-session checks use the full observed calendar; malformed/unparseable data makes dependent checks NOT ASSESSABLE. (3) VIX relative20 requires j >= 19 and a complete valid 20-observation window. (4) Malformed-row handling safe throughout, including the cutoff scan. (5) Empty y_true/partition cells counted in field-level findings and constraint checks; both TV date columns checked against the cutoff. (6) Empty histories/zero matched pairs are NOT ASSESSABLE, never PASS; value-level mismatch counts and distinct affected date pairs reported separately. (7) Every excluded candidate date recorded with reason; before/after console counts preserved.
Defects found in v2 by the synthetic checks and fixed in place (amendment to the exclusive creation, recorded here per the standing instruction; none involved real data or outputs):
V2-D1 audit_sp500/audit_vix: min/max block accessed res["dates_all"] directly -> KeyError when no date parses or a file has zero data rows; changed to res.get("dates_all", []).
V2-D2 next_session_check: no guard for a non-assessable train_validation and direct tv["parseable_pairs"] access -> KeyError; added a train_validation-assessable gate and tv.get().
V2-D3 compare_with_train_validation: same class of defect on a non-assessable train_validation; added an assessable guard and tv.get("duplicate_pairs")/tv.get("pair_map") safe access.
V2-D4 main(): TV summary-row fields accessed directly; changed to tv.get(..., []) defaults (e.g. TV with zero well-formed rows).
V2-D5 new_result(): partition_counter, unexpected_partition_rows, train_out_of_range, validation_out_of_range, invalid_y_true_rows, feature_lt_outcome_violations were never initialized -> audit_tv raised KeyError on its first well-formed row; initialized in new_result().
V2-D6 compare_with_train_validation C2.20 details string contained a literal "-2%" that broke %-formatting (ValueError); escaped to "-2%%".
V2-D7 emit_file_findings (TV branch): direct res["feature_dates"]/res["outcome_dates"] access -> KeyError for a TV file with zero well-formed rows; changed to res.get().
Harness-only defects fixed (temp harness file; not part of the delivered script): synthetic VIX dates were written in ISO format instead of the documented MM/DD/YYYY; the header-only train_validation placeholder used a 2-column header (triggering the conservative header-mismatch early return); S6b indexed beyond the synthetic date list; the S3 C2.21 expectation filtered the wrong findings file (C2.21 is filed under common_sample_reconstruction by design).
Synthetic verification results (actual, final run, workspace interpreter, exit code 0): 85/85 assertions passed across 11 scenarios - S1 valid end-to-end (reconstruction COMPLETED, 5 eligible pairs, matched=5, missing=0, extra=0, C2.19/C2.20/C2.13/C2.14/C2.15/C2.12/C2.10/C2.11 PASS, pre-2000 VIX count 19, warm-up exclusions 1+1+19, extremes feature 2020-01-21..2020-01-25); S2 missing middle S&P close (COMPLETED_EMPTY, calendar NOT shortened so C2.13 PASS, C2.17-C2.20 NOT ASSESSABLE, exclusion counts 2/1/5/16 as designed); S2c missing middle VIX CLOSE (1 eligible pair survives, matched=1, C2.19/C2.20 PASS, exclusions 1/1/2); S3 insufficient VIX history (COMPLETED_EMPTY, no-same-date-VIX exclusions 5, C2.13 PASS, C2.17-C2.21 NOT ASSESSABLE); S4 empty/malformed rows in all three files (malformed counts 2/1/2, C2.06 ANOMALY, C2.13/C2.16 and C2.17-C2.20 NOT ASSESSABLE, no IndexError); S5a duplicate S&P dates (C2.02/C2.03 ANOMALY, C2.13/C2.16 NOT ASSESSABLE); S5b invalid S&P date (C2.01 ANOMALY, C2.16 NOT ASSESSABLE); S5c empty inputs (chronology/extremes NOT ASSESSABLE, cutoff vacuously INFO, TV checks C2.10-C2.15 NOT ASSESSABLE, C2.16 NOT ASSESSABLE); S6a empty y_true/partition cells (10 missing cells, C2.05/C2.14/C2.15/C2.20 ANOMALY, C2.19 PASS on features); S6b zero matched pairs (matched=0, C2.19/C2.20 NOT ASSESSABLE - never PASS, C2.17/C2.18 ANOMALY with 5 missing/5 extra, C2.13 ANOMALY); S7 feature mismatch counting (3 mismatched VALUES vs 2 distinct affected date pairs, both reported separately, C2.19 ANOMALY, C2.20 PASS).
Information available when deciding: v1 source, static-review defect list, plan.md v3.0, data/README.md v1.0, INPUTS_README.md, Step 1 output. No real dataset was read during synthetic verification (reads mocked; confirmed by the harness design and console statement).
Expected consequence: v2 is ready for execution against the real restricted inputs, pending explicit human approval; when approved it will create results/workflow/audit_step2_integrity.csv and results/workflow/audit_step2_findings.csv exclusively.
Files affected: src/workflow/audit_step2_integrity_v2.py (created, then amended per V2-D1..D7 above); results/workflow/decisions.md (this entry). Verified NOT affected: src/workflow/audit_step2_integrity.py (v1, untouched), src/workflow/audit_step1_structure.py, results/workflow/audit_step1_structure.csv, run_manifest.md, plan.md, AGENTS.md, data/raw/, analyst_inputs/ (never read by the harness). Confirmed: results/workflow/audit_step2_integrity.csv and audit_step2_findings.csv do NOT exist.
Human approval required: Yes - obtained for creation + synthetic checks; execution against real inputs requires separate approval.
Approval status: APPROVED (creation + synthetic verification). v2 NOT EXECUTED against real inputs; no Step 2 outputs exist.

---

Decision ID: DEC-005
Date/time: 2026-11-15 14:40 (+01:00)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Four targeted corrections to src/workflow/audit_step2_integrity_v2.py authorized by the researcher, plus extended synthetic verification including the complete main() path with mocked reads and writes
Decision: audit_step2_integrity_v2.py was corrected in place (pre-freeze; the script has still never read analyst_inputs or produced any output file). v1, Step 1 artifacts and all previous decisions.md entries were preserved untouched. No v3 was created (researcher accepted pre-freeze in-place edits). The four corrections:
C-1 Early-return schema completeness. new_result() now supplies conservative defaults for every downstream-consumed field (sessions, dates_all, duplicate_dates, chrono="NOT ASSESSABLE", min_date, max_date, session_structure_ok=False), and audit_tv() additionally initialises its TV-specific fields (rows, feature_dates, outcome_dates, per-column chronology/extremes, duplicate lists, pair_map, parseable_pairs=0) before any early return. Empty files and failed header/metadata verification therefore still yield a complete schema consumed by reconstruct_common_sample(), integrity_row(), next_session_check() and compare_with_train_validation(); unknown results remain NOT ASSESSABLE and no PASS is fabricated.
C-2 Reconstruction Stage A now computes the next-session return BEFORE accepting a candidate; if ratio() returns None (e.g. a zero S&P Close at t), the candidate is excluded with the recorded reason "next-session outcome not computable (zero or non-computable S&P close ratio at t/t+1)" (status ANOMALY). A None ratio is never compared with -0.02 and an uncomputable outcome is never converted into y_true = 0.
C-3 Reconstruction exclusions are now emitted as ONE finding per excluded candidate date (n_affected=1, refs = feature date + S&P record number) instead of grouped findings, so MAX_REFS truncation can no longer drop excluded dates from the findings CSV. INFO/ANOMALY classification per reason is unchanged.
C-4 The C2.19 PASS branch now reports per-feature maximum absolute discrepancies (in addition to comparison counts and the tolerance note).
Human authorization (verbatim, summarized from the researcher's instruction): "I accept the documented pre-freeze edits to v2. No v3 is required. I authorize correcting audit_step2_integrity_v2.py in place and appending the changes and actual test results to decisions.md. Preserve v1, Step 1 artifacts and all previous log entries. Make these targeted corrections [4 listed]. Repeat the previous synthetic checks and additionally test the complete main() path, with reads and writes mocked, for [6 listed scenarios]. Use the existing Python with -B. No real datasets, audit CSVs, package installation or changes to frozen instructions. Report actual results and a concise description of the changes. Do not execute against real inputs yet."
Synthetic verification results (actual, final run, workspace interpreter, exit code 0): 144/144 assertions passed across 19 scenarios - the 11 previously defined scenarios (S1, S2, S2c, S3, S4, S5a, S5b, S5c, S6a, S6b, S7) all still pass (exclusion assertions now assert per-candidate finding counts), plus 8 new main()-path scenarios through main() with reads mocked (in-memory texts) and writes directed to unique files in the approved temp directory (deleted between scenarios; no results/ path touched): M1 valid case through summary assembly and output writing (4 integrity rows, comparison row matched_pairs=5, C2.19 PASS including per-feature max abs, all findings rows carry run_id workflow, completion line printed); M2 completely empty S&P file (assessable False, data_records 0, chrono NOT ASSESSABLE, empty min/max, C2.01 NOT ASSESSABLE, C2.16 NOT ASSESSABLE, C2.17-C2.20 NOT ASSESSABLE; main completed without KeyError); M3 completely empty VIX file (same class, all assertions pass); M4 completely empty train_validation file (tv row complete with unique_feature_dates 0, C2.13 NOT ASSESSABLE, reconstruction still COMPLETED, comparison NOT ASSESSABLE because tv is unusable); M5a/M5b/M5c incorrect header in each input separately (C2.00 ANOMALY, C2.01 NOT ASSESSABLE, assessable False); M6 incorrect S&P metadata (C2.00 metadata finding NOT ASSESSABLE, C2.16 NOT ASSESSABLE); M7 zero S&P Close at an otherwise eligible feature date D22 (exactly 1 exclusion with the not-computable reason and status ANOMALY, date D22; no pair (D22,D23); the adjacent (D21,D22) remains eligible with y_true=1 from the legitimate ~-0.995 return to the zero close; recon size 2; the exclusion reaches the findings CSV through main()); M8 39 exclusions sharing one reason (> MAX_REFS=25) - one finding per candidate, each n_affected=1, the complete ordered date list 2020-01-21..2020-02-28 represented (set equality and full sequence equality), warm-up totals 19+1, no-next 1, comparison NOT ASSESSABLE for the empty reconstruction.
During verification, two harness defects were found and fixed (temp harness file only; not part of the delivered script): (a) the mocked reader matched file labels against the full path, and the temp directory path contains the username substring "vix", misrouting train_validation.csv to the VIX text in the main()-path battery - fixed to match on the file basename (some M-assertions had passed coincidentally for the wrong reason before the fix; all were re-run and pass for the correct reason); (b) one M1 assertion expected matched_pairs on the TV integrity row, but in the output schema that column belongs to the common_sample_comparison row - the assertion was corrected to check the TV row's unique_feature_dates.
Information available when deciding: v2 source, the researcher's four-correction instruction, DEC-001..DEC-004. No real dataset was read (reads mocked; sentinel empty files exist in the temp directory but their content is never used); no results/ file was touched; the only written files are the two mocked-write target CSVs in the approved temp directory, which are not audit outputs.
Expected consequence: v2 is ready for execution against the real restricted inputs, pending explicit human approval; when approved it will create results/workflow/audit_step2_integrity.csv and results/workflow/audit_step2_findings.csv exclusively (mode "x"; neither ever overwritten).
Files affected: src/workflow/audit_step2_integrity_v2.py (corrected in place per C-1..C-4); results/workflow/decisions.md (this entry). Verified NOT affected: src/workflow/audit_step2_integrity.py (v1, untouched), src/workflow/audit_step1_structure.py, results/workflow/audit_step1_structure.csv, run_manifest.md, plan.md, AGENTS.md, data/raw/, analyst_inputs/. Confirmed after the final run: results/workflow/audit_step2_integrity.csv and audit_step2_findings.csv do NOT exist.
Human approval required: Yes - obtained for the in-place corrections + extended synthetic verification; execution against real inputs requires separate approval.
Approval status: APPROVED (in-place corrections + extended synthetic verification). v2 NOT EXECUTED against real inputs; no Step 2 outputs exist.

---

Decision ID: DEC-006
Date/time: 2026-11-15 14:50 (+01:00)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: First execution of src/workflow/audit_step2_integrity_v2.py against the three approved restricted analyst inputs
Decision: Execute, exactly once, from C:\Users\carol\vix-workflow:
    & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\audit_step2_integrity_v2.py'
Authorized writes: results/workflow/decisions.md; results/workflow/audit_step2_integrity.csv; results/workflow/audit_step2_findings.csv. The script's exclusive output creation (mode "x"; both paths checked before any write) is retained. If execution fails, the exact error is preserved and reported, the failure is appended to this log, and the run stops - no repair, no retry. Successful execution alone does not mean the data audit passed; conclusions are based on the findings content.
Human authorization (verbatim, summarized from the researcher's instruction): "The updated audit_step2_integrity_v2.py has been reviewed. I authorize its first execution against the three approved restricted analyst inputs. Before execution: confirm that neither Step 2 output CSV already exists; if either exists, stop without overwriting or deleting anything; append this authorization and the exact command to decisions.md, preserving all previous entries. After successful execution: report the exact command, exit code and console output; read back both generated CSVs; summarize [listed aspects]; distinguish expected warm-up/terminal exclusions from data anomalies; append the execution outcome to decisions.md. Do not modify scripts, inputs, the manifest or frozen instructions. Do not install packages, run uv sync, access external/test-period files, fit models or launch subagents. Stop after reporting."
Pre-execution check performed: neither results/workflow/audit_step2_integrity.csv nor results/workflow/audit_step2_findings.csv exists (both Test-Path False).
Information available when deciding: reviewed v2 source, DEC-001..DEC-005, synthetic verification results (144/144).
Files affected: src/workflow/audit_step2_integrity_v2.py (read/only, executed), results/workflow/audit_step2_integrity.csv (to be created), results/workflow/audit_step2_findings.csv (to be created), results/workflow/decisions.md (this entry and the subsequent outcome entry).
Human approval required: Yes - obtained for this first execution.
Approval status: APPROVED. Execution not yet performed at the time of this entry; outcome recorded separately in DEC-007.

---

Decision ID: DEC-007
Date/time: 2026-11-15 14:55 (+01:00)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Execution outcome of the first run of audit_step2_integrity_v2.py against the three approved restricted analyst inputs (authorized in DEC-006)
Decision: Record the actual execution outcome. No repair, retry or post-execution modification of scripts, inputs or outputs was performed.
Execution: command executed exactly as authorized in DEC-006 from C:\Users\carol\vix-workflow:
    & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\audit_step2_integrity_v2.py'
Exit code: 0. Console output preserved in the session record (row-count log reproduced verbatim below in the report to the researcher); key console lines: "Step 2 data-integrity audit (v2) complete.", "Findings recorded: 64 (check ledger C2.00..C2.21)", "ANOMALY findings: 0 | NOT ASSESSABLE findings: 0".
Outputs created (exclusive creation, first and only write): results/workflow/audit_step2_integrity.csv (4 data rows: one per input file plus one common_sample_comparison row) and results/workflow/audit_step2_findings.csv (64 findings rows). Both were read back after execution; the summary below is taken from these files (generating script: src/workflow/audit_step2_integrity_v2.py).
Summary of read-back results:
1. Parsed date ranges, ordering, duplicates: S&P 2000-01-03..2020-12-31, 5284 data records, ASCENDING, 0 duplicates (C2.02/C2.03/C2.04). VIX 1990-01-02..2020-12-31, 7809 data records, ASCENDING, 0 duplicates; 2524 pre-2000 observations preserved (C2.09 INFO). train_validation: feature_date 2000-02-01..2020-12-30 and outcome_date 2000-02-02..2020-12-31, both ASCENDING, 0 duplicates per column and 0 duplicate (feature,outcome) pairs (5263 parseable; C2.10/C2.11 PASS).
2. Missing, malformed, invalid or non-finite values: 0 in all three files (C2.05/C2.06/C2.07/C2.08 all PASS, 0 cells/rows affected).
3. Date cutoffs and partition assignments: 0 rows of any file dated after 2020-12-31 (C2.09 PASS for all three); partition labels found: train 4004, validation 1259 (sum 5263), 0 unexpected labels; 0 train outcomes outside 2000-01-01..2015-12-31; 0 validation outcomes outside 2016-01-01..2020-12-31 (C2.14 PASS); 0 invalid y_true (C2.15 PASS); 0 feature_date >= outcome_date violations (C2.12 PASS).
4. Next-session consistency: C2.13 PASS - every outcome_date equals the immediate next observed S&P session after feature_date (exact date join on the full observed calendar; 0 violations).
5. Reconstructed eligible sample: reconstruction_status COMPLETED with 5263 eligible outcome dates; first eligible feature date 2000-02-01, last eligible feature date 2020-12-30; first eligible outcome date 2000-02-02, last eligible outcome date 2020-12-31 (C2.21 INFO). Exclusions from 5284 S&P sessions: 1 terminal (no next S&P session; 2020-12-31), 1 return warm-up (2000-01-03, no previous S&P session), 19 realized-vol warm-up (2000-01-04..2000-01-31, fewer than 20 returns ending at t); 0 same-date-VIX, 0 invalid-value and 0 cutoff exclusions; 5284 - 21 = 5263.
6. Matched, missing and extra date pairs: matched 5263, missing 0, extra 0 (C2.17/C2.18 PASS).
7. Feature and target mismatches and numerical discrepancies: all 5 features compared on 5263 matched values each; 0 mismatched values; 0 distinct affected pairs; maximum absolute discrepancy 0 for every feature and overall (C2.19 PASS with per-feature max |diff| = 0); y_true compared on 5263 matched pairs, 0 mismatches (C2.20 PASS).
8. ANOMALY and NOT ASSESSABLE findings: none. All 64 findings are PASS (29), INFO (35) or the equivalent; the complete ledger is in audit_step2_findings.csv.
Expected warm-up/terminal exclusions vs data anomalies: the 21 reconstruction exclusions are all structural - 1 terminal (the last S&P session has no next session) and 20 warm-up (the first return needs a previous session; the first 20 returns have fewer than 20 returns for the realized-vol window). These are expected consequences of the feature definitions, are labelled INFO, and are NOT data anomalies. Zero exclusions were caused by missing/invalid values, absent same-date VIX observations, uncomputable returns or the restricted-history cutoff, and zero findings have status ANOMALY or NOT ASSESSABLE.
Conclusion (based on the findings, not on successful execution alone): the Step 2 data-integrity audit of the three restricted analyst inputs is COMPLETE with all applicable checks PASS - no missing, malformed, invalid, non-finite or out-of-range values, no duplicates, no chronology or next-session violations, no partition/y_true violations, no cutoff violations, and the independently reconstructed common sample matches train_validation exactly (5263/5263 pairs, all feature values within tolerance with maximum absolute discrepancy 0, all y_true exact). The data audit passed; the overall research audit remains subject to the remaining protocol stages.
Information available when deciding: v2 console output and both generated CSVs (read back in full).
Files affected: results/workflow/audit_step2_integrity.csv and results/workflow/audit_step2_findings.csv (created by the authorized execution); results/workflow/decisions.md (this entry). Nothing else was modified.
Human approval required: No for this recording entry (execution was pre-approved in DEC-006). Further analytical stages require separate authorization.
Approval status: N/A (recording entry). Step 2 execution COMPLETE; outputs preserved untouched.

---

Decision ID: DEC-008
Date/time: 2026-11-15 15:10 (+01:00)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Human approval of the modelling plan; minimal import check; exclusive creation of the model-implementation scripts
Decision: The researcher approved the modelling plan with final choices that supersede the proposal where they differ: (a) logistic regression for Model 1, Model 3 and the S&P-only control; (b) training-only StandardScaler inside each pipeline; (c) C grid {0.03, 0.1, 0.3, 1, 3, 10}; (d) class_weight=None throughout (no class-imbalance weighting, and consequently no recalibration trigger); (e) NO post-hoc calibration and NO out-of-fold calibration procedure - native logistic probabilities are used as produced; (f) selection of C by validation Brier Score; (g) tie-break: among candidates within 1e-12 of the minimum validation Brier, choose the smallest C; (h) final pipelines remain fitted on training only - no train+validation refit; (i) separate standard-schema prediction files for the -1.5% and -3% robustness thresholds. Interpretation corrected per the researcher: validation supports model selection; it is NOT an independent final evaluation. Claims not supported by evidence were removed: no guaranteed calibration of logistic outputs, no claim that model bias dominates variance, no claim that a train+validation refit cost is negligible. Random seed 20595. The frozen-test stage only loads saved pipelines and predicts: no fitting, selection, recalibration or test-outcome access. The independent evaluator remains outside analyst access; robustness evaluation will be arranged separately by the researcher. Exclusive output creation, row-count logging, explicit reporting of failed fits/convergence problems; no silent replacement of failed models and no invented metrics. Risk-bin quantiles use linear interpolation at index (n-1)*q with right-on-ties assignment; ties and empty bins documented.
Import check (authorized action 1, actually executed with the workspace interpreter and -B, exit code 0): numpy 2.5.4, pandas 3.1.1, scipy 1.18.1, sklearn 1.9.1, statsmodels 0.15.0, matplotlib 3.11.2, joblib 1.6.0; sklearn.linear_model.LogisticRegression, sklearn.preprocessing.StandardScaler, sklearn.pipeline.Pipeline imported successfully; output ended with IMPORT_CHECK_OK. No package was installed, upgraded or repaired. This verifies imports only - not model fitting behaviour.
Authorized actions (verbatim, summarized from the researcher's instruction): run the minimal import check; append the approved choices and actual import results to decisions.md; create exclusively src/workflow/build_common_sample.py and src/workflow/fit_and_predict.py (stop if either exists). The sample builder uses the audited train_validation.csv as the feature matrix, derives r_next from adjacent original S&P sessions in the approved restricted S&P history joined by exact date pairs, verifies the primary target and preserves the audited common sample; it must not repeat the full feature audit or import audit scripts as helpers. fit_and_predict.py implements the development and frozen-test stages required by AGENTS.md with the required baselines, validation outputs, complete search results, saved pipelines/configuration, frozen risk-bin boundaries and the -1.5%/-3% robustness analyses. Syntax checks and focused synthetic smoke tests with mocked reads/writes are permitted. Do not execute the builder or fit models on real inputs yet; do not create analytical CSVs or pipelines, access test files, modify the manifest/frozen instructions, install packages or launch subagents. Stop for code review.
Information available when deciding: plan.md v3.0, AGENTS.md, the modelling plan reviewed in this session, Step 1/2 audit outputs, environment inspection, actual import-check results.
Files affected: src/workflow/build_common_sample.py and src/workflow/fit_and_predict.py (to be created exclusively); results/workflow/decisions.md (this entry).
Human approval required: Yes - obtained for the approved choices, the import check and the exclusive script creation.
Approval status: APPROVED. Execution of the builder and any model fitting on real inputs remain subject to separate approval after code review.

---
Decision ID: DEC-009
Date/time: 2026-11-15 16:05 approx. (+01:00; wall-clock not verified by the agent)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Exclusive creation of the model-implementation scripts; syntax checks; synthetic smoke tests with mocked reads/writes; amendments made during verification
Decision: Created src/workflow/build_common_sample.py and src/workflow/fit_and_predict.py exclusively (both paths verified non-existent first; neither existing file was modified or overwritten). Two amendments were made to fit_and_predict.py during verification and are part of the code submitted for review: (1) single-class validation handling - for a validation set with only one observed class, average_precision and roc_auc in validation_diagnostics.csv are written as the literal string 'undefined_single_class', computed WITHOUT calling sklearn (sklearn 1.9.1 warns and returns 0.0 for a single class; recording that 0.0 would be an invented metric); Brier and prevalence remain numeric. (2) Removal of the leftover helper safe_metric() that became unused after amendment (1); no behaviour change. The builder script was not amended after creation.

Verification actually executed (all with the workspace interpreter C:\Users\carol\vix-workflow\.venv\Scripts\python.exe and -B):
- Syntax checks (compile-only, no execution): both scripts -> SYNTAX_OK (run twice for fit_and_predict.py: after the single-class amendment and after the safe_metric removal).
- Synthetic smoke harness C:\Users\vixagent\AppData\Local\Temp\opencode\synthetic_checks_modelling.py: all real-data reads mocked (in-memory records; empty sentinel files on disk for the builder's existence checks); all outputs written ONLY to C:\Users\vixagent\AppData\Local\Temp\opencode\model_checks\ (wiped and recreated by the harness each run). Small synthetic logistic fits exercise the code paths. Result: 'SYNTHETIC CHECK SUMMARY: 49/49 assertions passed'.
  B1 (builder, valid synthetic case): 9/9 - sample written, schema matches SAMPLE_COLUMNS, y_20 equals file y_true for all rows, y_15/y_30 derived correctly from r_next, r_next round-trips exactly through repr().
  B2 (builder rejects a wrong primary target): abort 'primary target verification FAILED', no output written.
  B3 (builder rejects a non-adjacent outcome_date): abort 'not the immediate next S&P session', no output written.
  B4 (builder rejects an audited-count deviation): abort 'audited expectation', no output written.
  F1 (dev stage on a synthetic common sample: 30 train / 20 validation rows, y_30 single-class in validation): 35/35 - 3 validation prediction files, 54 grid rows (3 thresholds x 3 configs x 6 C), exactly 9 selected candidates, all fits OK, 9 diagnostics rows with m30 AP/AUC = undefined_single_class x3 and m20 AP numeric, 15 risk-bin rows with counts summing to n_valid, model_config.json contains seed 20595 / calibration 'none' / final_fit 'training rows only' / tie-break 1e-12, 9 pipelines saved and loadable, p_fixed_train equals the synthetic train prevalences.
  F2 (risk-bin semantics): 5/5 - right-on-ties assignment verified (p == cut joins the bin to its right), ties counted, bin counts sum to n, empty-bin note condition.
  G1 (frozen-test on a synthetic test matrix without y_true): 7/7 - 3 frozen files, schema has no y_true, 10 rows, probabilities in [0,1], dates preserved.
  G2 (frozen-test rejects y_true): abort 'test outcomes must not be accessed'.
  G3 (frozen-test rejects an extra column): abort 'does not match the required columns'.
  G4 (frozen-test rejects an empty feature value): abort 'sp500_return_t is not a valid number', no imputation, no output written.
  Harness-side bugs fixed during the run (these were test-harness defects, NOT defects in the created scripts): B2/B3 initially built tampered records from raw strings instead of parsing them with csv.reader; G4 initially expected a different abort message ('does not impute' instead of 'not a valid number', which is the correct first check for an empty value); an earlier run also revealed the builder's input-existence check needs the sentinel files (also harness-side).
- Import check (previously recorded in DEC-008, exit 0): numpy 2.5.4, pandas 3.1.1, scipy 1.18.1, sklearn 1.9.1, statsmodels 0.15.0, matplotlib 3.11.2, joblib 1.6.0.

No real data was read by the builder or by any model-fitting code; no analytical CSV, pipeline or model_config.json was created outside the temp directory; results/workflow/, data/derived/workflow/ and analyst_inputs/ were not written to by these tests. No packages were installed; no test files were accessed; the manifest and frozen instructions were not modified.
Alternatives considered: keeping safe_metric() (rejected: dead code obscures the explicit single-class rule); letting sklearn's 0.0 stand for undefined AP/AUC (rejected: an invented metric violates the approved reporting rule).
Reason: verification before any real-data execution, per the approved plan.
Information available when deciding: plan.md v3.0, AGENTS.md, DEC-008 approved choices, the created scripts, the synthetic harness and its actual outputs.
Files affected: src/workflow/build_common_sample.py (created), src/workflow/fit_and_predict.py (created + 2 amendments above), results/workflow/decisions.md (this entry). Temp harness files are outside the project.
Human approval required: Yes - for real-data execution (builder, dev stage) and later for the frozen-test stage after the code freeze; the script amendments themselves are submitted as part of the code for review.
Approval status: PENDING researcher code review. Proposed real-data commands (NOT yet run):
  Set-Location C:\Users\carol\vix-workflow; & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\build_common_sample.py'
  & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\fit_and_predict.py' --stage dev
  Later, after the researcher releases test features in a controlled environment: & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\fit_and_predict.py' --stage frozen-test --test-features <path supplied by researcher>

---
Decision ID: DEC-010
Date/time: 2026-11-15 17:20 approx. (+01:00; wall-clock not verified by the agent)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Targeted pre-freeze corrections from the researcher's code review; in-place edits of the two existing scripts; re-run of all synthetic tests plus newly required cases
Decision: The researcher's code review reproduced defects; targeted corrections were authorized in place (prior decision entries preserved). Changes to fit_and_predict.py: (1) test-feature columns are resolved by NAME - the header is checked before any data record is read, the column set must match exactly (no extras, no missing; y_true is still rejected outright), any header order is accepted and every field is mapped through its column name, so reordered headers can no longer be interpreted positionally; (2) test dates: outcome_date must lie in 2021-01-01..2025-12-31 inclusive; feature_date AND outcome_date are checked for strict ascending/unique ordering; feature_date < outcome_date is preserved; the first test feature date may legitimately be in 2020 (no range constraint on feature_date); (3) each joblib pipeline is saved through dump_pipeline_exclusive() using an exclusively created binary handle open(path, "xb"); if a pipeline file appears after the preliminary existence check, the run aborts with an explicit message and the existing bytes are left unchanged (the misleading generic 'Nothing was written.' suffix is not used for this abort because earlier outputs may legitimately exist); (4) development input integrity: load_sample() now validates partition labels ('train'/'validation'; unknown partitions abort - no silent omission), per-partition outcome-date ranges (train 2000-01-01..2015-12-31, validation 2016-01-01..2020-12-31), binary labels y_20/y_15/y_30/y_true_file and their consistency with r_next (y = 1 iff r_next <= threshold; y_true_file must equal y_20), and logs reconciled counts (train + validation == total); (5) metrics: AP and ROC-AUC are treated separately - both classes present: both computed normally; all validation labels positive: AP = 1 (precision is 1 at every threshold; numeric), ROC-AUC undefined_single_class; no positive labels: AP undefined_no_positive, ROC-AUC undefined_single_class; Brier and observed prevalence stay numeric; degenerate values are computed WITHOUT calling sklearn; (6) convergence-warning messages now state that those candidates are excluded from selection, consistent with select_C() which only accepts fit_status exactly "OK"; the end-of-run summary line states the same. Changes to build_common_sample.py: S&P metadata records 2 and 3 must be non-empty (explicit abort, no IndexError on empty records) and any nonpositive Close aborts BEFORE the division defining r_next, with an explicit message. Unchanged by design (approved choices preserved): logistic regression, feature sets, C grid {0.03,0.1,0.3,1,3,10}, training-only StandardScaler, class_weight=None, no calibration, selection by validation Brier with the 1e-12 smallest-C tie-break, final fit on training only, robustness thresholds, all output paths and schemas (no schema changes; degenerate metric labels are string cell values).
Verification actually executed (all with the workspace interpreter and -B; synthetic inputs only; all outputs confined to C:\Users\vixagent\AppData\Local\Temp\opencode\model_checks\):
- Syntax checks (compile-only): both edited scripts -> SYNTAX_OK.
- Full synthetic harness re-run (previous B/F/G sections) plus newly required cases: 'SYNTHETIC CHECK SUMMARY: 74/74 assertions passed'. Highlights: B1-B4 9/9 + 5 abort/validation assertions unchanged in outcome; F1 37/37 (now expects m30 AP = undefined_no_positive AND AUC = undefined_single_class; m20/m15 numeric); F2 5/5; G1 7/7; G2 y_true rejected; G3 extra column rejected; G4 empty value -> 'not a valid number', no imputation; H1 reordered test columns produce predictions IDENTICAL (all four probability columns, exact repr equality) to the name-ordered run; H2 outcome_date 2026-01-05 rejected ('outside the test period 2021-01-01..2025-12-31'); H3 duplicate feature_date rejected ('breaks strict ascending/unique ordering by feature_date'); H4 dump_pipeline_exclusive on an existing file aborts ('exclusive creation refused') and the existing bytes remain unchanged (b'PRE-EXISTING-BYTES'); H4b integration variant - with ensure_unique bypassed (simulating the race) and pipeline_model3.joblib pre-created, the dev stage aborts at the dump and the sentinel bytes (b'FROZEN-BYTES-DO-NOT-TOUCH') are unchanged; H5 unknown partition 'test' aborts ('is unknown'), a train row with outcome_date 2016-06-01 aborts ('outside 2000-01-01..2015-12-31'), a validation row with y_20=1 but r_next=0.001 aborts ('inconsistent ... y = 1 iff r_next <= -0.02'); H6 all-positive validation -> AP = 1 (numeric 1.0) and ROC-AUC undefined_single_class for thresholds 20 and 15, while threshold 30 (no positives) gives AP undefined_no_positive and ROC-AUC undefined_single_class; all-negative validation -> undefined_no_positive x9 and undefined_single_class x9; Brier stays numeric in all degenerate rows; H7a empty S&P metadata record aborts ('S&P record 2 (metadata) is empty'); H7b zero Close aborts before division ('S&P record 4 has a nonpositive Close (0) ... no division is attempted'); H8 with Pipeline.fit/fit_transform, LogisticRegression.fit and StandardScaler.fit(+fit_transform) patched to raise on any call, the frozen-test stage completes normally and writes all three predictions_frozen files - no fitting method was invoked.
- One initial failure (73/74) was a HARNESS bug, not a script defect: the H5c mutation targeted outcome_date '2018-01-05', which does not exist in the synthetic sample (validation dates are 2018-02-01..2018-02-20), so no row was modified and the dev stage correctly completed; after correcting the harness date to '2018-02-05' the full run passed 74/74.
No real inputs were read by either script; no analytical CSV, pipeline or model_config.json was created outside the temp directory; no packages installed; no test data accessed; manifest and frozen instructions untouched. Prior decision entries preserved.
Alternatives considered: positional interpretation with a rejection of reordered headers (rejected in favour of name-based resolution, which is strictly safer and was the researcher's alternative option); extra metric-note columns in validation_diagnostics.csv (rejected: keeps the documented schema unchanged; the degenerate labels are explicit cell values).
Reason: fixing review-reproduced defects before the code freeze, per the researcher's authorization.
Information available when deciding: the researcher's review instructions (verbatim in this session), the two scripts, the synthetic harness and its actual outputs.
Files affected: src/workflow/build_common_sample.py (edited in place), src/workflow/fit_and_predict.py (edited in place), results/workflow/decisions.md (this entry). Temp harness files are outside the project.
Human approval required: Yes - real-data execution (builder, dev stage) remains pending; the frozen-test stage additionally requires the researcher's controlled test-feature release after the freeze.
Approval status: PENDING researcher review of the corrections. Proposed real-data commands (NOT yet run, unchanged from DEC-009):
  Set-Location C:\Users\carol\vix-workflow; & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\build_common_sample.py'
  & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\fit_and_predict.py' --stage dev
  Later, after the researcher releases test features in a controlled environment: & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\fit_and_predict.py' --stage frozen-test --test-features <path supplied by researcher>

---
Decision ID: DEC-011
Date/time: 2026-11-15 17:45 approx. (+01:00; wall-clock not verified by the agent)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Human authorization of the first real-data execution (builder + development stage)
Decision: The researcher approves the first real-data execution of (1) src/workflow/build_common_sample.py and (2) fit_and_predict.py --stage dev, from C:\Users\carol\vix-workflow, executed separately with the workspace interpreter and -B. This approval EXCLUDES frozen-test execution and any code/model freezing; the header-first reading defect in frozen-test remains to be corrected before the code freeze. Before execution: confirm that data/derived/workflow/common_sample.csv and all proposed development outputs are absent (if any exists, stop without overwriting or deleting it). The dev stage may run only if the builder exits successfully and confirms the audited counts (5263 total, 4004 training, 1259 validation). Authorized writes: data/derived/workflow/common_sample.csv; the development outputs declared in fit_and_predict.py; appended entries in results/workflow/decisions.md. Exclusive creation is preserved. If either command fails, record the exact error and any partial outputs, then stop without repairs or retries. After successful execution: report commands, exit codes and console output; read back the configuration, complete search results, validation diagnostics, risk-bin file and validation prediction files; summarize selected C values, failed fits/convergence warnings, validation Brier scores versus both frequency baselines, and undefined metrics or empty risk bins; confirm the expected output files; append the outcome to decisions.md. Validation results support selection only; they are NOT final test evidence.
Exact authorized commands:
  & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\build_common_sample.py'
  & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\fit_and_predict.py' --stage dev
Information available when deciding: DEC-009/DEC-010 submitted code and test evidence, the researcher's approval instruction.
Files affected: data/derived/workflow/common_sample.csv (new), the development outputs declared in fit_and_predict.py (new), results/workflow/decisions.md (appended entries).
Human approval required: Yes - obtained for these two commands only.
Approval status: APPROVED for the builder and the dev stage. Frozen-test, freezing, and any repairs/retries remain unauthorized.

---
Decision ID: DEC-012
Date/time: 2026-11-15 18:05 approx. (+01:00; wall-clock not verified by the agent)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Execution of the researcher-approved first real-data run (builder + development stage); outcome record
Decision: Per DEC-011, the two authorized commands were executed separately from C:\Users\carol\vix-workflow after confirming that all 17 target paths (common_sample.csv + 8 dev CSV/JSON outputs + 9 pipeline files) were absent. Both commands exited 0. No repairs, retries, script modifications, package installations, test-file access, frozen-test execution or freezing were performed.
Execution record:
1) & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\build_common_sample.py' -> EXIT=0.
   Console (key lines): S&P 5287 records -> 5284 data records after header + 2 metadata records removed; 5284 sessions 2000-01-03..2020-12-31, ascending unique dates verified; TV 5264 records -> 5263 data rows after header removal; all 5263 records verified, no filtering; train=4004 validation=1259 (expected 4004/1259) - audited counts confirmed; output data/derived/workflow/common_sample.csv written (5263 rows); primary target verified for all 5263 rows (y_true == (r_next <= -0.02)); train event counts: y_20 189/4004, y_15 338/4004, y_30 64/4004.
2) & 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\vix-workflow\src\workflow\fit_and_predict.py' --stage dev -> EXIT=0.
   Console (key lines): sample re-validated (5263 rows; train=4004 validation=1259; reconciled); seed 20595; grid [0.03,0.1,0.3,1,3,10]; preprocessing training-only StandardScaler, no imputation, no calibration, class_weight=None, final fit on training rows only; 54 grid candidates evaluated; failed fits reported: 0; convergence warnings: 0 (candidates with convergence warnings are excluded from selection); NOTE printed: validation supported selection only, NOT an independent final evaluation.
Read-back verification (all values below are read from the saved files; the file-name generators are the scripts above):
- model_config.json: run_id workflow; created 2026-11-15T15:44:58 (server clock); seed 20595; python 3.12.16, sklearn 1.9.1, numpy 2.5.4, joblib 1.6.0; algorithm logistic regression (L2, lbfgs); lr_static_params penalty l2, class_weight null, solver lbfgs, max_iter 1000, random_state 20595; c_grid [0.03,0.1,0.3,1.0,3.0,10.0]; tie_break 1e-12 smallest C; calibration none; final_fit training rows only; rows total 5263 train 4004 validation 1259; p_fixed_train: 20 -> 0.0472027972027972, 15 -> 0.08441558441558442, 30 -> 0.015984015984015984.
- grid_search_results.csv: 55 lines (header + 54 candidate rows = 3 thresholds x 3 configs x 6 C); all fit_status OK; exactly 9 rows selected=yes, one per threshold/config; no FAILED and no CONVERGENCE_WARNING entries.
- Selected C values and selected-candidate validation Brier (from grid_search_results.csv / model_config.json): threshold -2%: sp500_only C=0.03 (0.038894284061889266), model1 C=0.03 (0.035774767260363424), model3 C=10 (0.035311853890893197); threshold -1.5%: sp500_only C=0.03 (0.056844455911244721), model1 C=0.03 (0.054527772063994139), model3 C=0.03 (0.053834598459826979); threshold -3%: sp500_only C=0.03 (0.017826113232231686), model1 C=0.03 (0.015987257477696741), model3 C=0.03 (0.016007817852529475). All nine selections had ties_within_1e-12=1 (no tie-break needed).
- validation_diagnostics.csv (9 rows, all numeric; NO undefined metrics - the real validation set has both classes at every threshold, observed prevalence 0.03971405877680699 / 0.062748212867355047 / 0.017474185861795076): AP 0.1606-0.2554, ROC-AUC 0.7647-0.8995 across the nine model columns (details in the file).
- Validation Brier scores versus both frequency baselines (computed by read-back from the validation_predictions files; descriptive only - selection was made by the script on the same validation data, and these are NOT final test evidence):
    threshold -2%  (events 50/1259): p_fixed 0.038192933515492217 | p_expanding 0.038187474651647804 | p_sp500_only 0.038894284061889273 | p_model1 0.035774767260363417 | p_model3 0.035311853890893197
    threshold -1.5% (events 79/1259): p_fixed 0.059280349639117165 | p_expanding 0.05918049839296706 | p_sp500_only 0.056844455911244721 | p_model1 0.054527772063994139 | p_model3 0.053834598459826979
    threshold -3%  (events 22/1259): p_fixed 0.017171059296527156 | p_expanding 0.017174019408359349 | p_sp500_only 0.017826113232231686 | p_model1 0.015987257477696741 | p_model3 0.016007817852529475
  Descriptive summary (no causal or final-evaluation claim): at -1.5% all three fitted configurations beat both frequency baselines; at -2% model1 and model3 beat both baselines while the S&P-only control is worse than both; at -3% model1 beats both baselines, model3 sits between them, and the S&P-only control is worse than both.
- validation_predictions{,_m15,_m30}.csv: each 1259 data rows + header; schema feature_date,outcome_date,y_true,p_fixed,p_expanding,p_sp500_only,p_model1,p_model3; dates 2016-01-04..2020-12-31; y_true events 50 / 79 / 22.
- risk_bins_frozen.csv: 15 data rows (3 thresholds x 5 prediction columns); quantile_method linear at index (n-1)*q; assignment right-on-ties via np.searchsorted side='right'. Documented degenerate rows: the three p_fixed rows are constant probabilities (all four cut values equal the constant, ties=1259, bins 1-4 empty, all 1259 in bin 5 - documented in the notes column as 'duplicated cut values ... empty bins: 1,2,3,4'); the p_expanding row at -3% and the p_model1 rows at -2%/-1.5%/-3% each show ties40=2 (a probability exactly at the 40% cut goes to the bin on its right, per the frozen rule); all model/expanding rows have bin counts 252/252/251/252/252 or 252/251/252/252/252 summing to 1259; no other empty bins.
- Expected output files confirmed present in results/workflow: grid_search_results.csv, validation_diagnostics.csv, risk_bins_frozen.csv, model_config.json, validation_predictions.csv, validation_predictions_m15.csv, validation_predictions_m30.csv, and the 9 pipeline_{sp500_only,model1,model3}{,_m15,_m30}.joblib files. Pre-existing audit/manifest/decision files untouched.
Alternatives considered: none requiring a deviation; execution followed the authorized commands verbatim.
Reason: approved first real-data execution.
Information available when deciding: DEC-011 authorization, the scripts as reviewed (DEC-009/DEC-010), the actual console outputs and saved files.
Files affected: data/derived/workflow/common_sample.csv (new), the development outputs listed above (new), results/workflow/decisions.md (this entry).
Human approval required: Yes - obtained for these two commands (DEC-011).
Approval status: EXECUTED AS APPROVED. Frozen-test execution and code/model freezing remain unauthorized and pending; the header-first reading defect in frozen-test remains to be corrected before the code freeze. Validation results support selection only; they are NOT final test evidence.

---
Decision ID: DEC-013
Date/time: 2026-11-15 18:55 approx. (+01:00; wall-clock not verified by the agent)
Run ID: workflow
Agent role: Supervised Analyst (LLM: OpenCode / GLM-5.3-Flash Free, per run_manifest.md)
Task: Authorized targeted pre-freeze correction of the frozen-test file-reading/header-validation block; verification; narrative correction for the -3% comparison
Decision: Per the researcher's authorization, and without rerunning the builder, the development stage or the hyperparameter search, the file-reading/header-validation block in run_frozen_test() was replaced with the researcher-specified header-first streaming structure: the header record is read first via next(reader, None); an empty file aborts; a y_true header aborts with 'data records were not read' BEFORE any data record is read; a column-set mismatch aborts; col_index is then built by name; data records are streamed with data = list(reader). The superseded header-validation block and data = records[1:] were removed. The header-removal row-count log now uses len(data)+1 before and len(data) after. Name-based parsing, the model-comparison narrative below, and all other behaviour are unchanged. No modelling choice, hyperparameter, feature set, output path or schema was changed; no model was refitted; no package installed; no real test features/outcomes accessed; the manifest, freeze artifacts and all real outputs untouched (verified by SHA-256).
NARRATIVE CORRECTION for the -3% comparison (correcting DEC-012's descriptive summary): DEC-012 wrote 'at -3% model1 beats both baselines, model3 sits between them, and the S&P-only control is worse than both.' The phrase 'model3 sits between them' was misleading: model3's validation Brier at -3% (0.016007817852529475, from grid_search_results.csv / validation_predictions_m30.csv) is LOWER than both frequency baselines (p_fixed 0.017171059296527156, p_expanding 0.017174019408359349), so at -3% BOTH model1 (0.015987257477696741) and model3 beat BOTH baselines; 'between' described only model3's position in the ranking between model1 and the baselines, not a failure to beat the baselines. The S&P-only control (0.017826113232231686) remains worse than both baselines at -3%. These remain selection-stage, validation-only descriptions and are NOT final test evidence.
Verification actually executed (workspace interpreter, -B; synthetic inputs only; ALL writes in C:\Users\vixagent\AppData\Local\Temp\opencode\; real saved pipelines/config loaded for prediction only via byte-identical temp copies):
1) Syntax check (compile-only): SYNTAX_OK.
2) Guarded synthetic iterator, forbidden header (header ends with y_true; a second record request raises AssertionError): the function aborted on the header ('test features file contains y_true; data records were not read') and NO data record was requested after the header. Focused script: verify_frozen_reading.py -> 15/15 assertions.
3) Guarded synthetic iterator, unexpected-column header (extra 'secret' column): aborted on the header ('test features header does not match the required columns'); no data record requested.
4) Valid ordered and reordered synthetic test feature files (identical values, 10 records, outcome dates 2021-01-05..2021-01-14) with Pipeline.fit/fit_transform, LogisticRegression.fit and StandardScaler.fit/fit_transform patched to raise AssertionError on ANY call: both runs completed without invoking any fitting method, and predictions_frozen{,_m15,_m30}.csv from the ordered and reordered runs are IDENTICAL row-for-row across all four probability columns (exact repr equality) using the real frozen pipelines.
5) SHA-256 before/after over every file in results/workflow (including decisions.md and run_manifest.md), data/derived/workflow/common_sample.csv and src/workflow/fit_and_predict.py: all unchanged; no new files appeared in results/workflow; the real frozen prediction files were never created there.
Full synthetic harness re-run (synthetic_checks_modelling.py, with its G2 needle updated to the newly authorized abort message 'data records were not read' - a harness-side wording update, not a script change): 'SYNTHETIC CHECK SUMMARY: 74/74 assertions passed' (all B/F/G/H sections including G1/G3/G4/H1/H8 which exercise the new reading block).
Alternatives considered: keeping the previous whole-file read (rejected per the researcher's instruction; the streaming structure makes 'abort on header before reading data' verifiable).
Reason: pre-freeze correction of a review-identified defect, per explicit authorization.
Information available when deciding: the researcher's instruction (verbatim structure), the script, the verification outputs.
Files affected: src/workflow/fit_and_predict.py (edited in place, authorized), results/workflow/decisions.md (this entry). Temp verification scripts/outputs are outside the project.
Human approval required: Yes - frozen-test execution and code/model freezing remain pending; this correction is submitted for review as part of the code to be frozen.
Approval status: PENDING researcher review. Frozen-test execution and freezing remain unauthorized.

## Code/model freeze
Date/time: 2026-11-15T16:06:04.0013785+01:00
Recorded by: beltramicv\carol
Authoritative record: C:\Users\carol\my-analysis\workflow_code_model_freeze.json
Test-feature release: NOT AUTHORIZED.
SHA-256 inventory:
cf25e68b466ced2712a82961c93b3145cae6600b51a0f7fe668cb9575d9aefce  src/workflow/build_common_sample.py
881270a094c118ff3b7016f84341d3ae6fbab11cf160b26ee04de6d5820a5007  src/workflow/fit_and_predict.py
79edebddb61f82f36a8793986e5d9001b9a393d2ba42d7dfdc59204ca9d4553e  pyproject.toml
40d1b47beef55dbe0dc534eab9db36bfa5f7e38a8cb2a44816f2592e1c9acb7c  uv.lock
ea827c3172718f3e7414d23adc9d70a71bf50b28bf322caaf52a17611e30cb81  plan.md
127b412e7442ebd46b7e256b05e4970ebc7d2dc9d43616a355e6345d982fa051  AGENTS.md
4819e01e817453e7103657ed8dca3b992ef02edb59ede4df0e9c59d539902c20  data/derived/workflow/common_sample.csv
cf7522f7afa06a882026d6966f0f0de299e13d466304ebf3e54690bc463a5a4a  results/workflow/model_config.json
72c291985fdacea5cb6bc408db0f2bfb52c4018e44ad37cc41101c3972a3d9a9  results/workflow/grid_search_results.csv
ab2d21e5459341fc4a3cb46fefb9778e01561bb8409f718591d3a4f1dcf7acfe  results/workflow/validation_diagnostics.csv
44acc02edfa591b3cb4c588339941293bd683cb28d3a3805279372c12a61e17a  results/workflow/risk_bins_frozen.csv
015618b38c19bf1129bef06bfaa1e5ad371dab6a17a7838ad7e38c58f5aa28cb  results/workflow/validation_predictions.csv
4eef6e3b4d448c85d9e35891072e42c6a9b47528db15241ba02ad3d1e2a2f44e  results/workflow/pipeline_sp500_only.joblib
374e50433cd75889155794baeba36e4c33901ac2e655bfcba940d512278a3e31  results/workflow/pipeline_model1.joblib
051ab9cf4636615eba2165b6de6b26bc1e1f6f16a8f2685cd022eb2199985835  results/workflow/pipeline_model3.joblib
188b7d093b6ceb64dd8f402cf20e36c1b408d39f2a4345b4cc5ab0a934839693  results/workflow/validation_predictions_m15.csv
52546e699e16e3391ff7e42ed5b5f160d27f75b9b979760db63f657534a5e1e4  results/workflow/pipeline_sp500_only_m15.joblib
b83acb91d0e29db6f8437557a0a3c2d57309b8140450b99d2f1d24636b9f6dff  results/workflow/pipeline_model1_m15.joblib
e3842d02873c99f6ade9c24ccd06e4166bf2a7c63ac00f584cf6a4dcd9f794f0  results/workflow/pipeline_model3_m15.joblib
085c3e6c3b9c445ff0b06feb828393ce06c7416191c65ce0ba25d16f618b7c97  results/workflow/validation_predictions_m30.csv
c281b847631100c0175ba18a33d49cdbc9e126c9be028534eeab2eba5bcf43df  results/workflow/pipeline_sp500_only_m30.joblib
dc281df85c753e87a54617aee9298a5c1cc3f8f32cdda4b606c304a0953eebb2  results/workflow/pipeline_model1_m30.joblib
d5a6624ce3240875e8d80477f1a028ab8cb39319d9e6e4766fadefddb6dc8ef7  results/workflow/pipeline_model3_m30.joblib

## Controlled test prediction and prediction freeze
Date/time: 2026-11-15T16:28:51.4551724+01:00
Recorded by: beltramicv\carol
Authoritative record: C:\Users\carol\my-analysis\workflow_prediction_freeze.json
Code/model artifact hashes verified unchanged before and after execution.
Independent evaluation: NOT STARTED.
5878d0e3a4f1cbd985cc1220ce00b4fc0651839aa289338cc12d738688cbcabe  results/workflow/predictions_frozen.csv
82d9c8993172898ac35b64ad702b85c7de4d28c4537b4fe1895b25d88b62d2a9  results/workflow/predictions_frozen_m15.csv
dcc68c16bd0e992f498f831e965cba59a7d0aeb99627fbab68130e713c2f0a9f  results/workflow/predictions_frozen_m30.csv


## Prediction-freeze recovery — 2026-11-15T16:42:42+01:00
Recorded by: beltramicv\carol
Correction: the earlier entry referencing workflow_prediction_freeze.json does not certify a completed freeze: that record is empty. The empty file and prior log entries are preserved.
Authoritative recovery record: C:\Users\carol\my-analysis\workflow_prediction_freeze_recovered.json
Record SHA-256: 31549cb3db4419db945bbfc89433fd91121265a37d30c0b44d4b97e5d597c6a5
Current code/model hashes match the pre-test freeze; existing predictions match a prediction-only check. Original execution timing/checks are not retroactively certified. No model refitted or prediction CSV rewritten.
5878d0e3a4f1cbd985cc1220ce00b4fc0651839aa289338cc12d738688cbcabe  results/workflow/predictions_frozen.csv
82d9c8993172898ac35b64ad702b85c7de4d28c4537b4fe1895b25d88b62d2a9  results/workflow/predictions_frozen_m15.csv
dcc68c16bd0e992f498f831e965cba59a7d0aeb99627fbab68130e713c2f0a9f  results/workflow/predictions_frozen_m30.csv
Independent evaluation: NOT STARTED.


## Independent evaluation — 2026-11-15T17:01:27+01:00
Recorded by: beltramicv\carol
Output: C:\Users\carol\my-analysis\results\workflow_independent_evaluation
All three fixed thresholds evaluated; independent CSV checks passed.
Frozen model/prediction and original raw/script hashes unchanged.
Primary H1 decision: partial evidence
Robustness results are separate; no predictive models were changed.
Completion record SHA-256: 7235a807843c0a53f0a7751c2632f0ca3a57061c4bc58874549fbe14b1a20f8e


## Final reports installed — 2026-11-15T17:29:22+01:00
Recorded by: beltramicv\carol
Delivery manifest SHA-256: c48485fcab91f4779edd4e5978abb86ca7868f6c3e8d59cc263a311d509e314d
New files copied exclusively: 42
Report: results/workflow/report.md
Data report: results/workflow/data_integrity_report.md
Numerical verification: PASS — results/workflow/final_verification.json
Primary H1: partial evidence; ordered comparisons PASS / PASS / FAIL.
Existing frozen artifacts unchanged before and after installation.
Human manifest/transcript fields remain to be finalized; no complete transcript export is certified here.

## Supervised workflow closure

Recorded at: [actual date, time and UTC offset]
Recorded by: Carolina Vittoria Beltrami
Run ID: workflow

The researcher confirms that the updated manifest was saved,
session transcripts were archived, the three report claims were
manually checked, and the final backup was completed.

Data audits, development, code/model/prediction freezing,
independent evaluation and numerical verification are complete.

Primary H1 conclusion: PARTIAL EVIDENCE.
Model 3 comparisons against fixed frequency, expanding frequency
and S&P-only: PASS / PASS / FAIL.

No models were refitted or revised after test evaluation.
The supervised workflow is closed.
Agent A, Agent B and critic remain separate project stages.
