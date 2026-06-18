# Risultati build cubo FdG

## Riduzione

| | Valore |
|---|---|
| Righe atomiche (ATECO 6-digit) | 4.180.884 |
| Righe cubo | 93.599 |
| **Fattore riduzione** | **45×** |
| Dimensione file | **1.22 MB** |
| Scartate (ATECO 5-digit, vecchio formato) | 269.471 (6.1%) |

## Schema cubo

**Dimensioni**: anno, trimestre, regione, div2 (LEFT(ATECO,2)), intervento
**Misure**: n_operazioni, garantito_mln, finanziamento_mln, importo_medio, copertura_media

## Anomalia copertura_media

`copertura_media` max = 357 → impossibile (garantito > finanziamento).
Cause probabili:
- errori di imputazione nei dati sorgente
- garanzie su operazioni con finanziamento molto piccolo o nullo

Da investigare: filtrare celle con `copertura_media > 1.1` per capire distribuzione.

## Picco Q2 2020

Le 5 celle con più operazioni sono tutte Lombardia/Campania Q2-2020 → 
effetto decreto liquidità COVID (DL 23/2020, apr-giu 2020): boom domande Garanzia Diretta.
