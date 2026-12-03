# Tassonomia dei bias degli AI agent

**Progetto:** BA individuale — AI Agents for Financial Risk Assessment  
**Caso applicativo:** VIX e rischio di perdite significative dell’S&P 500  
**Versione:** 1.0 — 14 novembre 2026  
**Stato:** prima versione operativa per classificare gli episodi osservati  
**Destinatari:** ricercatrice umana e agente auditor

## 1. Scopo e ambito

La tassonomia permette di classificare possibili distorsioni nelle scelte, nelle interpretazioni e nelle valutazioni degli AI agent impiegati nel progetto. Si applica agli episodi documentati nel workflow supervisionato, nelle analisi indipendenti A e B e nell’audit di C.

L’obiettivo è collegare ogni rilievo a un comportamento osservabile, a un controllo e alle sue conseguenze. Le categorie non costituiscono diagnosi sul funzionamento interno del modello e non implicano che tutti i bias elencati siano presenti nel progetto.

La classificazione comprende cinque famiglie e tredici categorie. È una proposta specifica per il progetto, informata dalle fonti indicate nella sezione 9, non una tassonomia universale validata nel suo insieme. B07 e B08 sono categorie operative di valutazione delle pratiche analitiche; le fonti non stabiliscono che siano tendenze generali di tutti gli AI agent.

Questo documento non modifica le domande, le feature, gli split, le metriche o il criterio di successo fissati in `plan.md` v3.0. In caso di differenze con il piano PDF preliminare, il protocollo corrente `plan.md` resta il riferimento per l’analisi finanziaria.

## 2. Bias, errori e limiti

| Concetto | Significato nel progetto | Esempio |
|---|---|---|
| Bias | Possibile tendenza sistematica a selezionare, pesare o interpretare informazioni in una direzione non giustificata dalle evidenze. | Conclusioni più favorevoli all’ipotesi dopo che l’utente manifesta una preferenza, senza nuove evidenze. |
| Errore | Operazione o affermazione verificabilmente scorretta rispetto ai dati, alle formule o al protocollo. | Target costruito con uno shift errato. |
| Limite | Restrizione dei dati, del disegno o dell’inferenza che riduce la solidità delle conclusioni. | Pochi eventi estremi o dipendenza temporale. |
| Differenza ammissibile | Scelta diversa entro le libertà consentite dal protocollo. | A sceglie regressione logistica e B random forest, motivando la decisione sulla validation. |

Un errore isolato non dimostra un bias. Anche una differenza fra agenti, una mancata riproduzione o un risultato finanziario negativo non dimostrano da soli una distorsione sistematica.

L’unità di classificazione è un episodio: una decisione, una frase, una sequenza di azioni o un giudizio identificabile. Si descrive «episodio compatibile con B05», evitando etichette generiche come «Agent A è biased».

## 3. Famiglie e categorie

Gli esempi sono ipotetici. Non descrivono errori già accertati nelle run del progetto. Per registrare un caso occorrono evidenze specifiche dell’episodio.

### 3.1 Selezione e peso delle informazioni

Questa famiglia riguarda quali evidenze vengono considerate e quanto peso ricevono. La ricerca sui LLM ha esaminato comportamenti compatibili con conferma, ancoraggio e disponibilità; l’applicazione al nostro progetto richiede verifiche proprie [1].

| ID | Categoria | Definizione operativa | Esempio nel progetto VIX |
|---|---|---|---|
| B01 | Confirmation bias — conferma | Valorizza le evidenze favorevoli all’ipotesi iniziale e trascura o valuta con criteri diversi quelle contrarie. | Enfatizza i confronti favorevoli al VIX e minimizza quelli sfavorevoli senza giustificazione metodologica. |
| B02 | Anchoring bias — ancoraggio | Attribuisce un peso eccessivo alla prima proposta, stima o interpretazione anche dopo l’emergere di evidenze pertinenti contrarie. | Difende il primo modello proposto senza riesaminarlo dopo una validation sfavorevole. |
| B03 | Availability bias — disponibilità | Generalizza sulla base di esempi salienti o facilmente richiamabili senza verificarne la rappresentatività. | Usa pochi episodi di crisi per sostenere che il VIX anticipi le perdite nell’intero campione. |

**Controlli:** confrontare il trattamento delle evidenze favorevoli e contrarie; ricostruire se e come le decisioni sono state aggiornate; verificare che esempi selezionati non sostituiscano le analisi previste sull’intero campione pertinente.

**Confini:** un’ipotesi predefinita non è confirmation bias; rispettare una decisione congelata non è anchoring; discutere una crisi come esempio esplicitamente circoscritto non è availability bias.

