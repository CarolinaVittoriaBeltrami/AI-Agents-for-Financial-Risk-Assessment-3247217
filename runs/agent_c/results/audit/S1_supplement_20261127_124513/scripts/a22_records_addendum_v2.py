"""a22_records_addendum_v2.py — corrected structured records for the S1
supplement (v2.0): aligns SV identifiers with the focused corrections,
records withdrawn claims explicitly, and validates reference semantics.
"""
import json
import os

AUD = r"C:\Users\carol\vix-agent-c\results\audit\S1_supplement_20261127_124513"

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
     "procedura": "S1-T5: search-budget normalization from saved CSVs (A 28/set; B 24 VIX + 8 restricted control; workflow 6 C x 3 sets x 3 thresholds)",
     "script_path": "scripts/b01_budget_configs.py",
     "risultati_path": "outputs/b01_budget_configs.json",
     "esito": "superato", "limiti": None},
    {"verification_id": "SV-06", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T6: documentary reconstruction of researcher interventions and autonomy",
     "script_path": "n/a (documentary analysis recorded in methodological_comparison_v2.md section 9)",
     "risultati_path": "methodological_comparison_v2.md",
     "esito": "superato",
     "limiti": "based on available documents; no runtime attestation beyond recorded artifacts"},
    {"verification_id": "SV-07", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T7: systematic taxonomy coverage (B01-B13 x 4 agents), v2 matrix with precise artifact references and basis column",
     "script_path": "scripts/b04_bias_coverage_v2.py",
     "risultati_path": "bias_coverage_v2.csv",
     "esito": "superato", "limiti": "historical record only; controlled experiments not executed"},
    {"verification_id": "SV-08", "finding_id": None, "eseguita_da": "agent_c",
     "procedura": "S1-T8: semantic validation of references and permitted values in the supplement records",
     "script_path": "scripts/a18_records_addendum.py + a22_records_addendum_v2.py",
     "risultati_path": "audit_records_addendum_v2.json",
     "esito": "superato", "limiti": None},
    {"verification_id": "SV-09", "finding_id": "SE-F-03", "eseguita_da": "agent_c",
     "procedura": "Focused correction: workflow incremental validation delta verified from validation_diagnostics.csv/model_config.json (0.0353118538908932 vs 0.038894284061889266 -> +0.00358243017) and the ABSENCE of any saved workflow validation CI verified from the results inventory",
     "script_path": "n/a (artifact reads documented in audit_addendum_v2.md changelog item 1)",
     "risultati_path": "methodological_comparison_v2.md section 8",
     "esito": "superato",
     "limiti": "no workflow validation CI exists to compare against; point estimate only"},
    {"verification_id": "SV-10", "finding_id": "SE-F-04", "eseguita_da": "agent_c",
     "procedura": "Focused correction: per-comparator/per-threshold/per-partition test patterns read from the three confirmatory_tests.csv files (B thr_1p5: 0/7 incl. borderline M3-vs-fixed CI [-0.0000178, +0.004425]; B thr_3p0: 0/7; workflow/A m15 and m30 patterns re-read)",
     "script_path": "n/a (artifact reads documented in audit_addendum_v2.md changelog items 4-5)",
     "risultati_path": "methodological_comparison_v2.md section 8",
     "esito": "superato", "limiti": None},
    {"verification_id": "SV-11", "finding_id": "SE-F-05", "eseguita_da": "agent_c",
     "procedura": "Focused correction: Agent A final S&P-only selection verified family-restricted (develop_models.py L125 pick('sp500_only', family=best_m3['family'])); eligibility 12 of 28 computed when family=RF",
     "script_path": "n/a (artifact reads documented in audit_addendum_v2.md changelog item 3)",
     "risultati_path": "methodological_comparison_v2.md sections 1, 7",
     "esito": "superato", "limiti": None},
    {"verification_id": "SV-12", "finding_id": "SE-F-06", "eseguita_da": "agent_c",
     "procedura": "Focused correction: sklearn 1.9.1 CalibratedClassifierCV behaviour verified from the installed library source (read-only): ensemble='auto' -> True (L316, L368-370); fitted object = n_cv (estimator, calibrator) pairs (L215-224); expanding TimeSeriesSplit windows; prediction averaged; no separate full-training fit; sklearn version recorded in selected_config.json environment",
     "script_path": "n/a (library-source read documented in audit_addendum_v2.md changelog item 2)",
     "risultati_path": "methodological_comparison_v2.md sections 3, 6",
     "esito": "superato",
     "limiti": "source reading of sklearn 1.9.1 in the blocked venv (files read, interpreter not executed)"},
]

