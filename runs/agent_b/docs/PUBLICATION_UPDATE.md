# Aggiornamento di pubblicazione — repository privato e verifica remota

Data: 22 novembre 2026
Ambito: pubblicazione del pacchetto Agent B e verifica indipendente eseguita
sull'archivio scaricato dal remoto.

Questo documento e il suo equivalente `.docx` sono successivi al report storico
`delivery/documentation/Report_Agent_B_procedimento_risultati.docx` e non lo
sostituiscono. Non aggiungono analisi, modelli, soglie o risultati: registrano
solo dove il pacchetto è pubblicato e che cosa è stato ricontrollato.

---

## 1. Cosa è stato pubblicato

Il pacchetto di consegna e verifica di Agent B è pubblicato in un repository
GitHub **privato**:

- repository: `CarolinaVittoriaBeltrami/vix-agent-b-autonomous`
- branch: `main`
- visibilità: **privata** (verificata via API GitHub: `private = true`,
  `visibility = private`)

Contenuto pubblicato:

| Percorso | Contenuto |
|---|---|
| `delivery/` | la consegna di 331 file, byte-identica all'archivio originale |
| `delivery/delivery_inventory.csv` | percorso, SHA-256 e dimensione di ogni file consegnato |
| `scripts/` | entrypoint di riproduzione, scritti ex novo per questa pubblicazione |
| `docs/` | snapshot dei risultati e questo aggiornamento |
| `README.md`, `REPRODUCIBILITY.md`, `PROVENANCE.md` | documentazione |
| `pyproject.toml`, `uv.lock` | ambiente congelato |

Nessun modello è stato riaddestrato, riselezionato, ricalibrato o risogliato
durante l'assemblaggio e la pubblicazione. Le probabilità congelate, le metriche
e le soglie non sono state modificate.

## 2. Procedura di verifica remota

La verifica non è stata eseguita sulla copia di lavoro, ma su ciò che il remoto
restituisce:

1. interrogazione dell'API GitHub per visibilità, branch di default e commit;
2. download dell'archivio del commit dal remoto;
3. estrazione in una directory pulita, senza `.git` e senza `verification_output/`;
4. `uv sync --frozen --python 3.12.16`, che risolve esattamente le versioni del
   lock file;
5. esecuzione degli entrypoint di verifica sull'estrazione:

```powershell
uv run --frozen python scripts\verify_delivery.py
uv run --frozen python scripts\reproduce_evaluation.py
uv run --frozen python scripts\apply_frozen_models.py
uv run --frozen python scripts\summarise_results.py
```

Le versioni risolte sono quelle congelate: `numpy 2.5.4`, `pandas 3.1.1`,
`scikit-learn 1.9.1`, `matplotlib 3.11.2`, `statsmodels 0.15.0`,
`scipy 1.18.1`, `joblib 1.6.0`, su Python 3.12.16.

## 3. Esiti

Tutti i controlli sono passati sull'estrazione remota.

| Controllo | Esito | Dettaglio |
|---|---|---|
| Inventario della consegna | **passato** | 331/331 file corrispondenti, 0 mancanti, 0 hash errati, 0 dimensioni errate, 0 file estranei |
| Prefisso del run manifest | **passato** | 5.019 → 6.420 byte, +1.401 byte solo in coda |
| Ricostruzione della valutazione (3 soglie) | **passato** | scostamento massimo `5.551e-17` su 16.582 confronti per soglia |
| Applicazione dei modelli congelati | **passato** | scostamento massimo `2.637e-15` (isotonica), altrimenti `≤ 5.551e-17` |
| Rigenerazione dello snapshot dei risultati | **passato** | `docs/results_summary.csv` e `docs/h1_decision.json` rigenerati byte-identici |

I dettagli per singolo blocco (etichette, benchmark, metriche, bootstrap a
blocchi di 20, blocchi esplorativi 10/40, diagnostiche di allerta, bin di rischio)
sono nei report JSON prodotti dagli script in `verification_output/`.

Lo scostamento non nullo nell'applicazione dei modelli non è una differenza
sostanziale: `RandomForest.predict_proba` non è deterministico al bit tra due
chiamate nella stessa sessione (circa `2.8e-17`) e la calibrazione isotonica
amplifica localmente questa variazione (pendenza locale fino a 838). Il risultato
è **equivalenza numerica** entro `1e-12`, non identità di file. Per questo motivo
non si dichiara alcuna identità byte per le probabilità riapplicate.

## 4. Catena di hash (valori stabili)

| Anello | SHA-256 |
|---|---|
| Archivio di consegna originale | `29989ACA386F649C29AF5E69FE6173128116F4D69938A6535BC682187C81C176` |
| Freeze manifest | `C19D4600…41E7D8` |
| Release record | `6FC68959…231F` |
| `test_features.csv` | `CBBAEE76…ACE9BFE` |
| Predizioni congelate (primary / -1,5% / -3%) | `805CB696…9951E5` / `D8EFA503…0E0356` / `9F6FCC83…E84412` |
| Evaluation run record | `213FE26C…F0D9` |
| `sp500.xls` | `CDF569FF…F58958` |
| `VIX_History.csv` | `89D2C4F6…B2F0B7` |

L'hash del commit finale e lo SHA-256 dell'archivio scaricato dal remoto sono
registrati nella ricevuta di pubblicazione **esterna** al repository. Non sono
inclusi qui per evitare un riferimento circolare: un file non può contenere
l'hash del commit che lo include.

## 5. Cosa questa verifica dimostra e cosa non dimostra

**Dimostra** che, partendo dall'archivio del commit pubblicato e da un ambiente
ricostruito dal lock file, i 331 file consegnati sono quelli dichiarati, i numeri
pubblicati si ricostruiscono entro le tolleranze dichiarate e i modelli salvati
producono le probabilità pubblicate senza alcun riaddestramento.

**Non dimostra** che ogni chiamata interna al fornitore del modello linguistico
sia stata registrata, né che l'isolamento del filesystem sia stato formalmente
provato. Un hash dimostra che un file non è cambiato dopo il congelamento; non
dimostra che gli esiti del test non siano mai stati visti. Questi limiti sono
descritti in [`../PROVENANCE.md`](../PROVENANCE.md).

## 6. Limiti residui

- La verifica è stata eseguita su Windows con `uv`; altri sistemi sono ammessi dal
  lock file ma non sono l'ambiente congelato.
- Le probabilità riapplicate sono equivalenti entro `1e-12`, non identiche al bit.
- L'hash del commit e dell'archivio remoto vivono solo nella ricevuta esterna.
- Il pacchetto non contiene gli esiti del test come input dell'analista: la
  valutazione indipendente resta del ricercatore.

## 7. Riepilogo dei risultati (invariato)

Al test primario (1.255 osservazioni, 40 eventi a -2%) Model 3 **non** supera
nessuno dei tre confronti primari: **H1 non è supportata** dal criterio
pre-specificato. Model 1 supera solo il confronto con la frequenza fissa. A
-1,5% (82 eventi) i miglioramenti puntuali di Model 3 non sono confermati dagli
intervalli bootstrap primari. A -3% (11 eventi) Model 3 è peggiore di tutti e tre
i benchmark, con intervalli interamente negativi. Questi esiti riguardano questa
procedura, queste soglie e questo campione; non costituiscono una prova generale
che il VIX non contenga informazione, né un'affermazione causale o di
redditività.
