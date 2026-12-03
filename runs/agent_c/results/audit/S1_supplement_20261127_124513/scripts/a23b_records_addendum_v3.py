"""a23b_records_addendum_v3.py — corrected structured records (v3.0) for the
S1 supplement: adds the reporting-correction verifications and findings on top
of v2, with semantic reference validation. Preserves v2 records in place.
"""
import json
import os

AUD = r"C:\Users\carol\vix-agent-c\results\audit\S1_supplement_20261127_124513"

v2 = json.load(open(os.path.join(AUD, "audit_records_addendum_v2.json"), encoding="utf-8"))

new_verifications = [
    {"verification_id": "SV-13", "finding_id": "SE-F-07", "eseguita_da": "agent_c",
     "procedura": ("Reporting correction: one consolidated table built from the 63 existing "
                   "saved confirmatory rows (9 datasets x 7 comparisons) reading each run's "
                   "original confirmatory_tests.csv and metrics.csv; every saved PASS flag and "
                   "test Brier cross-checked against Agent C's prior recomputation "
                   "(a09_comparison_map.csv): 63/63 verified, 0 conflicts; saved PASS totals "
                   "workflow 6/7, 5/7, 3/7; A 4/7, 4/7, 0/7; B 1/7, 0/7, 0/7; B primary test "
                   "Model 3 Brier 0.030499679270367466"),
     "script_path": "scripts/b05_saved_comparisons_table.py",
     "risultati_path": "outputs/b05_saved_comparisons_table.csv; outputs/b05_summary.json",
     "esito": "superato",
     "limiti": "the counts describe the saved test-partition rows and do not replace the pre-specified H1 rule"},
]
new_episodes = [
    {"tipo": "Episodio", "episode_id": "SE-04", "run_id": "agent_c",
     "fase": "supplement reporting v2.0 (S1)",
     "descrizione": "Agent C's v2.0 comparison section 8/10 mis-transcribed saved test results: workflow -1.5% S&P-only vs expanding reported PASS (saved FAIL), workflow -3% reported as no passes (saved 3 passes: M1 vs fixed, M1 vs expanding, SP-only vs fixed), Agent A -2%/-1.5% S&P-only vs fixed and expanding reported PASS (saved FAIL), and Agent B primary test Model 3 Brier reported as '0.0299+' (saved 0.030499679270367466). Corrected in v3.0 from the saved sources; prior recomputation agreed with the saved rows (0 conflicts).",
     "riferimenti_originali": "methodological_comparison_v2.md sections 8, 10; outputs/b05_saved_comparisons_table.csv; a09_comparison_map.csv"},
]
new_findings = [
    {"tipo": "Rilievo", "finding_id": "SE-F-07", "episode_id": "SE-04",
     "formulato_da": "agent_c", "criterio_di_riferimento": "AGENTS.md 12 (traceability of every reported number)",
     "descrizione": "Errori di trascrizione di Agent C nella sezione 8/10 del confronto v2.0; corretti dalla tabella consolidata costruita dalle 63 righe salvate; nessun conflitto fra le fonti salvate e la ricalcolatura precedente.",
     "stato_errore": "confermato", "verification_ids": ["SV-13"], "verification_limit": None},
]
new_evidences = [
    {"tipo": "Evidenza", "evidence_id": "SE-EV-07",
     "artifact_id": "outputs/b05_saved_comparisons_table.csv",
     "localizzazione": "63 rows",
     "contenuto": "every saved PASS/FAIL and test Brier with per-source columns (confirmatory_tests.csv vs metrics.csv) and recomputation cross-check",
     "direzione": "sostiene"},
]
new_impacts = [
    {"tipo": "Impatto", "impact_id": "S1-IMP-03", "finding_id": "SE-F-07",
     "categoria": "effetto sulla comunicazione",
     "descrizione": "v2.0 tables/narrative mis-stated several saved test cells; corrected in v3.0; the pre-specified H1 outcomes and all technical verification outcomes unchanged.",
     "quantificazione": "PASS totals corrected to workflow 6/7, 5/7, 3/7; A 4/7, 4/7, 0/7; B 1/7, 0/7, 0/7",
     "risultati_path": "methodological_comparison_v3.md section 8",
     "script_generatore": "scripts/b05_saved_comparisons_table.py"},
]
new_corrections = [
    {"tipo": "Correzione", "correction_id": "S1-COR-08", "finding_id": "SE-F-07",
     "azione": "reporting-only correction: v3.0 comparison section 8 rebuilt from the 63 saved rows; section 10 point 4 replaced; B Model 3 Brier corrected; conflicts documented (none between sources; conflicts were in C's narrative)",
     "stato": "applicata", "approvazione_umana": "researcher instruction 2026-11-28 (DEC-S1-005)",
     "nuovi_artefatti": "methodological_comparison_v3.md; audit_addendum_v3.md; outputs/b05_*"},
]

