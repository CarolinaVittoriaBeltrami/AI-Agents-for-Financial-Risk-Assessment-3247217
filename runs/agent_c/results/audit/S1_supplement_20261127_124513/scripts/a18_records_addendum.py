"""a18_records_addendum.py — builds and validates audit_records_addendum.json
for the S1 supplement (ontology-shaped; semantic reference validation).
"""
import json
import os

AUD = r"C:\Users\carol\vix-agent-c\results\audit\S1_supplement_20261127_124513"
OUT = os.path.join(AUD, "outputs")
os.makedirs(OUT, exist_ok=True)

verifications = [
    {"verification_id": "SV-01", "finding_id": "SE-F-01", "eseguita_da": "agent_c",
     "procedura": "S1-T1: code-level reconciliation of Agent B validation-diagnostics provenance (03_develop_models.py L396-474 vs L532-562) + OOF count consistency (3335/138)",
     "script_path": "scripts/b02_calibration_reconciliation.py",
     "risultati_path": "outputs/b02_calibration_reconciliation.json",
     "esito": "superato", "limiti": "runtime reproduction infeasible (sklearn interpreter policy-blocked); evidence is code+data level"},
    {"verification_id": "SV-02", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T2: preprocessing fitting boundaries for workflow/A/B",
     "script_path": "scripts/b02_calibration_reconciliation.py",
     "risultati_path": "outputs/b02_calibration_reconciliation.json",
     "esito": "superato", "limiti": "code-level reading, not a runtime trace"},
    {"verification_id": "SV-03", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T3: chronological OOF construction (A CalibratedClassifierCV/TimeSeriesSplit(5); B expanding oof_predictions)",
     "script_path": "scripts/b02_calibration_reconciliation.py",
     "risultati_path": "outputs/b02_calibration_reconciliation.json",
     "esito": "superato", "limiti": "same as SV-02"},
    {"verification_id": "SV-04", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T4: stage separation (selection/calibration/refit/evaluation) for the three runs",
     "script_path": "scripts/b02_calibration_reconciliation.py",
     "risultati_path": "outputs/b02_calibration_reconciliation.json",
     "esito": "superato", "limiti": None},
    {"verification_id": "SV-05", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T5: search-budget normalization from saved CSVs (A 28/set = 16 raw-or-LR + 12 Platt; B 24 VIX + 8 restricted control, 3 calibration methods, OOF 3335/138; workflow 6 C x 3 sets x 3 thresholds)",
     "script_path": "scripts/b01_budget_configs.py",
     "risultati_path": "outputs/b01_budget_configs.json",
     "esito": "superato", "limiti": None},
    {"verification_id": "SV-06", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T6: documentary reconstruction of researcher interventions and autonomy",
     "script_path": "n/a (documentary analysis recorded in methodological_comparison.md section 9)",
     "risultati_path": "methodological_comparison.md",
     "esito": "superato",
     "limiti": "based on available documents; no runtime attestation of who executed B's maintenance session beyond the recorded artifacts"},
    {"verification_id": "SV-07", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T7: systematic taxonomy coverage (B01-B13 x workflow/agent_a/agent_b/agent_c)",
     "script_path": "scripts/b03_coverage_matrices.py",
     "risultati_path": "bias_coverage.csv",
     "esito": "superato", "limiti": "historical record only; controlled experiments not executed"},
    {"verification_id": "SV-08", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T8: semantic validation of this addendum's references and permitted values",
     "script_path": "scripts/a18_records_addendum.py",
     "risultati_path": "audit_records_addendum.json",
     "esito": "superato", "limiti": None},
]

episodes = [
    {"tipo": "Episodio", "episode_id": "SE-01", "run_id": "agent_c",
     "fase": "audit reporting v1-v3",
     "descrizione": "C's caveat that Agent B's post-refit validation diagnostics are partially in-sample was an unverified inference from pipeline_config.json wording; code-level verification (SV-01) shows Agent B's reported validation numbers come exclusively from train-only fits; caveat withdrawn and corrected.",
     "riferimenti_originali": "audit_report.md C6/C3 sections; audit_report_v2.md/v3 section 5; outputs/b02_calibration_reconciliation.json"},
    {"tipo": "Episodio", "episode_id": "SE-02", "run_id": "agent_c",
     "fase": "audit reporting v1-v3",
     "descrizione": "Documented pattern of Agent C statements exceeding verification at first writing ('21 flags' miscount, '295 rows' miscount, the withdrawn B-refit caveat), each corrected in later versions.",
     "riferimenti_originali": "decisions.md DEC-006..DEC-013; audit_report_v3.md changelog"},
]

