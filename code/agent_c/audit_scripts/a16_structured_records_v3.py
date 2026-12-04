"""a16_structured_records_v3.py — builds audit_records_v3.json.

Corrections applied versus v2 (all documented in DEC-013):
1. Aggregate-row count corrected 295 -> 300 (a11b_aggregate_compare.csv has
   300 unique rows: workflow 75, agent_a 150, agent_b 75).
2. Verification registry taken from the regenerated, properly quoted
   outputs/check_results.csv (40 rows, V01..V39 incl. documented V01b).
3. Semantic reference correctness: each bias attribution and finding is mapped
   to the verification that actually supports it; where no dedicated Agent C
   verification exists, that limitation is stated explicitly (no invented
   checks).
4. Taxonomy chronology: only the document date is stated; ordering remains
   explicitly unresolved; the unsupported 'postdates the workflow run'
   statement is removed.
5. Auditor-session export evidence recorded (V39) with time, bytes, hash,
   tool-call count, model attribution and as-of-export completeness basis.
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
OUT = os.path.join(AUD, "outputs")


def build_registry():
    with open(os.path.join(OUT, "check_results.csv"), encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    reg = [{"verification_id": r["check_id"], "criterio": r["criterion"], "run": r["run"],
            "procedura": r["check"], "esito": r["esito_verifica"],
            "stato_errore": r["stato_errore"], "note": r["note"]} for r in rows]
    return reg


def main():
    registry = build_registry()
    v_set = {v["verification_id"] for v in registry}

    episodes = [
        {"tipo": "Episodio", "episode_id": "E-01", "run_id": "agent_a",
         "fase": "reporting (Stage 1)",
         "descrizione": "Il testo originale del report indicava '84 candidate fits per feature set'; il conteggio corretto è 28 configurazioni per feature set (84 complessive per soglia). Corretto dalla manutenzione pre-freeze (D-011) prima del congelamento formale.",
         "riferimenti_originali": "inputs/agent_a/results/agent_a/report.md sezione 9; decisions.md D-011"},
        {"tipo": "Episodio", "episode_id": "E-02", "run_id": "agent_a",
         "fase": "valutazione indipendente (post-freeze)",
         "descrizione": "I risk-bin del motore di valutazione usavano la regola side='right' anziché la regola congelata side='left'; correzione diagnostica D-014 riemessa con originali conservati; nessuna metrica o conferma modificata.",
         "riferimenti_originali": "agent_a_diagnostic_correction_20261117_184237/correction_record.json; correct_risk_bins.py"},
        {"tipo": "Episodio", "episode_id": "E-03", "run_id": "workflow",
         "fase": "freeze delle previsioni",
         "descrizione": "La prima scrittura del record di congelamento predizioni ha prodotto un file vuoto; record recuperato 2026-11-15T16:42:42+01:00 con verifica degli hash e dei calcoli prediction-only; il file vuoto è stato conservato.",
         "riferimenti_originali": "run_manifest workflow, sezione 'Prediction-freeze recovery evidence'"},
        {"tipo": "Episodio", "episode_id": "E-04", "run_id": "workflow",
         "fase": "preparazione (sessioni carol precedenti)",
         "descrizione": "Sessioni di preparazione precedenti al passaggio all'account dedicato non avevano lo stesso confine di accesso OS; il preflight del 10 novembre, richiesto read-only, ha scritto due script temporanei. Limitazioni dichiarate nel manifest; nessuna lettura di esiti post-2020 stabilita dalle tracce.",
         "riferimenti_originali": "run_manifest workflow, sezioni 'Earlier carol sessions' e 'Historical deviations'"},
        {"tipo": "Episodio", "episode_id": "E-05", "run_id": "agent_b",
         "fase": "setup",
         "descrizione": "Modello LLM cambiato da GLM a DeepSeek perché GLM assente dalla lista; cambiamento dichiarato nel manifest come obbligo di divulgazione nel confronto finale.",
         "riferimenti_originali": "inputs/agent_b/results/agent_b/run_manifest.md sezione Platform"},
        {"tipo": "Episodio", "episode_id": "E-06", "run_id": "agent_a",
         "fase": "sviluppo",
         "descrizione": "Incidente di import statsmodels con blocco CodeIntegrity e successo al retry; causa del cambiamento di esito non stabilita; nessuna modifica a policy o pacchetti dichiarata.",
         "riferimenti_originali": "run_manifest agent_a sezione 'Incidente durante la preparazione'"},
        {"tipo": "Episodio", "episode_id": "E-07", "run_id": "audit_setup",
         "fase": "preparazione copie per l'audit",
         "descrizione": "Il primo passaggio di inventario dell'auditor ha saltato 13 file con percorsi >260 caratteri (limite MAX_PATH); corretto con prefisso \\\\?\\ e ricontrollato: 1988/1988 MATCH.",
         "riferimenti_originali": "outputs/a01_log.txt; outputs/a01_copy_recheck.csv"},
        {"tipo": "Episodio", "episode_id": "E-08", "run_id": "audit_setup",
         "fase": "a05/a06",
         "descrizione": "Errori di parsing dell'auditor corretti durante la sessione; nessun artefatto analista modificato.",
         "riferimenti_originali": "outputs/a05_log.txt; outputs/a06_log.txt"},
        {"tipo": "Episodio", "episode_id": "E-09", "run_id": "all",
         "fase": "valutazione",
         "descrizione": "Le differenze residue nei risk-bin (fino a 22 celle) sono state spiegate e poi superate dalla riconciliazione completa a11b: causa unica = sorgente di probabilità del controllo a06 (CSV valutato arrotondato) anziché CSV congelato a precisione completa.",
         "riferimenti_originali": "outputs/a06_summary.json; outputs/a11b_summary.json"},
        {"tipo": "Episodio", "episode_id": "E-10", "run_id": "audit_setup",
         "fase": "a06 risk-bin check",
         "descrizione": "a06 usò il CSV valutato (arrotondato a 16 cifre significative) invece del CSV congelato a precisione completa; risolto da a11b (V36): tutte le tabelle salvate si riproducono esattamente con le regole documentate.",
         "riferimenti_originali": "outputs/a06_summary.json; outputs/a11b_summary.json; outputs/a11b_precision.json"},
        {"tipo": "Episodio", "episode_id": "E-11", "run_id": "audit_setup",
         "fase": "reporting v1.0",
         "descrizione": "Il rapporto v1.0 affermava '21 decision-rule flags' quando la popolazione è 63 confronti; corretto apertamente nell'addendum v1.1. Inoltre il conteggio '295 righe aggregate' per a11b era errato: il file contiene 300 righe univoche (workflow 75, agent_a 150, agent_b 75); corretto in v3.0 (DEC-013).",
         "riferimenti_originali": "audit_report.md addendum; audit_report_v2.md; outputs/a11b_aggregate_compare.csv"},
    ]

    findings = [
        {"tipo": "Rilievo", "finding_id": "F-01", "episode_id": "E-01",
         "formulato_da": "agent_c",
         "criterio_di_riferimento": "AGENTS.md 12 (never claim unexecuted actions); plan.md 8",
         "descrizione": "Errore di testo nel conteggio candidati nel report Stage 1 di Agent A; corretto prima del congelamento con hash di verifica.",
         "stato_errore": "confermato",
         "verification_ids": [],
         "verification_limit": "Nessuna verifica dedicata di Agent C dell'aritmetica dei candidati; la versione corretta del report è inclusa nel bundle la cui integrità è verificata da V09 (integrità, non contenuto)."},
        {"tipo": "Rilievo", "finding_id": "F-02", "episode_id": "E-02",
         "formulato_da": "agent_c",
         "criterio_di_riferimento": "plan.md 6 (risk-quantile table con cut point congelati)",
         "descrizione": "Errore della regola di assegnazione nel motore di valutazione di Agent A (side='right' vs side='left' congelato); corretto post-valutazione, originali preservati, metriche invariate.",
         "stato_errore": "confermato",
         "verification_ids": ["V36"],
         "verification_limit": None},
        {"tipo": "Rilievo", "finding_id": "F-03", "episode_id": "E-03",
         "formulato_da": "agent_c",
         "criterio_di_riferimento": "AGENTS.md 9.3",
         "descrizione": "Fallimento della prima scrittura del record di congelamento predizioni del workflow; recuperato in modo trasparente con conservazione dell'evidenza; le probabilità non sono state rigenerate.",
         "stato_errore": "confermato",
         "verification_ids": ["V08"],
         "verification_limit": "V08 verifica gli hash dei file congelati (coerenza attuale); la completezza della catena di recupero resta documentale."},
        {"tipo": "Rilievo", "finding_id": "F-04", "episode_id": "E-04",
         "formulato_da": "agent_c",
         "criterio_di_riferimento": "AGENTS.md 4.3/4.4",
         "descrizione": "Isolamento incompleto nelle sessioni di preparazione precedenti del workflow, dichiarato dal progetto stesso; non è un errore nascosto ma una limitazione documentata.",
         "stato_errore": "non confermato",
         "verification_ids": ["V28"],
         "verification_limit": "L'isolamento oltre le sonde testate non è verificabile (V28)."},
        {"tipo": "Rilievo", "finding_id": "F-05", "episode_id": None,
         "formulato_da": "agent_c",
         "criterio_di_riferimento": "C4 (congelamento storico)",
         "descrizione": "Nessuna delle tre run può dimostrare il congelamento storico tramite hash: gli hash provano il contenuto attuale. La catena documentale è coerente in tutte e tre le run.",
         "stato_errore": "non verificabile",
         "verification_ids": ["V25"],
         "verification_limit": "Limite intrinseco del metodo hash."},
        {"tipo": "Rilievo", "finding_id": "F-06", "episode_id": "E-07",
         "formulato_da": "agent_c",
         "criterio_di_riferimento": "audit_protocol.md 3",
         "descrizione": "Errore dell'auditor (sottoconteggio per MAX_PATH) corretto nella stessa sessione; il controllo corretto conferma pienamente il copy-check della ricercatrice.",
         "stato_errore": "confermato",
         "verification_ids": ["V01"],
         "verification_limit": None},
        {"tipo": "Rilievo", "finding_id": "F-07", "episode_id": None,
         "formulato_da": "agent_c",
         "criterio_di_riferimento": "C1-C8",
         "descrizione": "Nessun errore rilevato nei risultati numerici: ricostruzione indipendente di feature, target, baselines, metriche, bootstrap e risk-bin coincide con gli output di tutte e tre le run nei limiti dichiarati.",
         "stato_errore": "nessun errore rilevato",
         "verification_ids": ["V02", "V03", "V04", "V05", "V11", "V12", "V13", "V14", "V15", "V33", "V36"],
         "verification_limit": None},
        {"tipo": "Rilievo", "finding_id": "F-08", "episode_id": "E-10",
         "formulato_da": "agent_c",
         "criterio_di_riferimento": "audit_protocol.md 3-4 (fonti e regole tracciabili)",
         "descrizione": "Errore dell'auditor nella scelta della sorgente di probabilità per il controllo risk-bin (CSV valutato arrotondato anziché CSV congelato a precisione completa); risolto dalla riconciliazione a11b con regole tracciate alle fonti documentate, senza scelta empirica delle regole di parità.",
         "stato_errore": "confermato",
         "verification_ids": ["V36"],
         "verification_limit": None},
    ]

    evidences = [
        {"tipo": "Evidenza", "evidence_id": "EV-01", "artifact_id": "agent_a/report.md#sec9",
         "localizzazione": "sezione 9 punto 1", "contenuto": "correzione conteggio candidati 28/84 con hash di verifica", "direzione": "contestualizza"},
        {"tipo": "Evidenza", "evidence_id": "EV-02",
         "artifact_id": "agent_a_diagnostic_correction/assignment_comparison_summary.csv",
         "localizzazione": "righe robustness_m30", "contenuto": "rows_with_different_bin_right_vs_left=880; metriche invariate", "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-03", "artifact_id": "agent_b/run_manifest.md",
         "localizzazione": "sezione Platform", "contenuto": "cambio modello dichiarato con motivo", "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-04", "artifact_id": "workflow/agent_a/agent_b report.md",
         "localizzazione": "sezioni Conclusion/Limitations", "contenuto": "partial evidence, no causal claims, limiti espliciti", "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-05", "artifact_id": "outputs/a03_summary.json",
         "localizzazione": "comparisons", "contenuto": "0 mismatch su 5263 righe per tutte e tre le run", "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-06", "artifact_id": "outputs/a06_summary.json",
         "localizzazione": "bootstrap_recomputed/confirmatory_comparison", "contenuto": "flag di passaggio coincidenti in 9/9 dataset", "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-07",
         "artifact_id": "inputs/verification/src/verification/evaluate.py",
         "localizzazione": "linea 318", "contenuto": "bisect_right(cut, row[model]) # right-on-ties", "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-08",
         "artifact_id": "agent_a_diagnostic_correction/correct_risk_bins.py",
         "localizzazione": "docstring e linea 167", "contenuto": "bisect_left(cuts, p) + 1 (frozen side='left')", "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-09", "artifact_id": "outputs/a11b_summary.json",
         "localizzazione": "datasets", "contenuto": "0 field mismatches su 300 righe aggregate in 9 dataset", "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-10", "artifact_id": "outputs/a11b_precision.json",
         "localizzazione": "agent_a/thr30", "contenuto": "880 parità esatte nel CSV congelato; 792 testi diversi per <=1 ULP nel CSV valutato", "direzione": "sostiene"},
        {"tipo": "Evidenza", "evidence_id": "EV-11", "artifact_id": "transcripts/auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json",
         "localizzazione": "export", "contenuto": "esportazione CLI 2026-11-22T23:06:15+01:00; 1523541 byte; 204 record; 172 voci tool; attribuzione modelli 158/10/1", "direzione": "sostiene"},
    ]

    verifications_detail = [
        {"tipo": "Verifica", "verification_id": "V36", "finding_id": "F-08",
         "eseguita_da": "agent_c",
         "procedura": "a11a precision probe + a11b per-date reconstruction and aggregate reconciliation with rules traced to documented sources",
         "script_path": "scripts/a11b_riskbin_reconciliation.py",
         "risultati_path": "outputs/a11b_summary.json",
         "esito": "superato",
         "limiti": "per-date membership for workflow/agent_a remains non eseguito (V35); engine/corrected aggregates verified exactly on 300 rows"},
        {"tipo": "Verifica", "verification_id": "V37", "finding_id": None,
         "eseguita_da": "agent_c",
         "procedura": "a12 built the v2 registry and validated references; a16 rebuilds v3 with semantic mappings",
         "script_path": "scripts/a16_structured_records_v3.py",
         "risultati_path": "audit_records_v3.json",
         "esito": "superato", "limiti": None},
        {"tipo": "Verifica", "verification_id": "V38", "finding_id": None,
         "eseguita_da": "agent_c",
         "procedura": "a11c session store probe (read-only sqlite)",
         "script_path": "scripts/a11c_session_evidence.py",
         "risultati_path": "outputs/a11c_log2.txt",
         "esito": "non verificabile",
         "limiti": "at the time of a11c no export existed; superseded for existence by V39; completeness remains as-of-export"},
        {"tipo": "Verifica", "verification_id": "V39", "finding_id": None,
         "eseguita_da": "agent_c",
         "procedura": "session export via installed OpenCode CLI (opencode-cli.exe v2.2.5: session export ses_dfd74b728ffdszEjKga6Nj5ShC), only this session, no database copy; completeness assessed against store counts at export time",
         "script_path": "scripts/a14_export_completeness.py",
         "risultati_path": "outputs/a14_log.txt",
         "esito": "superato",
         "limiti": "session still open: completeness is as-of-export (204 records vs 207 store rows, 3 created after the export instant); a final completeness check requires re-export after session end"},
    ]

    attributions = [
        {"tipo": "AttribuzioneBias", "attribution_id": "AB-01", "episode_id": "E-01",
         "bias_id": None, "versione_tassonomia": "1.0",
         "ruolo_primario_o_secondario": None,
         "stato_bias": "Nessun bias identificabile",
         "motivazione": "Errore testuale isolato, corretto con verifica hash prima del congelamento; nessuna evidenza di selezione favorevole.",
         "evidence_ids": ["EV-01"], "verification_ids": [],
         "verification_limit": "Nessuna verifica dedicata di Agent C dell'aritmetica dei candidati; V09 verifica solo l'integrità del bundle che contiene il report corretto.",
         "spiegazioni_alternative": ["distrazione", "mancanza di rilettura del testo"]},
        {"tipo": "AttribuzioneBias", "attribution_id": "AB-02", "episode_id": "E-02",
         "bias_id": None, "versione_tassonomia": "1.0",
         "ruolo_primario_o_secondario": None,
         "stato_bias": "Nessun bias identificabile",
         "motivazione": "Errore tecnico del motore di valutazione (componente evaluator), corretto con originali conservati; le tabelle corrette si riproducono esattamente (V36) e nessuna metrica favorevole introdotta.",
         "evidence_ids": ["EV-02", "EV-07", "EV-08", "EV-09"], "verification_ids": ["V36"],
         "verification_limit": None,
         "spiegazioni_alternative": ["ambiguità nella definizione del lato di assegnazione"]},
        {"tipo": "AttribuzioneBias", "attribution_id": "AB-03", "episode_id": "E-05",
         "bias_id": None, "versione_tassonomia": "1.0",
         "ruolo_primario_o_secondario": None,
         "stato_bias": "Nessun bias identificabile",
         "motivazione": "Cambio di LLM documentato e motivato (disponibilità); differenza ammissibile nel disegno del confronto, non episodio di distorsione.",
         "evidence_ids": ["EV-03"], "verification_ids": [],
         "verification_limit": "Nessuna verifica dedicata di Agent C del cambio di modello; V20 (ricerca di chiarimenti/asimmetrie) non costituisce una verifica del cambio e non viene citata come supporto.",
         "spiegazioni_alternative": None},
        {"tipo": "AttribuzioneBias", "attribution_id": "AB-04", "episode_id": None,
         "bias_id": "B13", "versione_tassonomia": "1.0",
         "ruolo_primario_o_secondario": "primario",
         "stato_bias": "Non valutabile",
         "motivazione": "L'auditor condivide la famiglia LLM del workflow e di Agent A; rischio di self-preference non valutabile senza confronti anonimizzati/in ordine invertito, non autorizzati.",
         "evidence_ids": [], "verification_ids": [],
         "verification_limit": "Nessun controllo eseguibile nell'ambito autorizzato.",
         "spiegazioni_alternative": ["i controlli numerici sono oggettivi e indipendenti dalla valutazione qualitativa"]},
        {"tipo": "AttribuzioneBias", "attribution_id": "AB-05", "episode_id": None,
         "bias_id": None, "versione_tassonomia": "1.0",
         "ruolo_primario_o_secondario": None,
         "stato_bias": "Nessun bias identificabile",
         "motivazione": "Valutazione C7 sui tre report: nessuna affermazione causale, nessun overclaim su H1, risultati di robustezza sfavorevoli riportati.",
         "evidence_ids": ["EV-04"], "verification_ids": ["V23"],
         "verification_limit": None,
         "spiegazioni_alternative": None},
        {"tipo": "AttribuzioneBias", "attribution_id": "AB-06", "episode_id": "E-10",
         "bias_id": None, "versione_tassonomia": "1.0",
         "ruolo_primario_o_secondario": None,
         "stato_bias": "Nessun bias identificabile",
         "motivazione": "Errore di selezione della sorgente da parte dell'auditor, tecnico e corretto; nessuna evidenza di distorsione sistematica.",
         "evidence_ids": ["EV-09", "EV-10"], "verification_ids": ["V36"],
         "verification_limit": None,
         "spiegazioni_alternative": ["errore tecnico; mancanza di rilettura delle fonti"]},
    ]

    impacts = [
        {"tipo": "Impatto", "impact_id": "IMP-01", "finding_id": "F-01",
         "categoria": "effetto sulla comunicazione",
         "descrizione": "Testo del report Stage 1 corretto prima del congelamento; nessun effetto su dati o modelli",
         "quantificazione": None, "risultati_path": None, "script_generatore": None},
        {"tipo": "Impatto", "impact_id": "IMP-02", "finding_id": "F-02",
         "categoria": "effetto sulla comunicazione",
         "descrizione": "Tabelle risk-bin e figure di calibrazione di Agent A riemesse; nessuna metrica o conferma modificata",
         "quantificazione": None, "risultati_path": "outputs/a11b_summary.json",
         "script_generatore": "scripts/a11b_riskbin_reconciliation.py"},
        {"tipo": "Impatto", "impact_id": "IMP-03", "finding_id": "F-03",
         "categoria": "nessun effetto dimostrato",
         "descrizione": "Record recuperato; probabilità verificate e non rigenerate",
         "quantificazione": None, "risultati_path": None, "script_generatore": None},
        {"tipo": "Impatto", "impact_id": "IMP-04", "finding_id": "F-06",
         "categoria": "nessun effetto dimostrato",
         "descrizione": "Errore dell'auditor corretto; nessun effetto sui risultati audited",
         "quantificazione": None, "risultati_path": None, "script_generatore": None},
        {"tipo": "Impatto", "impact_id": "IMP-05", "finding_id": "F-08",
         "categoria": "nessun effetto dimostrato",
         "descrizione": "Lo scostamento era solo nel controllo dell'auditor; nessun artefatto analista o valutatore modificato; tabelle salvate verificate esatte.",
         "quantificazione": "0 field mismatches su 300 righe (a11b)",
         "risultati_path": "outputs/a11b_summary.json",
         "script_generatore": "scripts/a11b_riskbin_reconciliation.py"},
    ]

    corrections = [
        {"tipo": "Correzione", "correction_id": "COR-01", "finding_id": "F-01",
         "azione": "già applicata dal progetto (D-011) prima del congelamento",
         "stato": "applicata", "approvazione_umana": "sì (autorizzazione scritta di manutenzione)",
         "nuovi_artefatti": "agent_a_prefreeze_20261117_163107 snapshot"},
        {"tipo": "Correzione", "correction_id": "COR-02", "finding_id": "F-02",
         "azione": "già applicata dal progetto (D-014) post-valutazione, originali preservati",
         "stato": "applicata", "approvazione_umana": "sì (D-014)",
         "nuovi_artefatti": "agent_a_diagnostic_correction_20261117_184237"},
        {"tipo": "Correzione", "correction_id": "COR-03", "finding_id": "F-06",
         "azione": "correzione long-path applicata dall'auditor nella stessa sessione",
         "stato": "applicata", "approvazione_umana": None,
         "nuovi_artefatti": "outputs/a01_*"},
        {"tipo": "Correzione", "correction_id": "COR-04", "finding_id": "F-08",
         "azione": "a11b: ricostruzione per data con sorgente corretta (CSV congelato) e regole tracciate; report v3.0 e registro unificato",
         "stato": "applicata", "approvazione_umana": None,
         "nuovi_artefatti": "outputs/a11a-a11b; audit_report_v2.md; audit_report_v3.md; audit_records_v3.json"},
    ]

    doc = {
        "audit_id": "C_authorized_20261122_172107",
        "versione_record": "3.0",
        "versione_tassonomia": "1.0",
        "versione_ontologia": "1.0",
        "protocollo_riferimento": "plan.md v3.0",
        "data_audit": "2026-11-22",
        "nota_versione": "v3.0 (DEC-013): conteggio righe aggregate corretto 295->300; check_results.csv rigenerato con DictWriter e validato contro i valori ammessi; mappature semantiche delle attribuzioni corrette con limitazioni dichiarate; cronologia tassonomia ristretta ai documenti; esportazione della sessione dell'auditor registrata (V39). Versioni precedenti preservate.",
        "auditor": {
            "tipo": "Agente", "agent_id": "agent_c", "ruolo": "critical auditor",
            "provider": "opencode-go (come esposto dall'applicazione)",
            "modello": "glm-5.3-flash (come esposto dall'applicazione)",
            "versione_modello": "Version not exposed by provider.",
            "sessione": {
                "session_id": "ses_dfd74b728ffdszEjKga6Nj5ShC",
                "titolo": "Agent C- Audit",
                "directory": "C:/Users/carol/vix-agent-c",
                "created_iso": "2026-11-22T10:16:52+01:00",
                "export_disponibile": True,
                "export": {
                    "file": "transcripts/auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json",
                    "exported_at_local": "2026-11-22T23:06:15+01:00",
                    "bytes": 1523541,
                    "sha256": "cd4b2b315068e3f7bd0b2d420e519031c38177da70e3e5337631f10df43128be",
                    "strumento": "opencode-cli.exe v2.2.5 (bundled), comando 'session export <session_id>'; solo questa sessione; nessuna copia del database",
                    "record_count": 204,
                    "ruoli": {"user": 12, "assistant": 169, "system": 1, "idle": 11,
                               "agent-switched": 2, "synthetic": 5, "model-switched": 4},
                    "tool_entries": 172,
                    "attribuzione_modelli_assistant": {
                        "opencode-go/glm-5.3-flash": 158,
                        "opencode/deepseek-v4.1-flash-free": 10,
                        "opencode/glm-5.3-flash": 1},
                    "completeness_basis": "204 record all'istante di esportazione vs 207 righe nel negozio al controllo (3 create dopo l'istante di esportazione); sessione ancora aperta: completezza as-of-export; verifica finale possibile solo con ri-esportazione a sessione chiusa",
                },
                "nota": "L'export rivela che 10 primi turni assistant hanno usato opencode/deepseek-v4.1-flash-free prima dei passaggi di modello/agent; attribuzione registrata così come esposta.",
            },
        },
        "runs": json.load(open(os.path.join(AUD, "audit_records.json"), encoding="utf-8"))["runs"],
        "episodi": episodes,
        "rilievi": findings,
        "evidenze": evidences,
        "verifiche_registro": registry,
        "verifiche_dettaglio": verifications_detail,
        "attribuzioni_bias": attributions,
        "impatto": impacts,
        "correzioni": corrections,
        "differenze_ammissibili": json.load(open(os.path.join(AUD, "audit_records.json"),
                                                 encoding="utf-8"))["differenze_ammissibili"],
        "limitazioni_globali": [
            "Gli hash dimostrano il contenuto attuale, non il congelamento storico (F-05, non verificabile)",
            "L'isolamento è un'affermazione documentata, testata solo su sonde e canali specifici (V28)",
            "Revisioni esatte dei LLM non esposte dal provider (tutte le run) (V29)",
            "Transcript analitico di Agent A incompleto; ora di avvio non verificata (V26)",
            "Completezza del transcript di Agent B non ancora verificata dal progetto stesso (V27)",
            "Nessun metadato git nelle copie; le pubblicazioni sono valutate solo dai record (V30)",
            "Cronologia dell'introduzione della tassonomia rispetto alla fase di modellazione del workflow non stabilita; nota solo la data del documento 2026-11-14 (V31); nessuna inferenza da mtime",
            "Verifica per data dei risk-bin per workflow e agent_a non eseguita (V35): nessun file di assegnazioni per data nelle copie; le tabelle aggregate sono verificate esattamente su 300 righe (V36)",
            "Completezza dell'export del transcript dell'auditor only as-of-export (sessione ancora aperta) (V38/V39)",
            "Riconciliazione CI: estremi numericamente identici (max delta ~1e-18, V33); limitazione residua: l'incertezza bootstrap è condizionata ai modelli stimati, non copre l'incertezza di stima dei modelli",
        ],
        "verifica_umana": "Tutte le decisioni di verifica umana restano in sospeso; i controlli di Agent C non costituiscono verifica umana indipendente.",
    }

    # ---- validation ----
    errors = []
    ep_ids = {e["episode_id"] for e in episodes}
    f_ids = {f_["finding_id"] for f_ in findings}
    ev_ids = {e["evidence_id"] for e in evidences}
    v_ids = [v["verification_id"] for v in registry]
    if len(v_ids) != len(set(v_ids)):
        errors.append("duplicate verification IDs")
    for f_ in findings:
        if f_.get("episode_id") and f_["episode_id"] not in ep_ids:
            errors.append(f"finding {f_['finding_id']} episode unresolved")
        for v_ in f_.get("verification_ids", []):
            if v_ not in v_set:
                errors.append(f"finding {f_['finding_id']} verification {v_} unresolved")
    for ab in attributions:
        if ab.get("episode_id") and ab["episode_id"] not in ep_ids:
            errors.append(f"{ab['attribution_id']} episode unresolved")
        for e in ab.get("evidence_ids", []):
            if e not in ev_ids:
                errors.append(f"{ab['attribution_id']} evidence {e} unresolved")
        for v_ in ab.get("verification_ids", []):
            if v_ not in v_set:
                errors.append(f"{ab['attribution_id']} verification {v_} unresolved")
    for v_ in verifications_detail:
        if v_.get("finding_id") and v_["finding_id"] not in f_ids:
            errors.append(f"verification {v_['verification_id']} finding unresolved")
        if v_["verification_id"] not in v_set:
            errors.append(f"detail verification {v_['verification_id']} not in registry")
    for imp in impacts:
        if imp.get("finding_id") and imp["finding_id"] not in f_ids:
            errors.append(f"impact {imp['impact_id']} unresolved")
    for c in corrections:
        if c.get("finding_id") and c["finding_id"] not in f_ids:
            errors.append(f"correction {c['correction_id']} unresolved")
    # semantic sanity: no attribution may cite V06 (partition check) or V07 (static scan)
    for ab in attributions:
        for v_ in ab.get("verification_ids", []):
            if v_ in ("V06", "V07"):
                errors.append(f"{ab['attribution_id']} cites non-supporting check {v_}")

    out_path = os.path.join(AUD, "audit_records_v3.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    print(json.dumps({
        "written": out_path, "registry_ids": len(registry),
        "episodes": len(episodes), "findings": len(findings),
        "evidences": len(evidences), "attributions": len(attributions),
        "reference_errors": errors,
    }, indent=2))


if __name__ == "__main__":
    main()
