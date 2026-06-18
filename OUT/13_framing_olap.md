# Rifacimento framing QMD: perché OLAP su open data già snelli

## Problema narrativo precedente

Il QMD apriva con "50 colonne, molte operative/riservate → selezione a 14".
Caduto quel punto, la motivazione per il data model andava rifatta.

## Framing corretto

Il CSV open data è già essenziale (14 colonne, nomi descrittivi, nessun campo interno).
Il problema è su due assi:

### Asse 1 — Scala e performance (→ giustifica il passaggio a parquet)
- 100+ file mensili dal 2012, >3 GB totali
- CSV non è interrogabile interattivamente: ogni query = scan completo + parsing
- Assenza di tipi: date, importi, ATECO come stringa → conversione ad ogni lettura

### Asse 2 — Granularità (→ giustifica il cubo)
- Il CSV è atomico: 1 riga = 1 pratica deliberata
- Le domande BI sono sempre aggregate: quante SRL in Lombardia nel 2024?
- Lavorare sulla granularità sbagliata = caricare 4,5M righe per un numero
- Il cubo porta la granularità al livello della domanda: 459k celle coprono quasi tutto

### Asse 3 — Privacy (→ giustifica il cubo)
- CF di persone fisiche (ditte individuali) nel dato grezzo = GDPR
- Il cubo non espone CF → distribuibile liberamente

## Cosa si ottiene in efficienza (demo)

| Step | File | Righe | Query aggregazione |
|---|---|---|---|
| CSV grezzo | 100+ file, >3 GB | 4,5 M | minuti |
| Parquet | 109 file, 191 MB | 4,5 M | < 1 s (DuckDB) |
| Cubo | 1 file, 5 MB | 459 k | < 50 ms |
| Fattore riduzione totale | — | — | **~1000×** |

## Struttura narrativa QMD dopo la revisione

1. Abstract: "open data già snelli, problema è scala + granularità → OLAP"
2. CSV table → bridging: "14 colonne essenziali; il problema è l'accumulo"
3. "Perché il CSV non basta": scala/performance (3 punti) → parquet
4. Stack intro: "due trasformazioni, due problemi" → parquet (scala) + cubo (granularità)
5. Cubo description: aggiungi "granularità corrisponde alla domanda BI"
