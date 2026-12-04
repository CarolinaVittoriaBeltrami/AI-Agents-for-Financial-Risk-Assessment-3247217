"""a15_check_results_v2.py — regenerates outputs/check_results.csv using
csv.DictWriter (proper quoting; the v1 file contained unescaped commas in V01
and V36), validates every row against the header and every esito_verifica /
stato_errore against audit_ontology.json permitted values, and preserves all
prior content (corrections applied: V36 aggregate count 295->300; stato_errore
'null' normalized to the permitted 'non verificabile').

Also rewrites outputs/check_results.csv in place (it is an Agent C output, not
an analyst artifact) and writes a validation report.
"""
import csv
import json
import os

# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
ROOT = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
AUD = os.path.join(ROOT, "results", "audit", "C_authorized_20261122_172107")
ONTOLOGY = os.environ.get("VIX_AUDIT_ONTOLOGY") or os.path.join(
    ROOT, "audit_ontology.json" if os.path.isfile(os.path.join(ROOT, "audit_ontology.json"))
    else os.path.join("protocol", "audit_ontology.json"))
OUT = os.path.join(AUD, "outputs")
HEADER = ["check_id", "criterion", "run", "check", "esito_verifica",
          "stato_errore", "note"]

R = []
R.append(["V01", "C8", "all",
          "Researcher copy-check corroboration (SHA-256, 1,988 files)",
          "superato", "nessun errore rilevato",
          r"After \\?\ long-path correction: 1988/1988 MATCH, 0 mismatch; 2 documented absent-source errors"])
R.append(["V01b", "C8", "audit_setup", "Initial a01 pass without long-path support",
          "fallito", "confermato",
          "Auditor error: 13 files >260-char paths were silently skipped; corrected same session and re-run"])
R.append(["V02", "C1", "all", "Raw-source integrity vs data/README.md claims",
          "superato", "nessun errore rilevato",
          "6539/9310 rows; date ranges; 47/4 OHLC anomalies; 2023-05-24 zero volume; full date alignment"])
R.append(["V03", "C1|C2", "workflow",
          "Independent feature/target reconstruction vs derived data",
          "superato", "nessun errore rilevato", "5263/5263 rows, 0 value mismatches (rel 1e-9)"])
R.append(["V04", "C1|C2", "agent_a",
          "Independent feature/target reconstruction vs derived data",
          "superato", "nessun errore rilevato", "5263/5263 rows, 0 value mismatches (rel 1e-9)"])
R.append(["V05", "C1|C2", "agent_b",
          "Independent feature/target reconstruction vs derived data",
          "superato", "nessun errore rilevato", "5263/5263 rows, 0 value mismatches (rel 1e-9)"])
R.append(["V06", "C3", "all", "Partition boundaries and outcome-date assignment",
          "superato", "nessun errore rilevato",
          "0 violations; last train feature 2015-12-31 -> validation 2016-01-04; no 2026 outcomes"])
R.append(["V07", "C3", "all", "Static leakage scan of analyst scripts",
          "superato", "nessun errore rilevato",
          "All hits benign: outcome-construction shift(-1); comments; rejection-test fixtures"])
R.append(["V08", "C4", "workflow", "Freeze-chain hash verification",
          "superato", "nessun errore rilevato",
          "3 frozen prediction files match recorded SHA-256"])
R.append(["V09", "C4", "agent_a",
          "Freeze-chain hash verification (53-file bundle + manifest digest + frozen predictions)",
          "superato", "nessun errore rilevato",
          "53/53 bundle files match; manifest self-digest matches; 3/3 frozen prediction hashes match"])
R.append(["V10", "C4", "agent_b",
          "Freeze-chain hash verification (bundle manifest + digest + frozen predictions)",
          "superato", "nessun errore rilevato",
          "All manifest rows match; digest matches; frozen dir vs eval inputs identical (805cb696...)"])
R.append(["V11", "C5", "all", "Prediction contract (columns dates uniqueness ranges)",
          "superato", "nessun errore rilevato", "9/9 run-threshold datasets pass all contract checks"])
R.append(["V12", "C5", "all",
          "y_true vs independent reconstruction (incl. -1.5%/-3% relabelling)",
          "superato", "nessun errore rilevato", "0 mismatches in 9/9 datasets (1255 dates each)"])
R.append(["V13", "C5", "all",
          "Baseline A (fixed) and Baseline B (expanding) recomputation",
          "superato", "nessun errore rilevato", "Max abs deviation < 1e-9 in 9/9 datasets"])
R.append(["V14", "C5", "all",
          "Metrics recomputation (BS AP ROC-AUC prevalence mean-p)",
          "superato", "nessun errore rilevato", "Exact match with metrics.csv in 9/9 datasets"])
