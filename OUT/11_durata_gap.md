# Durata: analisi disponibilità e percorso per includerla

## Conclusione

`durata` NON è nei parquet correnti — non è derivabile senza toccare l'ingest.

## Struttura del dato

- **Parquet attuali**: 14 colonne — nessuna data oltre a `delibera`
- **CSV mensile MCC** (download da fondidigaranzia.it): stessa struttura 14 colonne
- **`PRATICHE_ATTIVAZIONE.csv`** (export admin, 59 colonne): contiene `DT_SCADENZ`
  → questo file NON è la fonte dei parquet correnti

## Come si calcolerebbe

```python
# Se DT_SCADENZ fosse nel parquet:
durata_mesi = DATEDIFF('month', delibera, scadenza)
```

Fasce utili per distinguere liquidità vs investimento:
| Fascia | Range | Tipologia probabile |
|---|---|---|
| Breve | ≤ 18 mesi | Credito a breve, liquidità |
| Medio | 19–60 mesi | Credito MLT mixed |
| Lungo | > 60 mesi | Investimento, immobili, capex |

## Perché è utile per FdGInvestimenti

La domanda chiave di FdGInvestimenti (e del paper Assonime 2026) è:
"Le garanzie emergenziali hanno sostenuto investimenti reali o solo liquidità?"

`durata` è un proxy diretto: garanzie >5 anni → alta probabilità di finanziamento investimento.
Molto più pulito del proxy ATECO/settore usato oggi.

## Percorso per includerla

1. Verificare se `DT_SCADENZ` è nel CSV mensile di fondidigaranzia.it (non nel file locale)
2. Se sì: modificare `fdg_ingest.py` per aggiungere `scadenza` come 15ª colonna
3. Riprocessare i parquet storici dai CSV originali (se disponibili)
4. Aggiungere `durata_fascia` come dimensione al cubo (dopo le modifiche ai parquet)

## Scope attuale

Questo progetto legge i parquet così come sono — non tocca l'ingest.
La modifica va fatta nel progetto di ingest (`20260317_UI`).