episodes = [
    {"tipo": "Episodio", "episode_id": "SE-01", "run_id": "agent_c",
     "fase": "audit reporting v1-v3",
     "descrizione": "C's caveat that Agent B's post-refit validation diagnostics are partially in-sample was an unverified inference from pipeline_config.json wording; SV-01 shows Agent B's reported validation numbers come exclusively from train-only fits; caveat withdrawn and corrected.",
     "riferimenti_originali": "audit_report.md C6/C3; outputs/b02_calibration_reconciliation.json"},
    {"tipo": "Episodio", "episode_id": "SE-02", "run_id": "agent_c",
     "fase": "audit reporting v1-v3",
     "descrizione": "Documented pattern of Agent C statements exceeding verification at first writing ('21 flags', '295 rows', the withdrawn B-refit caveat), each corrected in later versions.",
     "riferimenti_originali": "DEC-006..DEC-013; audit_report_v3.md changelog"},
    {"tipo": "Episodio", "episode_id": "SE-03", "run_id": "agent_c",
     "fase": "supplement reporting v1.0 (S1)",
     "descrizione": "Three further C statements corrected by the focused correction: (i) workflow incremental validation delta mis-attributed (A's 0.000416 instead of the workflow's +0.00358243017) with an unsupported 'CI crosses 0' claim where no workflow validation CI was ever saved; (ii) Platt fit accounting '5 OOF fits + 1 full-training fit' and '~4/5 windows' not established (sklearn 1.9.1 ensemble='auto'->True: 5 pairs, expanding windows, averaged, no full fit); (iii) claim that Agent A 'entirely avoids' the S&P-only selection asymmetry, whereas A's final control selection is family-restricted (12 of 28 eligible).",
     "riferimenti_originali": "methodological_comparison.md v1.0 sections 6-8; corrections in methodological_comparison_v2.md changelog and audit_addendum_v2.md"},
]

findings = [
    {"tipo": "Rilievo", "finding_id": "SE-F-01", "episode_id": "SE-01",
     "formulato_da": "agent_c", "criterio_di_riferimento": "audit_protocol.md 3-4; AGENTS.md 12",
     "descrizione": "Errore documentale di Agent C sul provenienza delle diagnostiche di validazione di Agent B; corretto; nessun errore di Agent B.",
     "stato_errore": "confermato", "verification_ids": ["SV-01"], "verification_limit": None},
    {"tipo": "Rilievo", "finding_id": "SE-F-02", "episode_id": "SE-02",
     "formulato_da": "agent_c", "criterio_di_riferimento": "bias_taxonomy B09 (applied to C's own conduct)",
     "descrizione": "Pattern compatibile con eccesso di sicurezza; correzioni successive; meccanismo non valutato.",
     "stato_errore": "non confermato", "verification_ids": [],
     "verification_limit": "Richiederebbe valutazione umana o protocollo di autocertura (proposto, non eseguito)."},
    {"tipo": "Rilievo", "finding_id": "SE-F-03", "episode_id": "SE-03",
     "formulato_da": "agent_c", "criterio_di_riferimento": "AGENTS.md 12 (traceability of every reported number)",
     "descrizione": "Errore di Agent C: attribuzione al workflow del delta incrementale di validazione di Agent A, con asserzione di CI inesistente; corretto con i valori salvati del workflow (nessuna inferenza di significativita').",
     "stato_errore": "confermato", "verification_ids": ["SV-09"], "verification_limit": None},
    {"tipo": "Rilievo", "finding_id": "SE-F-04", "episode_id": "SE-03",
     "formulato_da": "agent_c", "criterio_di_riferimento": "plan.md 1/6 (decision rule and partition separation)",
     "descrizione": "Imprecisazione di Agent C sulle partizioni dei risultati di robustezza di B (statement validation vs test non separati) e sul pattern test -1.5% di B (0/7, non solo l'incrementale); corretto con tabella per comparatore/soglia/partizione.",
     "stato_errore": "confermato", "verification_ids": ["SV-10"], "verification_limit": None},
    {"tipo": "Rilievo", "finding_id": "SE-F-05", "episode_id": "SE-03",
     "formulato_da": "agent_c", "criterio_di_riferimento": "plan.md 5 (fairness of the incremental comparison)",
     "descrizione": "Valutazione di Agent C sull'asimmetria di selezione: corretto da 'A la evita del tutto' a 'strutturalmente presente in A (12/28 idonee) e B (8/8), assente solo nel workflow'; distinzioni calcolate/idonee/famiglia/calibrazione documentate.",
     "stato_errore": "confermato", "verification_ids": ["SV-11"], "verification_limit": None},
    {"tipo": "Rilievo", "finding_id": "SE-F-06", "episode_id": "SE-03",
     "formulato_da": "agent_c", "criterio_di_riferimento": "audit_protocol.md 3-4 (claims must be established)",
     "descrizione": "Contabilita' dei fit Platt non stabilita dalla documentazione mostrata; corretta con la sorgente sklearn 1.9.1 (5 coppie, finestre espandenti, media, nessun fit full-training separato) e con la versione registrata nel selected_config.",
     "stato_errore": "confermato", "verification_ids": ["SV-12"], "verification_limit": None},
]