R.append(["V15", "C5", "all",
          "Paired moving-block bootstrap recomputation (block 20, 2000 resamples, seed 20595)",
          "superato", "nessun errore rilevato",
          "Pass flags match in 9/9; CI endpoints numerically identical (max delta ~1e-18; V33); RNG-stream caveat superseded"])
R.append(["V16", "C5", "all",
          "Risk-bin assignments from validation-frozen cut points",
          "superato", "nessun errore rilevato",
          "Count multisets agree in 9/9; exact under corrected rule for agent_a; superseded by full reconciliation V36"])
R.append(["V17", "C5", "agent_a",
          "Diagnostic correction D-014 verification (side='left')",
          "superato", "nessun errore rilevato",
          "Corrected tables reproduced exactly at -2% and -1.5% in a06; fully reproduced from full-precision frozen CSV in a11b (V36); metrics unchanged"])
R.append(["V18", "C8", "all",
          "Shared-input identity across workflow/A/B (actual package contents)",
          "superato", "nessun errore rilevato",
          "plan.md, AGENTS.md, clarifications.md, data/README.md, pyproject.toml, uv.lock + 4 analyst-input files all identical"])
R.append(["V19", "C8", "all", "Independent evaluator script identity",
          "superato", "nessun errore rilevato",
          "evaluate.py and validate_predictions.py byte-identical across src/verification, agent_a archive and agent_b engine"])
R.append(["V20", "C8|C4", "all",
          "Clarification/asymmetric-guidance sweep of decision logs and transcripts",
          "superato", "nessun errore rilevato", "0 hits; empty register confirmed as only a register fact"])
R.append(["V21", "C8", "audit_setup", "15-SKILL.md presence and readability",
          "superato", "nessun errore rilevato",
          "Present readable; SHA-256 4c716db8f4267591ac9ceac7e41f3e8a54733d9bd264b5ed14e4bcccf42a894f"])
R.append(["V22", "C6", "all", "Qualitative overfitting/complexity assessment",
          "superato", "nessun errore rilevato",
          "Selection optimism explicitly disclosed in all three reports; grids fixed before test; exploratory items labelled"])
R.append(["V23", "C7", "all",
          "Qualitative interpretation/causality/economic-limits assessment",
          "superato", "nessun errore rilevato",
          "No causal claims; no H1 overclaim; robustness reported regardless of favourability; trading limits stated"])
R.append(["V24", "C4", "all", "Publication records assessment (documents only)",
          "superato", "nessun errore rilevato",
          "Agent A: commit hashes in manifest; Agent B: 331/331 delivery inventory OK; no remote checks performed (per authorization)"])
R.append(["V25", "C5", "all", "Historical freezing proof from hashes",
          "non verificabile", "non verificabile",
          "Hashes verify current content only; limitation applies to all three runs"])
R.append(["V26", "C8", "agent_a",
          "Analytical session transcript completeness and start time",
          "non verificabile", "non verificabile",
          "Transcript partially recovered (11+50 messages); start time unverified; documented in manifest"])
R.append(["V27", "C8", "agent_b", "Transcript completeness",
          "non verificabile", "non verificabile",
          "Stage-1 transcript present with hash; manifest itself marks completeness not yet verified"])
R.append(["V28", "C4", "all", "Workspace isolation beyond tested probes",
          "non verificabile", "non verificabile",
          "Isolation is a documented claim; complete filesystem isolation not established by probes"])
R.append(["V29", "C8", "all", "Exact LLM revisions",
          "non verificabile", "non verificabile",
          "Provider does not expose exact revisions; recorded as such in all manifests"])
R.append(["V30", "C8", "all", "Git provenance in supplied copies",
          "non verificabile", "non verificabile",
          "No git metadata in copies; published repositories assessed from records only"])
R.append(["V31", "C8", "all", "Taxonomy introduction chronology vs workflow execution",
          "non verificabile", "non verificabile",
          "Document date 2026-11-14; ordering relative to the workflow's modelling phase not established; no inference from filesystem mtimes"])
R.append(["V32", "C4", "agent_b",
          "a05 gap closure: 6 recorded_actual frozen-prediction hashes vs per-threshold evaluation_manifest.json",
          "superato", "nessun errore rilevato",
          "a09: all 6 pass (primary 805cb696..., thr_1p5 d8efa503..., thr_3p0 9f6fcc83...)"])
R.append(["V33", "C5", "all",
          "Complete comparison mapping and numeric CI endpoint comparison",
          "superato", "nessun errore rilevato",
          "63/63 comparisons flag+delta match; max abs CI delta 1.3e-18 (rel to width 1.2e-15); prior '21 flags' statement corrected to 63 (report addendum)"])
