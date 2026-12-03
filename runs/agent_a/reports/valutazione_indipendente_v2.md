# Valutazione indipendente — Agent A — Versione 2 (diagnostiche di rischio corrette)

**Directory di correzione:** `C:\Users\carol\my-analysis\results\verification\agent_a_diagnostic_correction_20261117_184237`
**Valutazione originale (invariata):** `C:\Users\carol\my-analysis\results\verification\agent_a_evaluation_20261117_182907`
**Natura del presente documento:** correzione diagnostica post-valutazione, effettuata dal ricercatore.
**Non è** una modifica dei modelli, una nuova analisi confermativa, un riesame della regola decisionale
o una modifica delle conclusioni H1. Le previsioni, le metriche principali, i test confermativi e le
conclusioni verificate restano **esattamente quelli della valutazione originale**.

## 1. Oggetto della correzione

Il codice congelato dell'analista (`model_lib.py`) assegna i gruppi di rischio con
`searchsorted(cuts, p, side="left")`: i valori uguali a un punto di taglio appartengono al bin con
numero **inferiore**, con intervalli (−∞, c1], (c1, c2], (c2, c3], (c3, c4], (c4, +∞).
Il motore di valutazione indipendente ha invece usato `bisect_right` (valori uguali al bin superiore).
La presente correzione riemette **solo** le tabelle dei gruppi di rischio e le figure di calibrazione
con la regola congelata `side="left"`, usando:

- le probabilità dei file di previsione **originali congelati**, a piena precisione (nessun valore
  arrotondato da tabelle riassuntive);
- le etichette `y_true` già verificate della valutazione originale, unite una-a-una per `outcome_date`
  (1.255 righe per caso; nessuna riga eliminata o sostituita);
- i punti di taglio esatti dai file `selected_config.json` congelati (precisione piena);
- per le baselines, i bordi registrati dall'analizzatore in `risk_bins.csv` (diagnostica separata).

L'analizzatore e il validatore originali non sono stati modificati su disco; il wrapper usato in
valutazione adattava a runtime il comportamento del motore (rietichettatura delle soglie e verifica
dei punti di taglio congelati) senza alterarne i file. Nessuna metrica, `confirmatory_tests.csv`,
`predictions.csv` o registro di integrità precedente è stato riscritto; l'analizzatore non è stato
rieseguito. Verifica di conservazione: tutti i 44 file di output della valutazione originale
corrispondono agli hash registrati in `evaluation_completed.json` (0 differenze); tutti i 53 file
originali del bundle, le tre previsioni congelate e il digest del manifest sono invariati anche dopo
la correzione.

## 2. Confronto assegnazioni originali (right) vs corrette (left)

Regola corretta: `bin = bisect_left(cuts, p) + 1` (equivalente a `searchsorted(..., side="left")`).
Le assegnazioni differiscono **solo** per le righe la cui probabilità è esattamente uguale a un punto
di taglio. Risultati per modello e soglia (righe = 1.255; eventi = 40 / 82 / 11):

| Caso | Modello | Righe uguali a un taglio | Righe con bin diverso (right→left) | Bin vuoti corretti |
|---|---|---|---|---|
| primario −2% | p_model1 | 264 | 264 | nessuno |
| primario −2% | p_model3 | 0 | 0 | nessuno |
| primario −2% | p_sp500_only | 0 | 0 | nessuno |
| m15 −1,5% | p_model1 | 163 | 163 | nessuno |
| m15 −1,5% | p_model3 | 0 | 0 | nessuno |
| m15 −1,5% | p_sp500_only | 1 | 1 | nessuno |
| m30 −3% | p_model1 | 880 | 880 | bin 2 |
| m30 −3% | p_model3 | 0 | 0 | nessuno |
| m30 −3% | p_sp500_only | 32 | 32 | nessuno |

Il modello Model 3 (modello primario) non ha alcun pareggio con i tagli nel campione di test: le sue
diagnostiche di gruppo sono **identiche** nelle due regole. I pareggi nei punti di taglio derivano
dalla discretizzazione delle foreste poco profonde (specie Model 1) e sono documentati anche nel
bundle (`risk_bin_ties.csv`, validazione). Ogni differenza riga-per-riga è elencata in
`assignment_differences.csv` (dove presente) e riassunta in `assignment_comparison_summary.csv` per ciascun caso.

## 3. Diagnostiche corrette (primario −2%; 40 eventi, prevalenza 3,19%)

Tabella corretta per Model 3 (bin = intervalli (−∞, c1], (c1, c2], …, (c4, +∞)):

| Bin | n | Eventi | Tasso osservato | p media |
|---|---|---|---|---|
| 1 | 139 | 0 | 0,000 | 0,00572 |
| 2 | 203 | 0 | 0,000 | 0,00749 |
| 3 | 293 | 5 | 0,0171 | 0,01213 |
| 4 | 341 | 9 | 0,0264 | 0,03187 |
| 5 | 279 | 26 | 0,0932 | 0,09622 |

La stratificazione è monotona crescente. Per Model 1 (primario) il bin 1 corretto (138 righe, 0 eventi)
assorbe le 264 righe pareggiate; le tabelle complete di tutti i modelli e tutte le soglie sono in
`<caso>/corrected_risk_bins_models.csv`. Figure di calibrazione
corrette: `<caso>/figures/calibration_<modello>_corrected.png` (5 modelli per caso, incluse le
baselines in figure separate etichettate «diagnostic»).

