## 2026-06-18 (sessione 2)

- Completata correzione keyword Zenodo per tutte e 6 le pubblicazioni (20342445 e 20082460 — inferite da descrizione)
- Creato `index_en.qmd`: traduzione integrale in inglese dell'intera documentazione metodologica
- Renderizzato `index_en.pdf` (402 KB) via typst
- Pubblicato Zenodo v3 (DOI: 10.5281/zenodo.20751840) con aggiunta di `index_en.pdf` ai file di v2
- Metadati Zenodo tradotti in inglese per tutti i record: 20751840, 20751632, 20751284, 20632087, 20342445 (skip: 20351462, 20082460, 20254152 già in EN o misti)
- 20254152: titolo/descrizione tradotti in EN + keyword splittate da stringa semicolonata in lista separata

## 2026-06-18 (sessione 1)

- Avvio progetto: definizione scope (solo cubo, parquet gestiti altrove)
- Esplorazione struttura parquet FdG: 14 colonne, 4.45M righe, 109 file
- Identificate anomalie: campo `anno` inutilizzabile, `settore` incoerente con ATECO, ATECO a 5-digit (6.1%)
- Scelta dimensioni cubo: anno/trimestre/regione/div2/intervento/processo/ng
- Natura giuridica (`ng`): 18 categorie canoniche, stessa logica di `fdgq` (da campo `impresa`)
- CF: usato solo per `COUNT(DISTINCT CF)` → misura `n_imprese`; non esposto nel cubo (GDPR)
- ATECO non-6-digit: trattati come `div2='ND'` invece di scartare → cubo copre 100% del corpus
- Cubo finale: 475.423 righe, 5.10 MB, fattore riduzione 9×
- Fasce importo e copertura: definite come derivazioni al volo, non dimensioni del cubo
- Prodotto `index.qmd`: documentazione metodologica per terzi, con sezione GDPR, Power Query, statistiche descrittive
- Citation Assonime Note e Studi 6/2026 (AZWLF9VA) aggiunta in references.bib e index.qmd
- Repository GitHub creato e pushato: https://github.com/paolovolterra/fdg-data-model
- Chiarito: 9VLRE8LP (dataset Legenda Assonime) è materiale riservato interno; il progetto lavora solo su open data. Idea futura: OLAP arricchito con dati interni (TASSO_RIFERIMENTO, FLG_PIANO_AMM) da richiedere a MCC.
- Grafo aggiornato: nodo `20260618_FdgDataModel` aggiunto in relations.yaml con 3 archi (usa_dati→FdGregioni, FdGInvestimenti→cubo, tema_correlato→AssonimeFdG)
- Analisi `durata`: `DT_SCADENZ` presente nel CSV admin (59 col) ma NON nel download mensile open data (14 col). Aggiungibile solo modificando l'ingest. Documentato in OUT/11_durata_gap.md.
- Aggiunto `AGENTS.md`: guida contributor/agenti con struttura repo, comandi operativi, convenzioni, validazione e note GDPR.
- Correzione QMD: rimosso riferimento errato a "50 colonne" (era CSV riservato MCC). Il CSV open data ha 14 colonne con nomi in italiano — verificato su 2026-M06.csv. Aggiornati: sezione "Struttura del CSV originale", diagramma stack, testo parquet livello 1. Documentato in OUT/12_csv_opendata_struttura.md.
- Rifacimento framing OLAP (OUT/13_framing_olap.md): la motivazione per il data model non è "tante colonne da selezionare" (CSV già snello) ma (1) scala: 100+ file, 4,5M righe, >3GB; (2) mismatch granularità: CSV atomico vs domande BI aggregate; (3) privacy CF. Aggiornati: abstract, bridging dopo tabella colonne, rinominata sezione "Perché il CSV non basta", intro stack con due trasformazioni esplicite, descrizione cubo con nota sulla granularità.
