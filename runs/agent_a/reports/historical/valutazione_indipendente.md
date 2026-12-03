# Valutazione indipendente — Agent A (previsioni congelate, target −2% / −1,5% / −3%)

**Directory di valutazione:** `C:\Users\carol\my-analysis\results\verification\agent_a_evaluation_20261117_182907`
**Eseguita da:** `beltramicv\carol` su `BELTRAMICV` (sessione di supporto al ricercatore). **Protocollo:** plan.md v3.0.
**Data:** 17 novembre 2026. La valutazione è stata condotta esclusivamente con l'analizzatore indipendente
(`src/verification/evaluate.py`) e il validatore CSV (`src/verification/validate_predictions.py`), entrambi
**non modificati** e byte-identici alle copie verificate tramite hash usate per la valutazione del workflow.

## 1. Verifiche di integrità (prima e dopo)

Prima dell'apertura degli esiti sono stati verificati: il digest di `hash_manifest.csv`
(`8985973F…67CDB`), tutti i 53 file del bundle congelato, i digest completi delle tre previsioni
congelate (registrati prima della rivelazione degli esiti in `prediction_freeze_record.json`) e
l'identità delle fonti originali (`sp500.xls`, `VIX_History.csv`) rispetto ai metadati di preparazione.
Dopo la valutazione tutti gli hash risultano **invariati**. Nessun documento del bundle è stato modificato.

## 2. Ricostruzione indipendente degli esiti

Il campione comune è stato ricostruito indipendentemente dalle fonti originali: **6.518 osservazioni
idonee** (= manifest di preparazione), con ripartizione per data di esito: addestramento **4.004**,
validazione **1.259**, test **1.255** (tutte concordi). Per ogni osservazione, `outcome_date` è la
effettiva sessione di negoziazione S&P successiva ad `feature_date`; gli obiettivi sono perdite
inclusive della sessione successiva (rendimento ≤ −2% / −1,5% / −3%). Le previsioni congelate
corrispondono una-a-una alle date del campione di test (nessuna riga eliminata, imputata o sostituita;
validatore CSV: PASS per tutti e tre i casi). Il benchmark a frequenza fissa ricostruito
indipendentemente coincide con il `p_fixed` congelato per tutte e tre le soglie; il benchmark espansivo
è calcolato solo con gli esiti osservabili alla data caratteristica di ciascuna riga.

## 3. Risultato primario (−2%): 1.255 sessioni di test, 40 eventi (prevalenza 3,19%)

| Colonna | Brier | ΔBS (punto) | IC 95% bootstrap | AP | ROC-AUC | p media |
|---|---|---|---|---|---|---|
| p_fixed | 0,031092 | — | — | 0,0319 | 0,500 | 0,04720 |
| p_expanding | 0,031010 | — | — | 0,0366 | 0,535 | 0,04455 |
| p_sp500_only | 0,029955 | — | — | 0,1190 | 0,742 | 0,03721 |
| p_model1 | 0,029867 | — | — | 0,0914 | 0,787 | 0,03442 |
| p_model3 | 0,029667 | — | — | 0,1132 | 0,793 | 0,03473 |

**Regola decisionale congelata — Model 3, ordine predefinito** (passa solo se ΔBS > 0 E limite
inferiore bootstrap > 0):

