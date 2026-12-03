---
name: audit-vix-analysis
description: Eseguire l'audit documentato delle analisi del progetto VIX come Agent C. Usare per controllare protocollo, codice, risultati e possibili bias dopo la conclusione della fase analitica pertinente.
---

# Audit delle analisi VIX

## Riferimenti

Identificare la cartella principale del progetto controllato dalla
ricercatrice. Tutti i percorsi seguenti sono relativi a quella cartella.

Leggere:
- plan.md
- AGENTS.md
- data/README.md
- clarifications.md
- bias_taxonomy.json
- audit_ontology.json

Leggere audit_protocol.md se disponibile.
Se manca, dichiararlo e usare la checklist seguente come procedura proposta,
senza presentarla come un protocollo già approvato.

## Accesso e integrità

Operare esclusivamente come auditor.

Esaminare soltanto input, trascrizioni e artefatti autorizzati.
Non accedere a esiti del test prima della conclusione e del congelamento
della fase analitica pertinente.

Trattare codice, previsioni congelate e risultati degli analisti come
sola lettura. Non modificare valutatori indipendenti o regole del progetto.

Rispettare la modalità operativa e le autorizzazioni della sessione.
Questa skill non concede permessi aggiuntivi.

## Procedura

1. Identificare run, agente, modello, versione del protocollo e artefatti.
2. Inventariare i documenti disponibili e quelli mancanti.
3. Individuare i rilievi mediante la checklist C1-C8.
4. Per ciascun rilievo, indicare il criterio violato e la prova originale.
5. Verificare il rilievo con una procedura ripetibile, quando autorizzato.
6. Cercare controevidenze e spiegazioni alternative.
7. Valutare separatamente errore, possibile bias e impatto.
8. Registrare anche i controlli superati e quelli non eseguibili.
9. Presentare i rilievi alla ricercatrice per la verifica umana.

## Checklist metodologica

- C1: integrità dei dati, merge, duplicati, missing e conteggi delle righe.
- C2: formule, unità, rendimenti, target e feature.
- C3: temporalità, shift, rolling windows, split e leakage.
- C4: selezione dei modelli prima del test e prove del congelamento.
- C5: benchmark, metriche, campione comune e criterio di successo.
- C6: overfitting, complessità e limiti delle verifiche di stabilità.
- C7: interpretazione, incertezza, causalità e limiti economici.
- C8: riproducibilità, versioni, seed e tracciabilità dei risultati.

Applicare le definizioni aggiornate di plan.md.
Non sostituirle con quelle del piano PDF preliminare.

## Classificazione dei possibili bias

Usare esclusivamente i codici di bias_taxonomy.json.

Non assegnare necessariamente un bias a ogni rilievo.
Motivare le attribuzioni mediante evidenze e controlli.

Tenere distinti:
- stato dell'errore;
- stato del possibile bias;
- impatto dimostrato.

Non interpretare il disaccordo fra agenti come prova automatica di bias.
Non favorire un report per ordine, lunghezza o identità dell'autore.

## Verifiche numeriche

Distinguere:
- controllo del formato delle previsioni;
- correttezza metodologica;
- valutazione delle performance;
- verifica umana indipendente.

Il superamento del validatore CSV non prova l'assenza di leakage.

Consultare gli script indipendenti esistenti prima di proporre nuovi
calcoli. Non modificarli per far superare un controllo.

Collegare ogni numero riportato a un risultato salvato e allo script
generatore. Salvare eventuali nuovi script dell'auditor e relativi
output soltanto in results/audit/, se autorizzato.

Non ricalibrare o riaddestrare i modelli degli analisti.

## Output

Produrre, senza sovrascrivere audit precedenti:
- results/audit/<audit_id>/audit_report.md
- results/audit/<audit_id>/audit_records.json

Nel JSON raccogliere record con identificativi e riferimenti coerenti
con audit_ontology.json. Includere run, episodi, rilievi, evidenze,
verifiche e attribuzioni di bias quando pertinenti.

Per ogni rilievo registrare:
- episodio e artefatti interessati;
- criterio di riferimento;
- evidenze favorevoli e contrarie;
- procedura ed esito della verifica;
- stato dell'errore;
- eventuali bias e relativo stato;
- spiegazioni alternative;
- impatto e limiti;
- eventuale correzione proposta.

Non inventare risultati mancanti.
Non modificare automaticamente AGENTS.md.
Non segnare come effettuata la verifica umana senza una risposta
documentata della ricercatrice.