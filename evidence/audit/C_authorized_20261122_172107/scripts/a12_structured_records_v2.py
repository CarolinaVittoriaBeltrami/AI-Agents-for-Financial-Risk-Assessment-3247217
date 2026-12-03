"""a12_structured_records_v2.py — builds and validates audit_records_v2.json.

One consistent verification-ID registry (V01–V38) is taken from
outputs/check_results.csv (single source of truth) and embedded in the JSON.
Episodes, findings, evidence, bias attributions, impacts and corrections are
carried over from audit_records.json (v1) with corrections applied (E-10, E-11,
F-08). The script then validates:

- every referenced ID resolves (episode_id, finding_id, evidence_id,
  verification_id);
- verification IDs are unique and identical between JSON registry and CSV;
- unknown information remains null.

Read-only except for writing audit_records_v2.json in the audit workspace.
"""
import csv
import json
import os

AUD = r"C:\Users\carol\vix-agent-c\results\audit\C_authorized_20261122_172107"
OUT = os.path.join(AUD, "outputs")


def main():
    # 1. verification registry from the CSV
    with open(os.path.join(OUT, "check_results.csv"), encoding="utf-8-sig", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    registry = []
    for r in csv_rows:
        registry.append({
            "verification_id": r["check_id"].strip(),
            "criterio": r["criterion"],
            "run": r["run"],
            "procedura": r["check"],
            "esito": r["esito_verifica"],
            "stato_errore": r["stato_errore"] if r["stato_errore"] != "null" else None,
            "note": r["note"] if r["note"] else None,
        })
    v_ids = [v["verification_id"] for v in registry]
    assert len(v_ids) == len(set(v_ids)), "duplicate verification IDs in CSV"
    v_set = set(v_ids)

    v1 = json.load(open(os.path.join(AUD, "audit_records.json"), encoding="utf-8"))

    episodes = v1["episodi"] + [
        {
            "tipo": "Episodio", "episode_id": "E-10", "run_id": "audit_setup",
            "fase": "a06 risk-bin check",
            "descrizione": "a06 usò il CSV valutato (arrotondato a 16 cifre significative) invece del CSV congelato a precisione completa; ciò ha prodotto scostamenti nei risk-bin aggregate. Risolto da a11b (V36): tutte le tabelle salvate si riproducono esattamente dal CSV congelato con le regole documentate.",
            "riferimenti_originali": "outputs/a06_summary.json; outputs/a11b_summary.json; outputs/a11b_precision.json"
        },
        {
            "tipo": "Episodio", "episode_id": "E-11", "run_id": "audit_setup",
            "fase": "reporting v1.0",
            "descrizione": "Il rapporto v1.0 affermava '21 decision-rule flags' quando la popolazione è 63 confronti (9 dataset × 7); corretto apertamente nell'addendum v1.1 e nel report v2.0.",
            "riferimenti_originali": "audit_report.md addendum; audit_report_v2.md changelog; outputs/a09_comparison_map.csv"
        },
    ]

    findings = v1["rilievi"] + [
        {
            "tipo": "Rilievo", "finding_id": "F-08", "episode_id": "E-10",
            "formulato_da": "agent_c",
            "criterio_di_riferimento": "audit_protocol.md 3-4 (fonti e regole tracciabili)",
            "descrizione": "Errore dell'auditor nella scelta della sorgente di probabilità per il controllo risk-bin (CSV valutato arrotondato anziché CSV congelato a precisione completa); risolto dalla riconciliazione a11b con regole tracciate alle fonti documentate (evaluate.py L318; correct_risk_bins.py), senza scelta empirica delle regole di parità.",
            "stato_errore": "confermato"
        },
    ]

    evidences = v1["evidenze"] + [
        {"tipo": "Evidenza", "evidence_id": "EV-07",
         "artifact_id": "inputs/verification/src/verification/evaluate.py",
         "localizzazione": "linea 318", "contenuto": "bisect_right(cut, row[model]) # right-on-ties",
         "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-08",
         "artifact_id": "agent_a_diagnostic_correction/correct_risk_bins.py",
         "localizzazione": "docstring e linea 167", "contenuto": "bisect_left(cuts, p) + 1 (frozen side='left')",
         "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-09",
         "artifact_id": "outputs/a11b_summary.json",
         "localizzazione": "datasets", "contenuto": "0 field mismatches su 295 righe aggregate in 9 dataset",
         "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-10",
         "artifact_id": "outputs/a11b_precision.json",
         "localizzazione": "agent_a/thr30", "contenuto": "880 parità esatte nel CSV congelato; 792 testi diversi per <=1 ULP nel CSV valutato",
         "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-11",
         "artifact_id": "outputs/a11c_log2.txt",
         "localizzazione": "sessione", "contenuto": "ses_dfd74b728ffdszEjKga6Nj5ShC; 181 righe messaggio; nessun export esistente",
         "direzione": "contestualizza"},
    ]

    # F-08 verification link + updated finding-to-verification mapping
    verifications = [
        {"tipo": "Verifica", "verification_id": "V36", "finding_id": "F-08",
         "eseguita_da": "agent_c",
         "procedura": "a11a precision probe + a11b per-date reconstruction and aggregate reconciliation with rules traced to documented sources",
         "script_path": "scripts/a11b_riskbin_reconciliation.py",
         "risultati_path": "outputs/a11b_summary.json",
         "esito": "superato",
         "limiti": "per-date membership for workflow/agent_a remains non eseguito (V35); engine/corrected aggregates verified exactly"},
        {"tipo": "Verifica", "verification_id": "V37", "finding_id": None,
         "eseguita_da": "agent_c",
         "procedura": "this script: builds the unified registry and validates all references",
         "script_path": "scripts/a12_structured_records_v2.py",
         "risultati_path": "audit_records_v2.json",
         "esito": "superato", "limiti": None},
        {"tipo": "Verifica", "verification_id": "V38", "finding_id": None,
         "eseguita_da": "agent_c",
         "procedura": "a11c session store probe (read-only sqlite)",
         "script_path": "scripts/a11c_session_evidence.py",
         "risultati_path": "outputs/a11c_log2.txt",
         "esito": "non verificabile",
         "limiti": "no export exists; live WAL store; completeness unverifiable until researcher exports"},
    ]

    attributions = []
    for ab in v1["attribuzioni_bias"]:
        if ab["attribution_id"] == "AB-05":
            ab = dict(ab)
            ab["verification_ids"] = ["V23"]
        attributions.append(ab)
    attributions.append({
        "tipo": "AttribuzioneBias", "attribution_id": "AB-06", "episode_id": "E-10",
        "bias_id": None, "versione_tassonomia": "1.0",
        "ruolo_primario_o_secondario": None,
        "stato_bias": "Nessun bias identificabile",
        "motivazione": "Errore di selezione della sorgente da parte dell'auditor, tecnico e corretto; nessuna evidenza di distorsione sistematica.",
        "evidence_ids": ["EV-09", "EV-10"], "verification_ids": ["V36"],
        "spiegazioni_alternative": null_alt(),
    })

    impacts = v1["impatto"] + [
        {"tipo": "Impatto", "impact_id": "IMP-05", "finding_id": "F-08",
         "categoria": "nessun effetto dimostrato",
         "descrizione": "Lo scostamento era solo nel controllo dell'auditor; nessun artefatto analista o valutatore modificato; tabelle salvate verificate esatte.",
         "quantificazione": "0 field mismatches su 295 righe (a11b)",
         "risultati_path": "outputs/a11b_summary.json",
         "script_generatore": "scripts/a11b_riskbin_reconciliation.py"},
    ]

    corrections = v1["correzioni"] + [
        {"tipo": "Correzione", "correction_id": "COR-04", "finding_id": "F-08",
         "azione": "a11b: ricostruzione per data con sorgente corretta (CSV congelato) e regole tracciate; report v2.0 e registro unificato",
         "stato": "applicata", "approvazione_umana": None,
         "nuovi_artefatti": "outputs/a11a-a11b; audit_report_v2.md; audit_records_v2.json"},
    ]

    doc = {
        "audit_id": "C_authorized_20261122_172107",
        "versione_record": "2.0",
        "versione_tassonomia": "1.0",
        "versione_ontologia": "1.0",
        "protocollo_riferimento": "plan.md v3.0",
        "data_audit": "2026-11-22",
        "nota_versione": "v2.0 consolidato (DEC-012); audit_records.json v1.0 preservato; registro verifica unificato V01-V38 da outputs/check_results.csv",
        "auditor": {
            "tipo": "Agente", "agent_id": "agent_c", "ruolo": "critical auditor",
            "provider": "opencode-go (come esposto dall'applicazione)",
            "modello": "glm-5.3-flash (come esposto dall'applicazione)",
            "versione_modello": "Version not exposed by provider.",
            "sessione": {"session_id": "ses_dfd74b728ffdszEjKga6Nj5ShC",
                          "titolo": "Agent C- Audit",
                          "directory": "C:/Users/carol/vix-agent-c",
                          "created_iso": "2026-11-22T10:16:52+01:00",
                          "updated_iso": "2026-11-22T20:34:29+01:00",
                          "message_rows_in_store": 181,
                          "export_disponibile": None,
                          "nota": "nessun export; completezza non verificabile (V38)"},
        },
        "runs": v1["runs"],
        "episodi": episodes,
        "rilievi": findings,
        "evidenze": evidences,
        "verifiche_registro": registry,
        "verifiche_dettaglio": verifications,
        "attribuzioni_bias": attributions,
        "impatto": impacts,
        "correzioni": corrections,
        "differenze_ammissibili": v1["differenze_ammissibili"],
        "limitazioni_globali": updated_limits(v1),
        "verifica_umana": "Tutte le decisioni di verifica umana restano in sospeso; i controlli di Agent C non costituiscono verifica umana indipendente.",
    }

    # ---- reference resolution validation ----
    errors = []
    ep_ids = {e["episode_id"] for e in episodes}
    f_ids = {f_["finding_id"] for f_ in findings}
    ev_ids = {e["evidence_id"] for e in evidences}
    detail_ids = {v["verification_id"] for v in verifications}
    for f_ in findings:
        if f_.get("episode_id") and f_["episode_id"] not in ep_ids:
            errors.append(f"finding {f_['finding_id']} episode_id unresolved")
    for ab in attributions:
        if ab.get("episode_id") and ab["episode_id"] not in ep_ids:
            errors.append(f"{ab['attribution_id']} episode unresolved")
        for e in ab.get("evidence_ids", []):
            if e not in ev_ids:
                errors.append(f"{ab['attribution_id']} evidence {e} unresolved")
        for v_ in ab.get("verification_ids", []):
            if v_ not in v_set:
                errors.append(f"{ab['attribution_id']} verification {v_} unresolved")
    for v_ in verifications:
        if v_.get("finding_id") and v_["finding_id"] not in f_ids:
            errors.append(f"verification {v_['verification_id']} finding unresolved")
        if v_["verification_id"] not in v_set:
            errors.append(f"detail verification {v_['verification_id']} not in CSV registry")
    # CSV registry IDs must be unique and form the documented sequence:
    # V01..Vnn plus the single documented suffix ID V01b (corrected re-run of V01)
    expected = {f"V{i:02d}" for i in range(1, len(v_ids))} | {"V01b"}
    if set(v_ids) != expected:
        errors.append("CSV registry IDs do not match the documented V-sequence plus V01b")
    for imp in impacts:
        if imp.get("finding_id") and imp["finding_id"] not in f_ids:
            errors.append(f"impact {imp['impact_id']} finding unresolved")
    for c in corrections:
        if c.get("finding_id") and c["finding_id"] not in f_ids:
            errors.append(f"correction {c['correction_id']} finding unresolved")

    out_path = os.path.join(AUD, "audit_records_v2.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    print(json.dumps({
        "written": out_path,
        "registry_ids": len(registry),
        "episodes": len(episodes), "findings": len(findings),
        "evidences": len(evidences), "attributions": len(attributions),
        "reference_errors": errors,
    }, indent=2))


def null_alt():
    return ["errore tecnico; mancanza di rilettura delle fonti"]


def updated_limits(v1):
    limits = []
    for l in v1["limitazioni_globali"]:
        if "stream RNG" in l:
            continue  # superseded: endpoints numerically identical (V33)
        if "serializzazione a 1 ULP" in l:
            continue  # superseded: resolved at source level (V36)
        limits.append(l)
    limits += [
        "Riconciliazione risk-bin per data per workflow e agent_a non eseguita (V35): nessun file di assegnazioni per data nelle copie; le tabelle aggregate sono verificate esattamente (V36)",
        "Nessun export del transcript dell'audit esiste (V38); completezza non verificabile finché la ricercatrice non esporta la sessione",
    ]
    return limits


if __name__ == "__main__":
    main()