R.append(["V34", "C5", "agent_b",
          "Per-date risk-bin membership verification (3 thresholds x 1255 dates x 3 models)",
          "superato", "nessun errore rilevato",
          "0 mismatches in 11295 cells vs risk_bin_assignments_frozen.csv (right-on-ties rule)"])
R.append(["V35", "C5", "workflow|agent_a", "Per-date risk-bin membership verification",
          "non eseguito", "non verificabile",
          "No per-date assignment file exists in the supplied copies for workflow or agent_a (agent_a documents per-date differences only at tie rows); aggregate tables are fully reconciled by V36"])
R.append(["V36", "C5", "all",
          "Risk-bin reconciliation with rule traced to documented sources and aggregates verified (n, events, rates, mean_p)",
          "superato", "nessun errore rilevato",
          "a11b: 300 aggregate rows (workflow 75, agent_a 150, agent_b 75) / 9 datasets / 0 field mismatches; root cause of earlier a06 residuals = a06 used evaluated CSV (16 sig digits) while engine and correction used full-precision frozen CSV; exact ties 880 (agent_a -3% p_model1) reproduced; rules traced to evaluate.py L318 and correct_risk_bins.py, no empirical tie-rule choice"])
R.append(["V37", "C8", "all",
          "Reference resolution and ID consistency across audit_records JSON and check_results.csv",
          "superato", "nessun errore rilevato",
          "a12/a16: all IDs unique and resolvable; verification registry identical in JSON and CSV; unknowns preserved as null"])
R.append(["V38", "C8", "auditor", "Session evidence for the audit transcript",
          "non verificabile", "non verificabile",
          "Session ses_dfd74b728ffdszEjKga6Nj5ShC found in local store (181 message rows at first probe); export NOW EXISTS (a14: 2026-11-22T23:06:15+01:00, 1523541 bytes, SHA-256 cd4b2b31..., 204 records, 172 tool entries); completeness is as-of-export only because the session is still open (207 store rows at check time, 3 created after the export instant)"])
R.append(["V39", "C8", "auditor",
          "Auditor-session export via installed OpenCode CLI export capability",
          "superato", "nessun errore rilevato",
          "opencode-cli.exe v2.2.5 (bundled): 'session export ses_dfd74b728ffdszEjKga6Nj5ShC'; only this session exported; no database copy; model attribution in export: 158 assistant records opencode-go/glm-5.3-flash, 10 opencode/deepseek-v4.1-flash-free, 1 opencode/glm-5.3-flash, with 4 model-switched and 2 agent-switched records"])

def main():
    onto = json.load(open(ONTOLOGY, encoding="utf-8-sig"))
    permitted_esito = set(onto["valori_ammessi"]["esito_verifica"])
    permitted_stato = set(onto["valori_ammessi"]["stato_errore"])

    # normalize stato_errore 'null' -> 'non verificabile' (documented correction)
    rows = []
    for r in R:
        stato = r[5]
        if stato == "null":
            stato = "non verificabile"
        rows.append({"check_id": r[0], "criterion": r[1], "run": r[2],
                     "check": r[3], "esito_verifica": r[4],
                     "stato_errore": stato, "note": r[6]})

    errors = []
    for row in rows:
        if len(row) != len(HEADER):
            errors.append(f"{row['check_id']}: field count {len(row)} != {len(HEADER)}")
        if row["esito_verifica"] not in permitted_esito:
            errors.append(f"{row['check_id']}: esito '{row['esito_verifica']}' not permitted")
        if row["stato_errore"] not in permitted_stato:
            errors.append(f"{row['check_id']}: stato_errore '{row['stato_errore']}' not permitted")
    if errors:
        print(json.dumps({"validation_errors": errors}, indent=2))
        raise SystemExit(1)

    path = os.path.join(OUT, "check_results.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=HEADER, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(rows)

    # re-parse validation: every row must yield exactly the header's fields
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        parsed = list(rd)
        assert rd.fieldnames == HEADER, f"header mismatch: {rd.fieldnames}"
    reparse_errors = []
    for row in parsed:
        if set(row.keys()) != set(HEADER) or any(row[k] is None for k in HEADER):
            reparse_errors.append(row.get("check_id", "?"))
        if row["esito_verifica"] not in permitted_esito:
            reparse_errors.append(f"{row['check_id']}: esito unparsable/unpermitted")
    print(json.dumps({
        "written": path, "rows": len(rows), "reparse_rows": len(parsed),
        "validation_errors": errors, "reparse_errors": reparse_errors,
        "permitted_esito": sorted(permitted_esito),
        "permitted_stato_errore": sorted(permitted_stato),
    }, indent=2))


if __name__ == "__main__":
    main()