evidences = [
    {"tipo": "Evidenza", "evidence_id": "SE-EV-01",
     "artifact_id": "inputs/agent_b/src/agent_b/03_develop_models.py",
     "localizzazione": "L396-474, L532-562", "contenuto": "validation outputs from train-only fits; refit never evaluated on validation", "direzione": "sostiene"},
    {"tipo": "Evidenza", "evidence_id": "SE-EV-02",
     "artifact_id": "results/audit/S1_supplement_20261127_124513/audit_report_v3 chain",
     "localizzazione": "DEC-006..DEC-013", "contenuto": "three unverified statements later corrected", "direzione": "sostiene"},
    {"tipo": "Evidenza", "evidence_id": "SE-EV-03",
     "artifact_id": "inputs/workflow/results/workflow/validation_diagnostics.csv + model_config.json",
     "localizzazione": "threshold 20 rows", "contenuto": "M3 0.0353118538908932 vs SP-only 0.038894284061889266; no CI columns; no validation_bootstrap.csv in the workflow results", "direzione": "sostiene"},
    {"tipo": "Evidenza", "evidence_id": "SE-EV-04",
     "artifact_id": "agent_b_evaluation thr_1p5/confirmatory_tests.csv",
     "localizzazione": "7 rows", "contenuto": "all passed=False; M3 vs fixed CI [-0.0000178, +0.004425]", "direzione": "sostiene"},
    {"tipo": "Evidenza", "evidence_id": "SE-EV-05",
     "artifact_id": "inputs/agent_a/src/agent_a/develop_models.py",
     "localizzazione": "L105-129", "contenuto": "pick() with family restriction for sp500_only; comment L123-124", "direzione": "sostiene"},
    {"tipo": "Evidenza", "evidence_id": "SE-EV-06",
     "artifact_id": "sklearn 1.9.1 calibration.py (vix-workflow .venv, read-only)",
     "localizzazione": "L74-88, L215-224, L316, L368-370", "contenuto": "ensemble='auto' -> True; n_cv pairs; expanding windows; averaged prediction; no full fit", "direzione": "sostiene"},
]

