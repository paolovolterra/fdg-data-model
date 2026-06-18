# Riduzione dei byte: dal dato atomico al cubo

## Meccanismo

| Livello | Cosa contiene | Ordine di grandezza FdG |
|---|---|---|
| Dato atomico | 1 riga per operazione, tutte le colonne raw | ~3M righe × 50+ col |
| Fact table (grain scelto) | 1 riga per cella dimensionale | dipende dalle dimensioni |
| Cubo OLAP (pre-aggregato) | 1 valore per cella × misura | centinaia/migliaia di celle |

## Stima compressione FdG

- Dato grezzo: ~3M operazioni × 50 col ≈ centinaia di MB
- Cubo settore (2 dig ATECO) × regione × trimestre × forma tecnica:
  ~88 settori × 20 regioni × 50 trimestri × 5 forme = ~440.000 celle teoriche
  Ma molte vuote → sparsità alta → in pratica << 100.000 righe
- Riduzione: da ~3M righe a ~10-50k righe → fattore 60-300×

## Benefici non solo di storage

- Query veloci (tutto in RAM su un laptop)
- Condivisibile via CSV/Excel senza esporre dati individuali
- Caricabile in qualsiasi tool BI (Power BI, Metabase, Tableau, pandas)
- Versionabile (un parquet da 2MB su git è gestibile)
