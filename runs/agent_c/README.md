# Agent C audit e chiusura del progetto VIX

Consegna del progetto BA individuale di Carolina Vittoria Beltrami.

Il workflow supervisionato e Agent A mostrano evidenza parziale sul target
primario. Nessuna delle tre run dimostra il contributo incrementale del VIX
rispetto al controllo S&P only con la regola predefinita. Agent C verifica
le analisi e documenta anche i propri errori e le correzioni.

## Documenti da leggere

- [Report complessivo](docs/Report_finale_BA_VIX_AI_Agents.docx)
- [Report conclusivo C dopo approvazione](docs/Report_Agent_C_chiusura_approvata.docx)
- [Decisione della ricercatrice](results/audit/closeout_20261122/researcher_decision.md)
- [Audit tecnico v3](results/audit/C_authorized_20261122_172107/audit_report_v3.md)
- [Registro tecnico CSV](results/audit/C_authorized_20261122_172107/outputs/check_results.csv)
- [Registro strutturato v3](results/audit/C_authorized_20261122_172107/audit_records_v3.json)
- [Confronto delle run](results/audit/closeout_20261122/project_comparison.csv)

La decisione CLOSE-001 del 22 novembre 2026 accetta i limiti per la consegna
e autorizza la pubblicazione privata. Non attesta una riesecuzione numerica
umana indipendente. Gli esiti `non verificabile` e `non eseguito` non sono
stati modificati in `superato`. Le diciture storiche `pending` nei documenti
precedenti vanno lette insieme alla decisione, conservata come addendum.

## Struttura e integrità

`results/audit/C_authorized_20261122_172107/` conserva tutti i membri del
pacchetto v3 originale, byte per byte. Il pacchetto sorgente aveva SHA-256
`41450bcc2c6e6d57f2b3b9ce8a426c3fbbabf119a2e4e266e92b784b75b1eaf0`.
Le versioni v1 e v2 dei documenti rimangono come evidenza storica.

`results/audit/closeout_20261122/` contiene la decisione, la proiezione
dei risultati e la provenienza. La cartella `governance/` contiene copie dei
documenti comuni forniti nella conversazione; non sostituisce i file congelati
nelle singole run.

`MANIFEST.sha256` elenca tutti i file della consegna tranne se stesso. Non sono
inclusi dati raw, modelli serializzati, database OpenCode o archivi annidati.
Non si dichiara la riproduzione completa dei modelli dai soli file qui inclusi:
gli input originali e gli artefatti degli analisti sono conservati separatamente.

Il nuovo export esterno della sessione C, quando creato dallo script di
pubblicazione, si chiama `auditor_session_closeout.json`. Il relativo metadata
documenta conteggio, hash e inclusione degli ID dello snapshot precedente;
non certifica il logging completo di ogni richiesta API. La ricevuta GitHub
viene conservata fuori dall’albero versionato per evitare un riferimento
circolare al proprio commit.

## Repository delle altre run

- [Workflow supervisionato](https://github.com/CarolinaVittoriaBeltrami/vix-workflow-supervised)
- [Agent B](https://github.com/CarolinaVittoriaBeltrami/vix-agent-b-autonomous)

Questi indirizzi provengono dai registri della ricercatrice; nessuna verifica
remota delle altre run è stata effettuata nella preparazione di questa consegna.
L’URL esatto di Agent A non viene inventato: consultare il suo registro di
pubblicazione. I repository degli analisti non sono modificati da questa consegna.

I controlli di Agent C e la revisione assistita in ChatGPT non costituiscono
verifica umana indipendente. Non vengono rivendicate causalità o redditività
di una strategia di trading.


---

## Supplementary audit S1 (2026-11-27) — current supplementary report

The directory [`results/audit/S1_supplement_20261127_124513/`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513) contains the
complete supplementary audit (authorization of 2026-11-27, verbatim in its
`decisions.md`). 

### Correction delivery (2026-11-27, focused correction)

The focused correction supersedes parts of the S1 supplement: the current supplementary report is now [`audit_addendum_v2.md`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/audit_addendum_v2.md) and the corrected comparison is [`methodological_comparison_v2.md`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/methodological_comparison_v2.md). Confirmed C errors corrected: the workflow's incremental validation delta (now +0.00358243017, point estimate; the earlier +0.000416/CI claim was Agent A's number and no workflow validation CI exists), the Platt fit accounting (sklearn 1.9.1 `ensemble='auto'`→True: 5 (estimator, calibrator) pairs on expanding windows, averaged, no separate full-training fit), and the S&P-only final-selection asymmetry (present structurally in BOTH A — 12 of 28 eligible — and B — 8 of 8; only the workflow is fully symmetric). v1 documents are preserved alongside. Manifest: [`delivery_manifest.sha256`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/delivery_manifest.sha256).

Current supplementary report: [`audit_addendum.md`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/audit_addendum.md).
It **extends** the original audit and **explicitly supersedes** one earlier
statement: the v1–v3 caveat that Agent B's post-refit validation diagnostics
are "partially in-sample" is withdrawn — code-level verification
([`outputs/b02_calibration_reconciliation.json`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/outputs/b02_calibration_reconciliation.json))
shows Agent B's reported validation numbers come exclusively from train-only
fits (Agent C documentation error, corrected; no Agent B implication). All
other original conclusions stand unchanged.

Direct links: [`audit_extension_protocol.md`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/audit_extension_protocol.md) ·
[`methodological_comparison.md`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/methodological_comparison.md) ·
[`coverage_matrix.csv`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/coverage_matrix.csv) ·
[`bias_coverage.csv`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/bias_coverage.csv) ·
[`audit_records_addendum.json`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/audit_records_addendum.json) ·
[`delivery_manifest.sha256`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/delivery_manifest.sha256) ·
[final session export metadata](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/transcripts/final_export_metadata_s1.json).
No Word reports were produced in the supplement; the approved closeout reports
remain under `docs/`.


### Reporting correction (2026-11-28) — current supplementary report

The consolidated 63-row table built from the saved confirmatory files ([`outputs/b05_saved_comparisons_table.csv`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/outputs/b05_saved_comparisons_table.csv)) corrects the v2.0 pass-pattern narrative. Current supplementary report: [`audit_addendum_v3.md`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/audit_addendum_v3.md); corrected comparison: [`methodological_comparison_v3.md`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/methodological_comparison_v3.md). Saved PASS totals (test partition): workflow 6/7, 5/7, 3/7; Agent A 4/7, 4/7, 0/7; Agent B 1/7, 0/7, 0/7 for -2%, -1.5%, -3%; Agent B primary test Model 3 Brier 0.030499679270367466. 63/63 saved rows agree with Agent C's recomputation (0 conflicts). These counts do not replace the pre-specified H1 rule. Manifest: [`delivery_manifest.sha256`](https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main/results/audit/S1_supplement_20261127_124513/delivery_manifest.sha256).