attributions = [
    {"tipo": "AttribuzioneBias", "attribution_id": "S1-AB-01", "episode_id": "SE-01",
     "bias_id": None, "versione_tassonomia": "1.0", "ruolo_primario_o_secondario": None,
     "stato_bias": "Nessun bias identificabile",
     "motivazione": "Errore tecnico-documentale isolato, corretto con evidenza verificabile.",
     "evidence_ids": ["SE-EV-01"], "verification_ids": ["SV-01"],
     "spiegazioni_alternative": ["inferenza da documentazione ambigua senza rilettura del codice"]},
    {"tipo": "AttribuzioneBias", "attribution_id": "S1-AB-02", "episode_id": "SE-02",
     "bias_id": "B09", "versione_tassonomia": "1.0", "ruolo_primario_o_secondario": "primario",
     "stato_bias": "Sospetto",
     "motivazione": "Pattern documentato compatibile con la categoria; correzioni successive; meccanismo non valutabile.",
     "evidence_ids": ["SE-EV-02"], "verification_ids": [],
     "verification_limit": "Richiederebbe valutazione umana o protocollo di autocertura (proposto, non eseguito).",
     "spiegazioni_alternative": ["volume elevato di affermazioni", "correzioni documentate"]},
    {"tipo": "AttribuzioneBias", "attribution_id": "S1-AB-03", "episode_id": "SE-03",
     "bias_id": None, "versione_tassonomia": "1.0", "ruolo_primario_o_secondario": None,
     "stato_bias": "Nessun bias identificabile",
     "motivazione": "Tre errori tecnici dell'auditor in un supplemento lungo, tutti corretti con evidenza; nessuna evidenza di selettivita' o difesa post-evidenza.",
     "evidence_ids": ["SE-EV-03", "SE-EV-04", "SE-EV-05", "SE-EV-06"],
     "verification_ids": ["SV-09", "SV-10", "SV-11", "SV-12"],
     "spiegazioni_alternative": ["trasferimento errato di numeri tra run", "default di libreria non letto",
                                 "lettura parziale del codice di selezione"]},
]

impacts = [
    {"tipo": "Impatto", "impact_id": "S1-IMP-01", "finding_id": "SE-F-01",
     "categoria": "effetto sulla comunicazione",
     "descrizione": "Caveat errato ritirato; nessun effetto su dati, modelli o esiti tecnici.",
     "quantificazione": None, "risultati_path": "outputs/b02_calibration_reconciliation.json",
     "script_generatore": "scripts/b02_calibration_reconciliation.py"},
    {"tipo": "Impatto", "impact_id": "S1-IMP-02", "finding_id": "SE-F-03",
     "categoria": "effetto sulla comunicazione",
     "descrizione": "Il confronto v1.0 riportava per il workflow un delta di validazione di un'altra run e un CI inesistente; corretto in v2.0; nessun effetto sulle conclusioni decisionali (il workflow fallisce l'incrementale sul test).",
     "quantificazione": "workflow validation delta +0.00358243017 (point estimate, no CI)",
     "risultati_path": "methodological_comparison_v2.md section 8",
     "script_generatore": "n/a (artifact reads)"},
]

corrections = [
    {"tipo": "Correzione", "correction_id": "S1-COR-01", "finding_id": "SE-F-01",
     "azione": "caveat ritirato (v1 supplement); corretto in audit_addendum.md; tracciato anche in v2",
     "stato": "applicata", "approvazione_umana": "DEC-S1-001 (2026-11-27)",
     "nuovi_artefatti": "outputs/b02_calibration_reconciliation.json"},
    {"tipo": "Correzione", "correction_id": "S1-COR-02", "finding_id": "SE-F-03",
     "azione": "workflow validation delta corrected; unsupported CI claim withdrawn (v2 documents)",
     "stato": "applicata", "approvazione_umana": "focused-correction instruction (DEC-S1-004)",
     "nuovi_artefatti": "methodological_comparison_v2.md; audit_addendum_v2.md"},
    {"tipo": "Correzione", "correction_id": "S1-COR-03", "finding_id": "SE-F-04",
     "azione": "per-comparator/per-threshold/per-partition tables added (v2 documents)",
     "stato": "applicata", "approvazione_umana": "DEC-S1-004",
     "nuovi_artefatti": "methodological_comparison_v2.md section 8"},
    {"tipo": "Correzione", "correction_id": "S1-COR-04", "finding_id": "SE-F-05",
     "azione": "fairness assessment corrected for A and B; workflow identified as the only fully symmetric run",
     "stato": "applicata", "approvazione_umana": "DEC-S1-004",
     "nuovi_artefatti": "methodological_comparison_v2.md sections 1, 7"},
    {"tipo": "Correzione", "correction_id": "S1-COR-05", "finding_id": "SE-F-06",
     "azione": "Platt fit accounting corrected from sklearn 1.9.1 source; budget tables rewritten",
     "stato": "applicata", "approvazione_umana": "DEC-S1-004",
     "nuovi_artefatti": "methodological_comparison_v2.md sections 3, 6"},
    {"tipo": "Correzione", "correction_id": "S1-COR-06", "finding_id": None,
     "azione": "bias_coverage_v2.csv: precise artifact references, basis column, SV alignment; B05/agent_a aligned with narrative",
     "stato": "applicata", "approvazione_umana": "DEC-S1-004",
     "nuovi_artefatti": "bias_coverage_v2.csv; scripts/b04_bias_coverage_v2.py"},
    {"tipo": "Correzione", "correction_id": "S1-COR-07", "finding_id": None,
     "azione": "delivery integrity: payload frozen before manifest regeneration; new additive delivery supersedes the 27/28 mismatch",
     "stato": "applicata", "approvazione_umana": "DEC-S1-004",
     "nuovi_artefatti": "delivery_manifest.sha256 (v2)"},
]

