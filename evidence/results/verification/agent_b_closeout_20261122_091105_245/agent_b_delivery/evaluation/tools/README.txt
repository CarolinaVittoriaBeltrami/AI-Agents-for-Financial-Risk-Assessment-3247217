AGENT B - VALUTAZIONE INDIPENDENTE

Account: BELTRAMICV\carol. Aprire Windows PowerShell come amministratore.
Estrarre tutto lo ZIP in una nuova cartella del profilo carol.
Tenere i cinque file del kit nella stessa cartella.
Avviare run_agent_b_evaluation.ps1 con il comando fornito in chat.
Non scegliere evaluate_agent_b.py: e' il modulo usato automaticamente dal launcher.

Il launcher verifica il freeze del 19 novembre 2026, i tre CSV di probabilita',
gli input originali, le versioni Python e dei pacchetti e i due script condivisi.
Usa una nuova cartella:
C:\Users\carol\my-analysis\results\verification\agent_b_evaluation_<timestamp>
Non modifica i file del freeze o del progetto originale. Non usa modelli joblib,
non addestra, non calibra, non seleziona modelli e non modifica soglie.

Soglie: -2% primaria; -1,5% e -3% come robustezze predefinite.
Target inclusivo: rendimento della successiva seduta S&P <= soglia.
Il motore condiviso ricostruisce etichette, campione e frequenze dai dati raw.
Il wrapper adatta le etichette a runtime senza modificare il motore su disco.
Per i tre modelli usa i punti di taglio JSON esatti congelati su validation;
la regola sui pareggi e' bisect_right, come searchsorted(side='right').
Verifica anche le assegnazioni per riga gia' prodotte prima della valutazione.
I gruppi dei due benchmark sono calcolati dalla validation dal motore condiviso.

Output per primary, thr_1p5 e thr_3p0:
- predictions.csv con etichette e benchmark expanding ricostruiti;
- metrics.csv e confirmatory_tests.csv (bootstrap primario a blocchi 20);
- risk_bins.csv e cinque figure di calibrazione;
- alert_diagnostics.csv alle soglie di allarme congelate;
- bootstrap_exploratory.csv (blocchi 10 e 40; non cambiano il criterio primario);
- registri di verifica e provenienza.
Bootstrap: 2.000 ricampionamenti, seed 20595.

I CSV originali predictions_frozen.csv restano la fonte autorevole per le
probabilita' a piena precisione. Il CSV del motore condiviso usa 16 cifre
significative; metriche e gruppi sono calcolati prima di tale formattazione.

I registri copiati dal freeze sono istantanee storiche: possono ancora riportare
test non rilasciato o valutazione non iniziata. Lo stato successivo si trova nel
nuovo evaluation_run_record.json; le istantanee originali non vengono riscritte.

Al termine il launcher crea automaticamente uno ZIP *_review.zip. Caricarlo
nella chat per la verifica dei risultati prima della relazione finale.
Se appare un errore, conservare la cartella e mandare l'output. Non cancellare
risultati e non modificare modelli in risposta alle performance test.

Attribuzione: adattatore e launcher sono strumenti del ricercatore, preparati
con assistenza ChatGPT dopo il congelamento di Agent B; non sono sviluppo
autonomo dell'analista e non vanno attribuiti ad Agent B.

Verifica del kit: verification_summary.json documenta 15 controlli superati,
inclusi tre test integrati con periodo test sintetico aggiunto ai soli storici
ristretti fino al 2020. Nessun esito del test reale e' stato usato per questi
controlli. Il launcher PowerShell e' stato revisionato staticamente; la sua
esecuzione Windows va confermata tramite i log sul PC del ricercatore.
