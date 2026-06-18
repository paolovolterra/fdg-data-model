# Struttura ATECO nei parquet FdG

## Formato confermato
- 6 digit numerici senza punti: `DDGGSS` (es. `494100` = 49.41.00)
- 4.18M righe con codice 6-digit (94% del totale)
- 269k righe con codice 5-digit (vecchio formato, anni precedenti)
- Estrazione livelli: `LEFT(ATECO,2)` = divisione, `LEFT(ATECO,1)` non utile (numerico)

## Divisioni uniche: 87

## GOTCHA: settore incoerente vs ATECO
- La stessa divisione ATECO appare con `settore` diverso nella stessa tabella
  - div=46 → sia "Servizi" che "Commercio" (46 = Commercio all'ingrosso → dovrebbe essere Commercio)
  - div=47 → sia "Servizi" che "Commercio" (47 = Commercio al dettaglio → Commercio)
  - div=43 → sia "Servizi" che "Industria" (43 = Costruzioni specializzate → Industria)
- **Causa probabile**: il campo `settore` è compilato dall'intermediario, non derivato dall'ATECO
- **Implicazione**: nel cubo usare ATECO per la classificazione settoriale, NON `settore` se si vuole coerenza

## Scelte di granularità

| Livello | Estrazione | Valori | Celle cubo (×regione×anno×trim×intervento) |
|---|---|---|---|
| Macro (`settore`) | colonna diretta | 5 | ~9k righe |
| Divisione (2-digit) | `LEFT(ATECO,2)` | 87 | ~65k righe |
| Gruppo (4-digit) | `LEFT(ATECO,4)` | ~400 | ~300k righe |
| Classe completa | `ATECO` | 3.262 | ~2M righe |

## Raccomandazione
- Cubo principale: divisione 2-digit (87 valori) — abbastanza fine per BI, gestibile
- Ignorare `settore` come dimensione o usarlo solo come label lookup sulla divisione
- Escludere righe con ATECO a 5-digit o mappare a 2-digit con `LPAD(ATECO,6,'0')` poi `LEFT(.,2)`