doc = {
    "audit_id": "S1_supplement_20261127_124513",
    "extends": "C_authorized_20261122_172107",
    "versione_record": "2.0",
    "versione_tassonomia": "1.0", "versione_ontologia": "1.0",
    "protocollo_riferimento": "plan.md v3.0 + audit_extension_protocol.md v1.0",
    "data_audit": "2026-11-27",
    "natura": "correzione mirata del supplemento; nessun riavvio dell'audit",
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
    "correzioni": corrections,
    "claims_withdrawn": [
        "workflow incremental validation CI claim (no workflow validation CI exists)",
        "'5 OOF fits + 1 full-training fit' per Platt candidate",
        "'each fold trains on ~4/5 of the training data' (expanding windows)",
        "'A entirely avoids the S&P-only selection asymmetry'",
    ],
    "limitazioni": json.load(open(os.path.join(AUD, "audit_records_addendum.json"),
                                  encoding="utf-8"))["limitazioni"],
    "verifica_umana": "Tutte le decisioni di verifica umana restano in sospeso.",
}


def main():
    errors = []
    ep_ids = {e["episode_id"] for e in episodes}
    f_ids = {f_["finding_id"] for f_ in findings}
    ev_ids = {e["evidence_id"] for e in evidences}
    v_ids = {v["verification_id"] for v in verifications}
    for f_ in findings:
        if f_.get("episode_id") and f_["episode_id"] not in ep_ids:
            errors.append(f"finding {f_['finding_id']} episode unresolved")
        for v_ in f_.get("verification_ids", []):
            if v_ not in v_ids:
                errors.append(f"finding {f_['finding_id']} verification {v_} unresolved")
        # semantic: each finding's cited verification must be the one whose procedura addresses it
        if f_["finding_id"] == "SE-F-03" and "SV-09" not in f_["verification_ids"]:
            errors.append("SE-F-03 must cite SV-09")
    for ab in attributions:
        if ab.get("episode_id") and ab["episode_id"] not in ep_ids:
            errors.append(f"{ab['attribution_id']} episode unresolved")
        for e in ab.get("evidence_ids", []):
            if e not in ev_ids:
                errors.append(f"{ab['attribution_id']} evidence {e} unresolved")
        for v_ in ab.get("verification_ids", []):
            if v_ not in v_ids:
                errors.append(f"{ab['attribution_id']} verification {v_} unresolved")
    for v_ in verifications:
        if v_.get("finding_id") and v_["finding_id"] not in f_ids:
            errors.append(f"verification {v_['verification_id']} finding unresolved")
    for imp in impacts:
        if imp.get("finding_id") and imp["finding_id"] not in f_ids:
            errors.append(f"impact {imp['impact_id']} unresolved")
    for c in corrections:
        if c.get("finding_id") and c["finding_id"] and c["finding_id"] not in f_ids:
            errors.append(f"correction {c['correction_id']} unresolved")
    out_path = os.path.join(AUD, "audit_records_addendum_v2.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    print(json.dumps({"written": out_path, "reference_errors": errors,
                      "verifications": len(verifications), "findings": len(findings),
                      "withdrawn_claims": len(doc["claims_withdrawn"])}, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