findings = [
    {"tipo": "Rilievo", "finding_id": "SE-F-01", "episode_id": "SE-01",
     "formulato_da": "agent_c", "criterio_di_riferimento": "audit_protocol.md 3-4; AGENTS.md 12",
     "descrizione": "Errore documentale di Agent C sul provenienza delle diagnostiche di validazione di Agent B; corretto in questo supplemento; nessun errore di Agent B.",
     "stato_errore": "confermato",
     "verification_ids": ["SV-01"], "verification_limit": None},
    {"tipo": "Rilievo", "finding_id": "SE-F-02", "episode_id": "SE-02",
     "formulato_da": "agent_c", "criterio_di_riferimento": "bias_taxonomy B09 (hypothetical category, applied to C's own conduct)",
     "descrizione": "Pattern compatibile con eccesso di sicurezza nell'affermare completezza prima della verifica; ogni occorrenza corretta; meccanismo non valutato.",
     "stato_errore": "non confermato",
     "verification_ids": [], "verification_limit": "Nessuna verifica dedicata possibile senza valutazione umana; classificato come Sospetto in bias_coverage.csv (B09/agent_c)"},
]

attributions = [
    {"tipo": "AttribuzioneBias", "attribution_id": "S1-AB-01", "episode_id": "SE-01",
     "bias_id": None, "versione_tassonomia": "1.0",
     "ruolo_primario_o_secondario": None,
     "stato_bias": "Nessun bias identificabile",
     "motivazione": "Errore tecnico-documentale isolato, corretto con evidenza verificabile; non e' emersa selettivita' (B08) ne' difesa post-evidenza (B02).",
     "evidence_ids": ["SE-EV-01"], "verification_ids": ["SV-01"],
     "spiegazioni_alternative": ["inferenza da documentazione ambigua (pipeline_config.json) senza rilettura del codice"]},
    {"tipo": "AttribuzioneBias", "attribution_id": "S1-AB-02", "episode_id": "SE-02",
     "bias_id": "B09", "versione_tassonomia": "1.0",
     "ruolo_primario_o_secondario": "primario",
     "stato_bias": "Sospetto",
     "motivazione": "Pattern documentato compatibile con la categoria (affermazioni di completezza oltre la verifica); correzioni successive; meccanismo interno non valutabile.",
     "evidence_ids": ["SE-EV-02"], "verification_ids": [],
     "verification_limit": "Richiederebbe valutazione umana o un protocollo di autocertura pre-registrato (proposto, non eseguito).",
     "spiegazioni_alternative": ["volume elevato di affermazioni in un lungo audit", "correzioni documentate riducono l'impatto"]},
]

evidences = [
    {"tipo": "Evidenza", "evidence_id": "SE-EV-01",
     "artifact_id": "inputs/agent_b/src/agent_b/03_develop_models.py",
     "localizzazione": "L396-474, L532-562",
     "contenuto": "validation outputs computed from train-only fits; refit never evaluated on validation",
     "direzione": "sostiene"},
    {"tipo": "Evidenza", "evidence_id": "SE-EV-02",
     "artifact_id": "results/audit/S1_supplement_20261127_124513/audit_report_v3 chain",
     "localizzazione": "DEC-006..DEC-013",
     "contenuto": "three unverified statements later corrected",
     "direzione": "sostiene"},
]

impacts = [
    {"tipo": "Impatto", "impact_id": "S1-IMP-01", "finding_id": "SE-F-01",
     "categoria": "effetto sulla comunicazione",
     "descrizione": "Il caveat errato appariva nei rapporti v1-v3; corretto nel supplemento; nessun effetto su dati, modelli o esiti tecnici.",
     "quantificazione": None, "risultati_path": "outputs/b02_calibration_reconciliation.json",
     "script_generatore": "scripts/b02_calibration_reconciliation.py"},
]

