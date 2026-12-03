AGENT B - REGISTRAZIONE E ARCHIVIAZIONE FINALE

Account: BELTRAMICV\carol. Aprire PowerShell come amministratore.
Estrarre tutto lo ZIP e mantenere insieme i file.
Eseguire close_agent_b.ps1 con il selettore fornito in chat.

Il passaggio verifica nuovamente freeze, probabilita', 87 file della valutazione
e input originali; copia i materiali in una nuova cartella agent_b_closeout.
I file originali del freeze e della valutazione restano invariati.

Unica modifica a un file esistente:
C:\Users\vixagent_b\vix-agent-b\results\agent_b\run_manifest.md
Viene aggiunta una nota di chiusura del ricercatore, con data effettiva.
Il file originale viene salvato come run_manifest_before_closeout.md;
il suo intero prefisso di byte viene verificato dopo l'aggiunta.
I precedenti stati PREPARATION o NOT STARTED restano istantanee storiche.

Cartella finale creata sotto:
C:\Users\carol\my-analysis\results\verification\agent_b_closeout_<timestamp>

Struttura della consegna:
- frozen: bundle originale, manifest, feature rilasciate e probabilita' congelate;
- evaluation: valutazione indipendente, input, script, log e diagnostiche;
- researcher_raw: copie identiche dei due raw per la riproduzione;
- documentation: report Word e riconciliazione finale indipendente;
- researcher_records: backup e aggiornamento del manifest.
Il delivery_inventory.csv riporta gli hash dei file raccolti.
Lo ZIP finale viene accompagnato da closeout_receipt.json con hash SHA256.
La ricevuta esterna documenta la creazione effettiva dell'archivio; il record
interno, prodotto prima della compressione, riporta correttamente ARCHIVE_PENDING.

Il report e' pronto per essere aggiunto alle fonti del progetto ChatGPT.
La riconciliazione e' descritta in agent_b_final_verification.json. Il relativo
script verify_agent_b_independently.py usa NumPy e scikit-learn soltanto per
ricalcolare metriche e intervalli, senza importare o addestrare modelli.
Esecuzione opzionale su copie dei file, con un nuovo percorso --output:
python verify_agent_b_independently.py --evaluation <cartella_evaluation>
  --sp500 <sp500.xls> --vix <VIX_History.csv> --test-features <test_features.csv>
  --archive <ZIP_della_valutazione> --output <nuovo_JSON_di_verifica>
Scrivere il comando su una sola riga in PowerShell.

Al termine allegare closeout_receipt.json alla chat.
Nessuna nuova analisi viene eseguita e nulla viene pubblicato su servizi esterni.
Se compare un errore, conservare i file e mandare l'output senza cancellare o
rieseguire. La registrazione contiene un marcatore per impedire duplicazioni.
