# Anomalia risolta: shift di colonna in 3 parquet FdG

## Causa (bug upstream)
Tre parquet erano stati costruiti da CSV a 15 colonne usando uno schema 14-col,
perdendo la colonna `impresa` e shiftando tutte le successive:

| File | Righe | CSV originale |
|---|---|---|
| `FdG_2012-4.parquet` | 15.401 | 15 colonne (extra: "Tipologia di operazione" in col 5) |
| `FdG_2017-3.parquet` | 26.445 | 15 colonne |
| `FdG_2020-M10.parquet` | 97.512 | 15 colonne |

## Fix applicato (fix_parquet_shift.py)
Re-download dei 3 CSV da fondidigaranzia.it e re-parse con COLS_15.
La colonna extra `tipologia_op` viene scartata per mantenere lo schema 14-col standard.

## Risultato post-fix
- garantito numerico: 100% su tutti e 3 i file
- Cubo totale: 4.450.292 operazioni, 403,8 mld € (praticamente l'intero corpus)
- Righe cubo: 475.516

## Nota
Il TRY_CAST(garantito AS DOUBLE) resta in build_cube.py come guardrail per file futuri.