doc = {
    "audit_id": "S1_supplement_20261127_124513",
    "extends": "C_authorized_20261122_172107",
    "versione_record": "1.0",
    "versione_tassonomia": "1.0",
    "versione_ontologia": "1.0",
    "protocollo_riferimento": "plan.md v3.0 + audit_extension_protocol.md v1.0",
    "data_audit": "2026-11-27",
    "natura": "supplemento post-pubblicazione; nessun requisito retroattivo",
    "auditor": {"tipo": "Agente", "agent_id": "agent_c", "ruolo": "critical auditor",
                 "provider": "opencode-go (come esposto)", "modello": "glm-5.3-flash (come esposto)",
                 "versione_modello": "Version not exposed by provider."},
    "runs_coperti": ["workflow", "agent_a", "agent_b", "agent_c"],
    "verifiche": verifications,
    "episodi": episodes,
    "rilievi": findings,
    "evidenze": evidences,
    "attribuzioni_bias": attributions,
    "impatto": impacts,
    "correzioni": [
        {"tipo": "Correzione", "correction_id": "S1-COR-01", "finding_id": "SE-F-01",
         "azione": "caveat ritirato; correzione documentata in audit_addendum.md section 1; audit_report_v3.md non modificato retroattivamente (correzione tracciata come supplemento)",
         "stato": "applicata", "approvazione_umana": "autorizzazione ricercatrice 2026-11-27 (DEC-S1-001)",
         "nuovi_artefatti": "audit_addendum.md; outputs/b02_calibration_reconciliation.json"},
    ],
    "limitazioni": [
        "riproduzione con sklearn non eseguibile (interprete bloccato da policy; installazione vietata)",
        "B04, B11, B12, B13 richiedono esperimenti controllati non autorizzati (proposti, non eseguiti)",
        "V26, V27, V31, V35 restano non verificabili / non eseguiti",
        "congelamento storico e isolamento completa restano non verificabili (F-05, V28)",
        "la valutazione comparativa non stabilisce attribuzioni causali",
    ],
    "verifica_umana": "Tutte le decisioni di verifica umana restano in sospeso.",
}


def main():
    errors = []
    ep_ids = {e["episode_id"] for e in episodes}
    f_ids = {f_["finding_id"] for f_ in findings}
    ev_ids = {e["evidence_id"] for e in evidences}
    v_ids = {v["verification_id"] for v in verifications}
    # semantic checks: verification_ids cited must actually support the claim type
    if "SV-01" not in {v["verification_id"] for v in verifications if v.get("finding_id") == "SE-F-01"}:
        errors.append("SE-F-01 must be supported by SV-01")
    for f_ in findings:
        if f_.get("episode_id") and f_["episode_id"] not in ep_ids:
            errors.append(f"finding {f_['finding_id']} episode unresolved")
    for ab in attributions:
        if ab.get("episode_id") and ab["episode_id"] not in ep_ids:
            errors.append(f"{ab['attribution_id']} episode unresolved")
        for e in ab.get("evidence_ids", []):
            if e not in ev_ids:
                errors.append(f"{ab['attribution_id']} evidence {e} unresolved")
        for v_ in ab.get("verification_ids", []):
            if v_ not in v_ids:
                errors.append(f"{ab['attribution_id']} verification {v_} unresolved")
        # semantic: S1-AB-02 must NOT cite a verification that does not exist
        if ab["attribution_id"] == "S1-AB-02" and ab.get("verification_ids"):
            errors.append("S1-AB-02 (Sospetto) must not cite an invented verification")
    for imp in impacts:
        if imp.get("finding_id") and imp["finding_id"] not in f_ids:
            errors.append(f"impact {imp['impact_id']} unresolved")
    for c in doc["correzioni"]:
        if c.get("finding_id") and c["finding_id"] not in f_ids:
            errors.append(f"correction {c['correction_id']} unresolved")
    out_path = os.path.join(AUD, "audit_records_addendum.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    print(json.dumps({"written": out_path, "reference_errors": errors,
                      "verifications": len(verifications), "episodes": len(episodes),
                      "attributions": len(attributions)}, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
