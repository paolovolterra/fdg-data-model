## 2026-06-18

- Avvio progetto: definizione scope (solo cubo, parquet gestiti altrove)
- Esplorazione struttura parquet FdG: 14 colonne, 4.45M righe, 109 file
- Identificate anomalie: campo `anno` inutilizzabile, `settore` incoerente con ATECO, ATECO a 5-digit (6.1%)
- Scelta dimensioni cubo: anno/trimestre/regione/div2/intervento/processo/ng
- Natura giuridica (`ng`): 18 categorie canoniche, stessa logica di `fdgq` (da campo `impresa`)
- CF: usato solo per `COUNT(DISTINCT CF)` → misura `n_imprese`; non esposto nel cubo (GDPR)
- ATECO non-6-digit: trattati come `div2='ND'` invece di scartare → cubo copre 100% del corpus
- Cubo finale: 475.423 righe, 5.10 MB, fattore riduzione 9×
- Fasce importo e copertura: definite come derivazioni al volo, non dimensioni del cubo
- Prodotto `index.qmd`: documentazione metodologica per terzi
