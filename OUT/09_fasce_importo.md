# Fasce importo — distribuzione e proposta

## Distribuzione garantito
- p10: 4.000 € | p25: 12.000 € | p50: 25.000 € | p75: 80.000 €
- p90: 225.000 € | p95: 400.000 € | p99: 960.000 € | max: 5.000.000 €
- Media: 90.725 €

## Distribuzione finanziamento
- p10: 7.000 € | p25: 17.440 € | p50: 30.000 € | p75: 100.000 €
- p90: 300.000 € | p95: 500.000 € | p99: 1.250.000 € | max: 25.000.000 €

## Proposta fasce garantito (allineate a soglie FdG)

| Fascia | Range | % operazioni | Nota regolatoria |
|---|---|---|---|
| Micro | ≤ 25.000 | ~50% | soglia storica microcredito; p50 |
| Piccola | 25.001–100.000 | ~25% | p50–p75 |
| Media | 100.001–500.000 | ~20% | p75–p95 |
| Grande | 500.001–1.500.000 | ~4% | p95–p99 |
| Molto grande | > 1.500.000 | ~1% | sopra p99 |

## Proposta fasce finanziamento (stesse soglie, shift proporzionale)

| Fascia | Range |
|---|---|
| Micro | ≤ 30.000 (p50) |
| Piccola | 30.001–100.000 |
| Media | 100.001–500.000 |
| Grande | 500.001–1.500.000 |
| Molto grande | > 1.500.000 |

## Impatto sul cubo se aggiunte come dimensioni

- Fascia garantito (5 valori): 475k → ~2,4M righe → non conviene
- DECISIONE: derivazione al volo con pd.cut() dopo caricamento cubo

## Fascia copertura (garantito/finanziamento)

| Fascia | Range | Contesto normativo |
|---|---|---|
| Bassa | ≤ 50% | Controgaranzia, operazioni parziali |
| Standard | 50–80% | Garanzia ordinaria (limite normativo 80%) |
| Alta | 80–90% | Regimi agevolati, startup, Sud |
| Massima | > 90% | COVID DL 23/2020, sezioni speciali |

Derivazione: `pd.cut(copertura_media, bins=[0,.50,.80,.90,1.001])` su cubo filtrato ≤1.0