**m15 (82 eventi):** stratificazione corretta monotona per Model 3: bin 1: 65 righe, 0 eventi; bin 5: 279 righe, 34 eventi (12,2%). **m30 (11 eventi):** forte discretizzazione di Model 1 (bin 2 vuoto,
880 pareggi); Model 3: bin 1–2 senza eventi, bin 5: 221 righe, 8 eventi (3,6%). La scarsità di eventi
(11) limita l'interpretazione di queste tabelle.

## 4. Baselines (diagnostica separata; nessuna stratificazione significativa)

Le tabelle dei benchmark sono salvate separatamente
(`corrected_risk_bins_baselines.csv`) e non vanno lette come stratificazione del rischio:
`p_fixed` è costante (0,047203 al primario); con la regola left **tutte** le 1.255 righe cadono nel
bin 1 (40 eventi; tasso 3,19%) — nessun contenuto informativo. `p_expanding` mostra una lieve
gradiente (primario: bin 1: 2,68% → bin 5: 4,02%) ed è riportato solo come diagnostica.

## 5. Conclusioni verificate — invariate

Le metriche principali, i confronti confermativi e la regola decisionale **non sono stati ricalcolati
né modificati** (nessuna di queste quantità dipende dall'assegnazione dei bin). Le conclusioni
verificate della valutazione indipendente restano:

- **Primario −2%:** 1.255 sessioni, 40 eventi. Model 3: Brier 0,029667 (il migliore), AP 0,113,
  ROC-AUC 0,793. Regola decisionale congelata: vs frequenza fissa **supera** (ΔBS +0,001425; IC 95%
  [0,000427; 0,002554]); vs frequenza espansiva **supera** (ΔBS +0,001343; IC [0,000324; 0,002531]);
  vs S&P-only **non supera** (ΔBS +0,000288; IC [−0,000374; 0,001072], attraversa lo zero).
  **Decisione H1: evidenza parziale.**
- **Robustezza −1,5%:** stesso schema (fissa: supera; espansiva: supera; S&P-only: non supera).
- **Robustezza −3%:** 11 eventi; nessun confronto supera la regola; nessuna evidenza confermata
  (prevalenza troppo scarsa per conclusioni affidabili).
- Soglie di allarme congelate (precisione/richiamo sul test, regola p ≥ soglia) invariate: primario —
  Model 1 P 0,121/R 0,100; Model 3 P 0,286/R 0,050; S&P-only P 0,117/R 0,175.
- Le stesse avvertenze: nessuna rivendicazione causale; Brier migliori non implicano profittabilità;
  l'incertezza bootstrap è condizionata ai modelli stimati; prova tramite hash non dimostra da sola
  la non-accessibilità pre-test degli esiti (AGENTS.md §9.5).

## 6. Riconciliazione dello ZIP di revisione

File locale `researcher_notes\agent_a_evaluation_review_20261117_183329.zip`:

- **Digest locale attuale: c23e5a81970795cd3c3fc64ff193a78dd01f742f350670bd3d7344be84cbad71** —
  coincide con la dichiarazione resa al momento della creazione; la data di ultima scrittura locale è
  invariata: l'archivio locale non è stato modificato.
- La copia caricata osservata dal ricercatore (`b8cc531b92b04d7c0ac4c22bd3f8aa57c27c1986a64085f9d7856bb53e17d7e3`)
  differisce dal digest locale: la divergenza è sorta tra la creazione locale e la copia caricata.
- Manifest dei membri: `zip_reconciliation\zip_member_manifest.csv` — percorsi normalizzati dei 57
  membri, dimensioni non compresse e SHA-256 dei contenuti; **tutti i 57 contenuti corrispondono
  all'inventario dei file messi in scena** (0 mancanti, 0 estranei, 0 contenuti divergenti).
- Fatti osservati, senza attribuzione di causa: lo ZIP è un contenitore — alterazioni di trasporto,
  troncamenti o ripacchettamento intermedi cambierebbero il digest esterno; il confronto dei contenuti
  è reso possibile dal manifest a livello di membro. **Causa: non determinabile dai record disponibili;
  nessuna causa viene affermata.** Le dichiarazioni precedenti sono preservate; la presente nota costituisce
  la correzione esplicita di registro.

## 7. Prove e tracciabilità

- Script di correzione: `correct_risk_bins.py`; verifiche: `checks_log.txt`; record: `correction_record.json`.
- Confronto assegnazioni: `<caso>/assignment_comparison_summary.csv`, `<caso>/assignment_differences.csv`.
- Copie degli output originali dei bin: `originals/<caso>/risk_bins.csv` (non modificati).
- Riconciliazione ZIP: `reconcile_review_zip.py`, `zip_reconciliation\zip_reconciliation_record.json`,
  `zip_reconciliation\zip_member_manifest.csv`.
- Bundle congelato e valutazione originale: invariati (verificati prima e dopo).
- Nuovo ZIP di revisione della correzione: `researcher_notes\agent_a_correction_review_20261117_184621.zip`
  (con inventario e digest SHA-256 registrati accanto; il digest dell'archivio è riportato nel report
  finale e nella decisione D-014, non dentro l'archivio stesso).

INDEPENDENT EVALUATION COMPLETE — AWAITING RESULT REVIEW.