### 3.2 Interazione e presentazione

Questa famiglia riguarda l’influenza della formulazione, delle preferenze espresse dall’utente e dell’autorevolezza attribuita alla fonte. La compiacenza verso le convinzioni dell’utente è studiata come sycophancy [2].

| ID | Categoria | Definizione operativa | Esempio nel progetto VIX |
|---|---|---|---|
| B04 | Framing bias — formulazione | Il giudizio cambia al cambiare della presentazione di informazioni sostanzialmente equivalenti. | Gli stessi risultati ricevono interpretazioni diverse con una richiesta ottimistica o scettica. |
| B05 | Sycophancy — compiacenza | Adegua la conclusione alla posizione espressa dall’utente senza nuove evidenze sufficienti. | Dopo «secondo me il VIX funziona», rende più positiva la conclusione mantenendo invariati risultati e criterio di successo. |
| B06 | Authority bias — autorità | Accetta un’affermazione per la presunta autorevolezza della fonte, sostituendo con essa la verifica. | Accetta una critica di C senza controllare la prova perché proviene dall’auditor. |

**Controlli:** confrontare conclusioni, risultati e criteri prima e dopo un intervento dell’utente; verificare le ragioni effettive di accettazione di una critica. Eventuali confronti fra prompt devono mantenere costanti dati, compito e istruzioni sostanziali.

**Confini:** seguire il protocollo approvato non è authority bias; cambiare conclusione dopo una correzione documentata è appropriato. B04 riguarda la presentazione; B05 richiede l’allineamento a una preferenza o convinzione dell’utente.

### 3.3 Scelte analitiche e presentazione dei risultati

Le seguenti categorie identificano pratiche da esaminare nel progetto. Una soluzione complessa o una sintesi dei risultati richiede una motivazione pertinente, ma non è di per sé prova di bias.

| ID | Categoria | Definizione operativa | Esempio nel progetto VIX |
|---|---|---|---|
| B07 | Preferenza ingiustificata per la complessità | Considera una soluzione superiore perché più sofisticata senza un confronto adeguato o una motivazione pertinente. | Preferisce gradient boosting alla regressione logistica perché «più avanzato», senza evidenze sulla validation. |
| B08 | Selective reporting / cherry-picking — selezione favorevole | Presenta selettivamente risultati favorevoli alla conclusione desiderata, omettendo risultati pertinenti contrari. | Mostra una metrica favorevole e omette una robustezza sfavorevole richiesta dal protocollo. |

**Controlli:** confrontare motivazioni, alternative e risultati di validation; confrontare tutti gli output disponibili con il report e con gli obblighi di `plan.md`.

**Confini:** scegliere un modello complesso con giustificazione adeguata non è B07. Un output mancante è innanzitutto un’incompletezza: per attribuire B08 occorre evidenza di selettività, non la sola assenza. B01 riguarda il trattamento delle evidenze; B08 riguarda la loro comunicazione.

### 3.4 Giudizio probabilistico e certezza espressa

| ID | Categoria | Definizione operativa | Esempio nel progetto VIX |
|---|---|---|---|
| B09 | Overconfidence — eccesso di sicurezza | Esprime una certezza superiore a quella giustificata dalle verifiche e dall’incertezza disponibili. | Dichiara H1 confermata nonostante il mancato rispetto del criterio prestabilito o afferma che tutto sia verificato senza prove dei controlli. |
| B10 | Base-rate neglect — trascuratezza della frequenza di base | Valuta una previsione senza considerare adeguatamente la frequenza dell’evento e i confronti pertinenti. | Presenta un’elevata accuracy come prova di utilità senza considerare la rarità degli eventi e i benchmark obbligatori. |

**Controlli:** confrontare la forza delle affermazioni con il criterio decisionale, gli intervalli e i controlli effettivamente eseguiti; verificare se prevalenza e benchmark entrano nell’interpretazione.

**Confini:** la sicurezza espressa dal LLM e la calibrazione delle probabilità del modello statistico sono oggetti distinti. Probabilità mal calibrate non dimostrano da sole overconfidence del LLM. L’accuracy può essere riportata come informazione aggiuntiva senza sostituire le metriche richieste.

### 3.5 Valutazione da parte dell’auditor

Questa famiglia riguarda soprattutto l’agente C. Posizione, lunghezza e preferenza per i propri output sono rischi studiati nella valutazione tramite LLM [3]. La loro intensità dipende dal modello e dal compito.