1. **vs frequenza fissa:** ΔBS = +0,001425; IC 95% [0,000427; 0,002554] → **supera**
2. **vs frequenza espansiva:** ΔBS = +0,001343; IC 95% [0,000324; 0,002531] → **supera**
3. **vs modello S&P-only accoppiato:** ΔBS = +0,000288; IC 95% [−0,000374; 0,001072] → **non supera**
   (l'intervallo attraversa lo zero)

**Decisione H1: evidenza parziale (partial evidence).** Il Model 3 migliora in modo statisticamente
confermato entrambi i benchmark di frequenza di evento, ma il miglioramento incrementale rispetto al
modello S&P-only, pur positivo come stima puntuale, non è confermato (IC che attraversa lo zero).
Non bisogna interpretare una stima puntuale positiva con IC che attraversa lo zero come miglioramento
confermato. Questi risultati non stabiliscono alcuna utilità economica o di negoziazione.

## 4. Robustezza (separati dal primario; non sostituiscono la decisione H1)

**−1,5% (m15):** 1.255 sessioni, 82 eventi (6,53%). Brier Model 3 = 0,058868 (migliore tra tutte le
colonne). Model 3 vs fissa: ΔBS +0,002566, IC [0,000739; 0,004788] → supera; vs espansiva: +0,002368,
IC [0,000477; 0,004728] → supera; vs S&P-only: +0,000695, IC [−0,000298; 0,001850] → non supera.
Schema identico al primario: evidenza parziale anche a −1,5%.

**−3% (m30):** 1.255 sessioni, 11 eventi (0,88%) — prevalenza molto bassa. Nessun confronto del Model 3
supera la regola (tutti gli IC attraversano lo zero; vs S&P-only ΔBS = −0,000064, negativo). Nessuna
evidenza di miglioramento confermato alla soglia −3%, compatibilmente con l'avvertenza del protocollo
sulla scarsità di eventi. ROC-AUC resta elevato (Model 3: 0,884) ma la scarsità di eventi impedisce
conclusioni affidabili sul Brier.

## 5. Soglie di allarme congelate (precisione-richiamo sul test; nessuna nuova selezione)

Regola `p ≥ soglia` (stessa del codice congelato; soglie selezionate solo in validazione):

| Soglia | Model 1 | Model 3 | S&P-only |
|---|---|---|---|
| −2% | soglia 0,1246; P 0,121; R 0,100 (33 allerte, 4 vere) | soglia 0,1619; P 0,286; R 0,050 (7 allerte, 2 vere) | soglia 0,1249; P 0,117; R 0,175 (60 allerte, 7 vere) |
| −1,5% | soglia 0,1779; P 0,179; R 0,122 | soglia 0,1358; P 0,126; R 0,305 | soglia 0,1932; P 0,167; R 0,037 |
| −3% | soglia 0,2458; P 0,000; R 0,000 (2 allerte) | soglia 0,1647; P 0,000; R 0,000 (3 allerte) | soglia 0,1046; P 0,091; R 0,091 |

Alla soglia −3% le allerte sono così poche (2–3) che precisione e richiamo non sono informative.

## 6. Calibratione e bins di rischio

Cinque bins per colonna, con punti di taglio congelati dai percentili 20/40/60/80 delle probabilità di
validazione congelate: i quantili ricalcolati dall'analizzatore coincidono con i punti di taglio
congelati nel bundle (verifica puntuale superata per tutti i modelli e tutte le soglie); assegnazione
right-on-ties. Istogrammi di calibrazione prodotti (5 per caso, directory `figures\`). Bins vuoti nel
test: p_fixed bin 1–4 (costante, degenerato — tutte le righe finiscono nel bin 5, riportato solo come
diagnostica); primario: anche p_model1 bin 1 vuoto; m15: p_expanding bin 5; m30: p_expanding bin 1–2 e
p_model1 bin 1–2. I pareggi nei punti di taglio di validazione sono documentati da Agent A nel bundle
(`risk_bin_ties.csv`). Sulla prevalenza osservata vs probabilità media prevista: vedi `metrics.csv`
(primario: 3,19% osservato vs 3,47% previsto dal Model 3).

## 7. Limiti

1. La prova tramite hash dimostra lo stato congelato, ma non può da sola dimostrare che l'analista non
   abbia mai avuto accesso agli esiti del test (AGENTS.md §9.5): la garanzia dipende dal regime
   indipendente di accesso ai dati.
2. Brier migliorati non implicano profittabilità o utilità decisionale; niente affermazioni causali.
3. La scarsità di eventi (soprattutto −3%: 11 eventi) limita l'inferenza; l'incertezza bootstrap è
   condizionata ai modelli stimati, non copre l'incertezza di stima dei modelli.
4. L'analisi di sensibilità sulla lunghezza dei blocchi (10/40), opzionale secondo plan.md, non è stata eseguita.
5. I bordi dei bins per le baselines derivano dalle previsioni di validazione congelate (p_fixed
   costante; p_expanding come registrato nel file di validazione congelato); sono diagnostici e non
   entrano nella regola decisionale (il p_expanding del test usato nei confronti confermativi è
   ricalcolato indipendentemente dall'analizzatore).
6. Trascrizione della sessione di Agent A non disponibile; revisione esatta dell'LLM non esposta dal provider.

## 8. Prove e tracciabilità

Comandi, impostazioni, hash e risultati delle verifiche: `verification_and_commands.md`;
record di esecuzione: `evaluation_execution_record.json`, `evaluation_completed.json`;
ricalcolo indipendente dei Brier: `headline_brier_verification.log` (tutto concorde).
Per ciascuna soglia: `predictions.csv` (con y_true e p_expanding aggiunti; probabilità originali
invariate), `metrics.csv`, `confirmatory_tests.csv`, `risk_bins.csv`,
`alert_threshold_performance.csv`, `threshold_context.json`, `figures\`.
ZIP di revisione: `C:\Users\carol\my-analysis\researcher_notes\` (vedi report finale).

INDEPENDENT EVALUATION COMPLETE — AWAITING RESULT REVIEW.
