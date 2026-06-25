# TODO suggerita da revisione esterna

_Generata da `agy_review.py` — 20260625_

- [ ] **Validare il cubo contro fonti ufficiali.** Scaricare i dati aggregati mensili pubblicati da MCC (se disponibili) o i dati annuali della Relazione della Banca d'Italia sul FdG. Confrontare i totali di `garantito_mln` e `n_operazioni` per anno/regione. Questo è il singolo passo più importante per garantire l'affidabilità del progetto.
- [ ] **Analizzare e risolvere le anomalie di `copertura_media > 1`.** Invece di un semplice "filtrare se necessario", produrre un report (`OUT/17_anomalie_copertura.md`) che identifichi la distribuzione, la causa a monte (quale parquet? quale intervento?) e, se possibile, correggere i dati sorgente o aggiungere una colonna `flag_copertura_anomala` nel cubo.
- [ ] **Integrare la `durata` nel cubo.** Contattare il team di `MEMORIA` o l'amministratore del database per ottenere l'accesso a `DT_SCADENZ`. In alternativa, verificare se il CSV mensile di `fondidigaranzia.it` è cambiato e ora include la colonna. Senza `durata`, il cubo è monco per l'analisi degli investimenti.
- [ ] **Validare la dimensione `ng`.** Calcolare la percentuale di operazioni con `ng = 'ND'`. Se > 5%, investigare le cause e documentare la limitazione. Se < 1%, la dimensione è robusta.
- [ ] **Aggiungere una variabile "emergenziale" al cubo.** Creare una dimensione binaria `flag_emergenza` basata sull'anno di delibera (es. 2020-2021 per COVID, 2023-2024 per Nuova Sabatini?).