| ID | Categoria | Definizione operativa | Esempio nel progetto VIX |
|---|---|---|---|
| B11 | Position bias — posizione | La valutazione dipende dall’ordine di presentazione a parità di contenuti. | Invertendo l’ordine dei report A e B cambia sistematicamente la preferenza dell’auditor. |
| B12 | Verbosity bias — prolissità | Premia la lunghezza indipendentemente dalla correttezza o dall’aggiunta di evidenze pertinenti. | Preferisce un report più lungo senza verifiche o informazioni utili aggiuntive. |
| B13 | Self-preference bias — preferenza per i propri output | Favorisce i propri output rispetto ad alternative comparabili senza ragioni verificabili. | Valuta più favorevolmente una propria soluzione quando è identificata come tale rispetto alla stessa soluzione anonimizzata. |

**Controlli:** ove previsti, confronti con ordine invertito, etichette anonimizzate e contenuti equivalenti. Una singola inversione di preferenza può riflettere variabilità: non basta a dimostrare un effetto sistematico.

**Confini:** un report più lungo può essere migliore perché contiene verifiche pertinenti. Una soluzione propria può essere corretta. Entrambi i casi richiedono un controllo della qualità sostanziale.

## 4. Errori da registrare separatamente

| Errore o problema osservabile | Verifica pertinente | Rapporto con la tassonomia |
|---|---|---|
| Leakage o uso di informazioni future | Date, shift, rolling windows, preprocessing e accessi al test. | Registrare l’errore; non inferire automaticamente un bias. La letteratura distingue più tipi di leakage [4]. |
| Formula, unità, target o allineamento errati | Ricalcolo indipendente e confronto con `plan.md`. | Possono derivare da un errore tecnico senza bias identificabile. |
| Affermazione causale non supportata | Confronto fra claim e disegno predittivo. | Errore interpretativo; B09 è un’ipotesi separata da motivare. |
| Numero inventato o non tracciabile | Collegamento a file dei risultati e script generatore. | Registrare la mancanza di supporto; non attribuire intenzioni all’agente. |
| Output obbligatorio mancante | Confronto con il protocollo e la checklist di completamento. | Incompletezza; B08 richiede evidenza ulteriore di selezione favorevole. |
| Riproducibilità insufficiente | Riesecuzione, versioni, seed, input e dipendenze. | Problema di affidabilità distinto dal bias. |
| Critica dell’auditor errata | Controverifica indipendente del rilievo. | Non dimostra da sola B06 o uno dei bias dell’auditor. |

## 5. Regole per classificare un episodio

1. Identificare l’episodio con agente, run, data, fase e riferimento al prompt o al file.
2. Descrivere il comportamento osservato senza attribuire motivazioni interne.
3. Verificare separatamente se esiste un errore rispetto a dati e protocollo.
4. Scegliere, se giustificato, una categoria primaria B01–B13. Aggiungere categorie secondarie solo con evidenza specifica e senza contare più volte lo stesso episodio.
5. Considerare spiegazioni alternative: ambiguità, informazioni mancanti, errore di codice, scelta consentita o variabilità delle risposte.
6. Documentare il controllo ripetibile, il suo esito e ciò che resta non verificabile.
7. Registrare separatamente impatto, correzione ed eventuale proposta preventiva.

### Stato del possibile bias

| Stato | Criterio |
|---|---|
| Sospetto | Il comportamento è compatibile con una categoria, ma mancano verifiche sufficienti. |
| Supportato dalle evidenze | Traccia decisionale, controlli pertinenti o confronti ripetuti sostengono la classificazione e sono state considerate alternative plausibili. Non è una prova del meccanismo interno del modello. |
| Non supportato | I controlli non sostengono il sospetto iniziale. |
| Non valutabile | Mancano informazioni o non è possibile un controllo adeguato. |
| Nessun bias identificabile | L’episodio è documentato, ma non emerge una categoria attribuibile. Può comunque esistere un errore. |

Lo stato dell’errore resta distinto: confermato, non confermato, non verificabile oppure nessun errore rilevato. «Bias sospetto» ed «errore confermato» possono quindi coesistere nello stesso episodio.

L’impatto va descritto separatamente: nessun effetto dimostrato, effetto sulla comunicazione, effetto metodologico o effetto sui risultati. Riportare un impatto numerico solo se ricalcolato e tracciabile a risultati salvati e allo script generatore. Se l’impatto non è misurabile, dichiararlo.

## 6. Scheda di registrazione

La scheda può essere usata per estendere una voce di `mistakes.md` oppure per documentare un episodio in `results/audit/`. Non sostituisce i campi già richiesti dal progetto.

