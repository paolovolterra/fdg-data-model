# CSV open data FdG: struttura verificata

## Verifica (2026-06-18)

Fonte: `https://www.fondidigaranzia.it/wp-content/uploads/amm_aperta/2026-M06.csv`

Il CSV open data ha **14 colonne** con nomi in italiano (separatore `;`).
Il CSV riservato/admin (59+ colonne, nomi maiuscolo/underscore) non va menzionato nel QMD.

## Colonne CSV open data → mapping parquet

| # | Nome CSV | Campo parquet |
|---|---|---|
| 1 | Ragione sociale e forma giuridica dell'impresa | `impresa` |
| 2 | Codice fiscale dell'impresa | `CF` |
| 3 | Tipologia di intervento | `intervento` |
| 4 | Importo massimo garantito (euro) | `garantito` |
| 5 | Riserva / Sezione speciale | `riserva` |
| 6 | Data di delibera di concessione della garanzia | `delibera` |
| 7 | Importo del finanziamento | `finanziamento` |
| 8 | Codice ATECO dell'attività dell'impresa | `ATECO` |
| 9 | Anno di riferimento della classificazione ATECO | — (ignorato: usare `YEAR(delibera)`) |
| 10 | Settore economico | `settore` |
| 11 | Regione di utilizzo | `regione` |
| 12 | Provincia (sigla) di utilizzo | `prov` |
| 13 | Comune di utilizzo | `comune` |
| 14 | Tipo di processo | `processo` |
