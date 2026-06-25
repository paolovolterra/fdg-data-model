---
project: 20260618_FdgDataModel
week: 2026W25
date: 20260625
model: claude-sonnet-4-6
---

Certamente. Ecco la revisione critica e costruttiva del progetto **20260618_FdgDataModel** basata sul lavoro della settimana 2026W25.

---

### 1. Valutazione metodologica

La metodologia è solida nella sua esecuzione tecnica (pulizia, aggregazione, documentazione), ma presenta alcune lacune e assunzioni non verificate che rappresentano rischi di errore sistematico.

- **Assunzione non verificata: `div2` come proxy di settore.** La scelta di usare `LEFT(ATECO,2)` come unica dimensione settoriale è pragmatica, ma non è stata validata contro la domanda di business. La domanda chiave del paper Assonime è se le garanzie abbiano finanziato investimenti reali. `div2` (es. "C" per manifatturiero, "G" per commercio) è troppo aggregato per distinguere, ad esempio, un investimento in macchinari (C28) da un'attività di commercio all'ingrosso (G46). Si rischia di perdere il segnale più importante. **Rischio:** il cubo risponde a domande generiche ("quante SRL in Lombardia?") ma non a quelle specifiche del progetto di ricerca che lo ha generato.

- **Lacuna: assenza di validazione incrociata con fonti esterne.** Il cubo è stato costruito e verificato internamente (shape, totali), ma non è stato confrontato con dati aggregati pubblicati da MCC o Banca d'Italia. Un errore sistematico nell'ingest (es. un parquet con un filtro errato) passerebbe inosservato. **Rischio:** il cubo potrebbe essere preciso ma non accurato.

- **Lacuna: gestione dei `garantito_mln` e `copertura_media` anomali.** La nota "copertura_media > 1 in alcune celle: errori di imputazione nel sorgente — filtrare `<= 1.0` se necessario" è un palliativo. Non è stata fatta un'analisi della distribuzione di queste anomalie (quante sono? in quali anni/regioni? sono concentrate in un singolo file parquet?). Ignorare la causa a monte significa che qualsiasi analisi che usi `copertura_media` senza filtrare produrrà risultati distorti. **Rischio:** l'utente finale (es. un economista che fa una regressione) potrebbe non sapere di dover filtrare e usare dati errati.

- **Assunzione non verificata: `ng` (natura giuridica) da `impresa`.** La logica di estrazione è la stessa di `fdgq`, ma non è stato documentato un test di copertura. Quante righe hanno una natura giuridica non riconosciuta (categoria "ND")? Se la percentuale è alta (>5%), la dimensione perde di utilità analitica.

### 2. Dati mancanti o non sfruttati

Il progetto si è auto-limitato ai 14 campi del CSV open data, ignorando fonti interne ed esterne che risponderebbero direttamente alle domande di ricerca.

- **Bankit.sqlite (dati Banca d'Italia):** Contiene dati sui tassi di interesse bancari (es. `TASSI_EFFETTIVI`) per regione e settore. Incrociare il cubo con i tassi medi regionali permetterebbe di rispondere a: "La garanzia pubblica ha effettivamente ridotto il costo del credito per le imprese?".
- **MEMORIA (database interno):** Se contiene dati su `DT_SCADENZ` (come suggerito dal CSV admin a 59 colonne), è la fonte più diretta per calcolare la `durata` del finanziamento. L'analisi in `OUT/11_durata_gap.md` è corretta ma si ferma alla diagnosi senza proporre un'azione concreta per ottenere il dato.
- **ISTAT SDMX / ECB SDW:** Dati macroeconomici (PIL regionale, tassi di crescita, inflazione) che potrebbero essere aggiunti come misure contestuali al cubo. Ad esempio, "garantito_mln / PIL_regionale" darebbe una misura di intensità dell'intervento pubblico.
- **Zotero (bibliografia):** La citation Assonime è stata aggiunta, ma non è stato verificato se esistano altri paper (es. working paper Banca d'Italia sul FdG) che potrebbero validare o contraddire le scelte metodologiche (es. l'uso di `div2`).
- **FdG parquet (campi ignorati):** Il campo `settore` è stato scartato come "incoerente con ATECO". Tuttavia, potrebbe contenere informazioni utili per le pratiche dove l'ATECO è mancante o è `ND`. Un'analisi di correlazione tra `settore` e `div2` potrebbe rivelare se il primo è un proxy utilizzabile in ultima istanza.

### 3. Connessioni con altri progetti

- **`FdGInvestimenti`:** Questo è il progetto cliente. Il cubo è stato costruito per supportarlo, ma la connessione è debole. Il cubo non contiene la variabile `durata` (proxy chiave per investimento vs liquidità) e la dimensione `div2` è troppo aggregata per le analisi settoriali fini che un paper su "investimenti" richiederebbe. **Azione:** il prossimo sprint dovrebbe allineare le dimensioni del cubo con le variabili dipendenti del modello econometrico di `FdGInvestimenti`.
- **`AssonimeFdG`:** Il paper Assonime è citato come "tema correlato". Tuttavia, il cubo non è stato progettato per replicare o estendere le loro analisi. Sarebbe utile verificare se le loro definizioni di "fascia di importo" o "fascia di copertura" coincidono con quelle derivate al volo nel progetto. Un mismatch creerebbe risultati non confrontabili.
- **`fdgq` (progetto di data quality):** La logica di estrazione della natura giuridica (`ng`) è ereditata da `fdgq`. Sarebbe opportuno verificare se `fdgq` ha una procedura di test o validazione per questa variabile che può essere riutilizzata qui, evitando di duplicare gli sforzi.

### 4. Priorità per la settimana successiva

- [ ] **Validare il cubo contro fonti ufficiali.** Scaricare i dati aggregati mensili pubblicati da MCC (se disponibili) o i dati annuali della Relazione della Banca d'Italia sul FdG. Confrontare i totali di `garantito_mln` e `n_operazioni` per anno/regione. Questo è il singolo passo più importante per garantire l'affidabilità del progetto.
- [ ] **Analizzare e risolvere le anomalie di `copertura_media > 1`.** Invece di un semplice "filtrare se necessario", produrre un report (`OUT/17_anomalie_copertura.md`) che identifichi la distribuzione, la causa a monte (quale parquet? quale intervento?) e, se possibile, correggere i dati sorgente o aggiungere una colonna `flag_copertura_anomala` nel cubo.
- [ ] **Integrare la `durata` nel cubo.** Contattare il team di `MEMORIA` o l'amministratore del database per ottenere l'accesso a `DT_SCADENZ`. In alternativa, verificare se il CSV mensile di `fondidigaranzia.it` è cambiato e ora include la colonna. Senza `durata`, il cubo è monco per l'analisi degli investimenti.
- [ ] **Validare la dimensione `ng`.** Calcolare la percentuale di operazioni con `ng = 'ND'`. Se > 5%, investigare le cause e documentare la limitazione. Se < 1%, la dimensione è robusta.
- [ ] **Aggiungere una variabile "emergenziale" al cubo.** Creare una dimensione binaria `flag_emergenza` basata sull'anno di delibera (es. 2020-2021 per COVID, 2023-2024 per Nuova Sabatini?).

### 5. Rischi e gotcha

- **Rischio GDPR residuo:** Il cubo non espone il CF, ma la dimensione `ng` è derivata dal campo `impresa`. Se `impresa` contiene il nome dell'impresa (es. "MARIO ROSSI SRL"), la stringa originale non è nel cubo, ma la logica di parsing potrebbe essere reversibile? No, perché il cubo contiene solo