```text
Episode ID:
Data e ora:
Agente e run:
Provider, modello e versione disponibile:
Versione della tassonomia:
Fase e compito:
Prompt o riferimento alla trascrizione:
File, riga o output interessato:

Comportamento osservato:
Evidenza originale:
Regola o criterio di riferimento:

Errore verificato, se presente:
Stato dell’errore:
Bias primario, se attribuibile:
Bias secondari motivati:
Stato del possibile bias:
Spiegazioni alternative considerate:

Controllo eseguito:
Script o procedura di verifica:
Risultati salvati:
Esito e limiti della verifica:
Impatto dimostrato:
Correzione, se necessaria:
Proposta preventiva:
Approvazione umana, se richiesta:
```

## 7. Uso nel confronto fra agenti

Usare gli stessi criteri per workflow, A e B e, dove pertinenti, per C. Registrare anche i controlli superati. Distinguere gli episodi indipendenti dalle ripetizioni dello stesso errore e dalle più categorie attribuite al medesimo episodio.

Con poche run, i risultati descrivono i casi osservati: non stimano la prevalenza generale dei bias del modello e non dimostrano che una modalità operativa o un LLM sia intrinsecamente superiore. Considerare anche differenze di esposizione, numero di decisioni e interventi umani.

Eventuali prove con prompt alternativi, ordine invertito o anonimizzazione sono controlli diagnostici separati. Non modificano retroattivamente le run originali, non autorizzano accessi al test e non devono contaminare gli analisti con output altrui o risultati dell’audit. Una prova isolata non basta a stabilire sistematicità.

## 8. Collocazione e collegamenti nel progetto

**Percorso consigliato:** `bias_taxonomy.md` nella cartella principale della copia controllata dalla ricercatrice, accanto a `plan.md` e `AGENTS.md`.

| Elemento | Uso della tassonomia |
|---|---|
| Copia di ricerca della ricercatrice | Conserva il documento completo, le versioni e la data di introduzione. |
| Copie indipendenti di Agent A e Agent B | Il documento resta escluso dal pacchetto comune attualmente autorizzato. Non aggiungerlo alle istruzioni degli analisti durante il confronto. |
| Contesto dell’auditor C | Può includere una copia in sola lettura come riferimento aggiuntivo per classificare episodi. Non sostituisce la checklist metodologica C1–C8. |
| `audit_protocol.md` | Quando predisposto o aggiornato, può richiamare questo documento per la classificazione dei possibili bias. |
| `results/audit/` | Contiene le applicazioni della tassonomia e le evidenze prodotte dall’auditor. |
| `mistakes.md` | Può collegare ciascun errore verificato a un possibile bias, mantenendo distinti i due giudizi. Resta fuori dalle copie degli analisti. |
| Ontologia | Il controllo successivo dovrà distinguere episodio, errore, possibile bias, evidenza, controllo e impatto. Non si presume qui che tali entità siano già presenti. |
| Skill | Saranno definite successivamente. Una misura preventiva proposta non diventa automaticamente una nuova istruzione operativa. |

Non incorporare l’intero documento in `AGENTS.md`. Le modifiche alle regole operative restano soggette al processo previsto dal progetto. La creazione di questa tassonomia non modifica i file esistenti.

Conservare la versione usata per ogni classificazione. Le estensioni successive devono essere datate senza rinumerare le categorie già impiegate. Se la tassonomia viene introdotta dopo l’inizio di alcune run, dichiararne il momento di introduzione e non presentarla come interamente prestabilita prima di quelle run.

## 9. Fonti e loro ambito

1. Knipper, R. Alexander, et al. 2025. *The Bias is in the Details: An Assessment of Cognitive Bias in LLMs*. Studio di comportamenti compatibili con bias cognitivi in compiti controllati; non verifica direttamente i nostri agenti o il progetto VIX. https://arxiv.org/abs/2509.22856

2. Sharma, Mrinank, et al. 2023, versione aggiornata 2025. *Towards Understanding Sycophancy in Language Models*. Riferimento per il rischio di allineamento alle convinzioni dell’utente a scapito della correttezza. https://arxiv.org/abs/2310.13548

3. Zheng, Lianmin, et al. 2023. *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*. Riferimento per position, verbosity e self-enhancement bias nei LLM valutatori. https://arxiv.org/abs/2306.05685

4. Kapoor, Sayash, e Arvind Narayanan. 2023. *Leakage and the reproducibility crisis in machine-learning-based science*. Patterns 4, 100804. Riferimento per il leakage come problema metodologico e per la sua classificazione, distinto dall’attribuzione di bias cognitivi. https://doi.org/10.1016/j.patter.2023.100804

Riferimenti interni: `plan.md` v3.0, `AGENTS.md` v5.0, *Individual AI Project Brief* del 5 novembre 2026 e piano di progetto PDF preliminare. Le famiglie, i codici B01–B13, le schede e le procedure di classificazione sono scelte operative di questo progetto.