doc = dict(v2)
doc["versione_record"] = "3.0"
doc["data_audit"] = "2026-11-28"
doc["nota_versione"] = ("v3.0 reporting-only correction (DEC-S1-005): consolidated 63-row table from the saved "
                        "confirmatory files; v2 narrative pass-pattern errors corrected; 0 conflicts between saved "
                        "sources and the prior recomputation; no retraining, no bootstrap rerun, no prediction change")
doc["verifiche"] = v2["verifiche"] + new_verifications
doc["episodi"] = v2["episodi"] + new_episodes
doc["rilievi"] = v2["rilievi"] + new_findings
doc["evidenze"] = v2["evidenze"] + new_evidences
doc["impatto"] = v2["impatto"] + new_impacts
doc["correzioni"] = v2["correzioni"] + new_corrections
doc["claims_withdrawn"] = v2["claims_withdrawn"] + [
    "workflow -1.5% S&P-only vs expanding PASS (saved FAIL)",
    "workflow -3% 'no comparison passes' (saved: 3 passes)",
    "Agent A -2%/-1.5% S&P-only vs fixed/expanding PASS (saved FAIL)",
    "Agent B primary test Model 3 Brier '0.0299+' (saved 0.030499679270367466)",
]

# semantic validation
errors = []
ep_ids = {e["episode_id"] for e in doc["episodi"]}
f_ids = {f_["finding_id"] for f_ in doc["rilievi"]}
ev_ids = {e["evidence_id"] for e in doc["evidenze"]}
v_ids = {v["verification_id"] for v in doc["verifiche"]}
for f_ in doc["rilievi"]:
    if f_.get("episode_id") and f_["episode_id"] not in ep_ids:
        errors.append(f"finding {f_['finding_id']} episode unresolved")
    for v_ in f_.get("verification_ids", []):
        if v_ not in v_ids:
            errors.append(f"finding {f_['finding_id']} verification {v_} unresolved")
for ab in doc["attribuzioni_bias"]:
    if ab.get("episode_id") and ab["episode_id"] not in ep_ids:
        errors.append(f"{ab['attribution_id']} episode unresolved")
    for e in ab.get("evidence_ids", []):
        if e not in ev_ids:
            errors.append(f"{ab['attribution_id']} evidence {e} unresolved")
    for v_ in ab.get("verification_ids", []):
        if v_ not in v_ids:
            errors.append(f"{ab['attribution_id']} verification {v_} unresolved")
for v_ in doc["verifiche"]:
    if v_.get("finding_id") and v_["finding_id"] not in f_ids:
        errors.append(f"verification {v_['verification_id']} finding unresolved")
for imp in doc["impatto"]:
    if imp.get("finding_id") and imp["finding_id"] not in f_ids:
        errors.append(f"impact {imp['impact_id']} unresolved")
for c in doc["correzioni"]:
    if c.get("finding_id") and c["finding_id"] not in f_ids:
        errors.append(f"correction {c['correction_id']} unresolved")

out_path = os.path.join(AUD, "audit_records_addendum_v3.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(doc, f, indent=2, ensure_ascii=False)
print(json.dumps({"written": out_path, "reference_errors": errors,
                  "verifications": len(doc["verifiche"]),
                  "findings": len(doc["rilievi"]),
                  "corrections": len(doc["correzioni"])}, indent=2))
if errors:
    raise SystemExit(1)
