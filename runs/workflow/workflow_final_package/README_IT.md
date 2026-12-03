# Chiusura del workflow supervisionato

Esito: **evidenza parziale per H1**. Model 3 supera le due baseline di frequenza, ma il vantaggio sul modello S&P-only non supera la regola statistica predefinita. Nessun modello va modificato sulla base del test.

## Contenuto

- `results/workflow/report.md`: report finale in inglese.
- `results/workflow/data_integrity_report.md`: report di integrità.
- `results/workflow/final_verification.json`: controlli numerici indipendenti.
- Metriche, test, previsioni valutate e grafici primari, con robustezza nelle sottocartelle dedicate. Le copie dei risultati originali mantengono gli stessi byte.
- `researcher_tools/`: strumenti di verifica e riproduzione, da tenere nel progetto della ricercatrice. Non vengono installati nel workspace dell'analista.

I file già congelati (codice di modellazione, pipeline, configurazione e previsioni frozen), il manifest e il decision log non sono inclusi tra i file da sostituire. L'installer verifica gli hash congelati prima e dopo la copia, rifiuta destinazioni già esistenti e aggiunge solo una nota al decision log.

## Installazione dei report

1. Estrai lo ZIP ottenendo questa cartella completa, con `install_final_reports.py` e `delivery_manifest.json` allo stesso livello.
2. Conserva la cartella come:
   `C:\Users\carol\my-analysis\workflow_final_package`
3. Nell'account `carol`, esegui:

```powershell
& 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B 'C:\Users\carol\my-analysis\workflow_final_package\install_final_reports.py'
```

Il messaggio atteso è `REPORTS_INSTALLED`. In caso di errore, conserva tutto e riporta il messaggio; non cancellare file e non riprovare automaticamente.

## Manifest: ultime modifiche umane

Dopo l'installazione aggiorna il manifest, senza modificare i registri di congelamento:

```markdown
**Run status:** ANALYST AND EVALUATION STAGES COMPLETE;
FINAL DOCUMENTATION CHECK PENDING

**Independent evaluation:** COMPLETED — primary and both robustness thresholds.
**Final numerical verification:** PASS — results/workflow/final_verification.json.
**Primary H1 conclusion:** PARTIAL EVIDENCE; ordered comparisons: PASS / PASS / FAIL.

**Final report:** results/workflow/report.md
**Data integrity report:** results/workflow/data_integrity_report.md
```

Spunta le caselle `Independent evaluation completed` e `Final results verified`, mantenendo i limiti già documentati. Tutte le occorrenze di Code freeze / Model freeze / Prediction freeze devono essere coerenti con i registri completati. Il registro autorevole delle previsioni è quello `workflow_prediction_freeze_recovered.json`; il precedente JSON vuoto è conservato come evidenza del fallimento.

Prima della chiusura amministrativa, salva/esporta le trascrizioni OpenCode e indica nel manifest il percorso effettivo. L'ora iniziale della sessione va riportata solo se documentata; altrimenti scrivi `Not recorded` e conserva questa limitazione. L'esistenza di una trascrizione completa non è stata verificata dal materiale ricevuto.

Il completamento riguarda il workflow supervisionato. Agent A, Agent B e il critico restano fasi distinte: non fornire loro questi report, risultati test o conclusioni della verifica nei rispettivi workspace indipendenti.
