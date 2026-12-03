# Ricevuta di pubblicazione — Agent B

**Emessa:** 2026-11-22T09:10:00Z
**Sessione di verifica:** `results/verification/agent_b_publication_20261122_092127_287/`
**Ambito:** pubblicazione del pacchetto Agent B su repository privato e verifica
eseguita sull'archivio scaricato dal remoto.

---

## 1. Repository

| Campo | Valore |
|---|---|
| Nome completo | `CarolinaVittoriaBeltrami/vix-agent-b-autonomous` |
| URL | https://github.com/CarolinaVittoriaBeltrami/vix-agent-b-autonomous |
| Visibilità | **privata** (API: `private = true`, `visibility = private`) |
| Branch di default | `main` |
| Branch pubblicato | `main` |

## 2. Commit finale

```
30a97c7344ce2a75e931f88b807d14826004e46c
```

- Abbreviazione: `30a97c7`
- Data commit (UTC): 2026-11-22T09:08:08Z
- Messaggio: *Document publication and remote verification of the Agent B package*
- Commit padre: `2a9b9a607e26a180a52968dd4f4dfa46c93adcb0`
- Nessun amend, nessun rebase, nessun force-push: la cronologia è additiva.

## 3. File tracciati

| Misura | Valore |
|---|---|
| `git ls-files` | **348** |
| File nell'archivio remoto estratto | **348** |

Composizione: 331 file di consegna + `delivery_inventory.csv` + 5 script di
verifica + 4 file in `docs/` + 7 file di radice.

## 4. Archivio remoto verificato

| Campo | Valore |
|---|---|
| Sorgente | zipball GitHub del commit finale |
| File locale | `remote/repo_30a97c7344ce2a75e931f88b807d14826004e46c.zip` |
| Dimensione | 12.359.096 byte |
| SHA-256 | `CAD3060E88176AC609466C6BA7B00D6FE40F9D8E687ACFBA5C19C312DF2C29A4` |
| Estrazione | `C:\abrem2\CarolinaVittoriaBeltrami-vix-agent-b-autonomous-30a97c7...` |
| File estratti | 348 |

## 5. Ambiente ricostruito

`uv sync --frozen --python 3.12.16` ha risolto esattamente le versioni del lock:
Python 3.12.16, numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2,
statsmodels 0.15.0, scipy 1.18.1, joblib 1.6.0.

## 6. Esiti della verifica (tutti superati)

| Controllo | Script | Esito | Dettaglio |
|---|---|---|---|
| Inventario consegna | `scripts/verify_delivery.py` | **passato** | 331/331; 0 mancanti, 0 hash errati, 0 file estranei |
| Prefisso run manifest | idem | **passato** | 5.019 → 6.420 byte (+1.401 solo in coda) |
| Riproduzione valutazione | `scripts/reproduce_evaluation.py` | **passato** | 3 soglie; scostamento massimo `5.551e-17` |
| Applicazione modelli congelati | `scripts/apply_frozen_models.py` | **passato** | 7.531 confronti; massimo `2.637e-15` (tolleranza `1e-12`) |
| Snapshot risultati | `scripts/summarise_results.py` | **passato** | CSV e JSON rigenerati byte-identici |

Esito della regola pre-specificata, riconfermato: Model 3 **non** supera nessuno
dei tre confronti primari (`matches delivered: True`) in tutte e tre le soglie.

## 7. Risultati principali (invariati)

- Primario (-2%): 1.255 osservazioni di test, 40 eventi. Model 3 passa 0/3
  confronti primari → **H1 non supportata**. Model 1 supera solo la frequenza fissa.
- -1,5%: 82 eventi. Miglioramenti puntuali di Model 3 non confermati dagli
  intervalli bootstrap primari.
- -3%: 11 eventi. Model 3 peggiore di tutti e tre i benchmark, intervalli
  interamente negativi. Risultato dominato dalla rarefazione degli eventi.

## 8. Limiti

1. Un hash dimostra che un file non è cambiato dopo il congelamento; non dimostra
   che gli esiti del test non siano mai stati visti.
2. Non è dimostrato che ogni chiamata interna al fornitore del modello linguistico
   sia stata registrata.
3. L'isolamento completo del filesystem tra workspace non è formalmente provato.
4. Le probabilità riapplicate sono equivalenti entro `1e-12`, non identiche al bit.
5. La verifica è stata eseguita su Windows con `uv`.
6. Nessuna affermazione causale, di redditività o di assenza generale di
   informazione nel VIX.

## 9. Log della sessione

```
results/verification/agent_b_publication_20261122_092127_287/
  publication_receipt.md          <- questo file
  publication_receipt.json        <- versione leggibile da macchina
  logs/                           <- log locali, inventario, generatore del .docx
  repro_local/                    <- verifica sulla copia di lavoro
  remote/                         <- archivio e log del commit 2a9b9a6
  remote/final_30a97c7/           <- archivio e log del commit finale
```
