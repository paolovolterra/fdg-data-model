# Catalogo dimensioni disponibili — FdG

## Dimensioni dirette (colonne nel parquet)

| Dimensione | Valori unici | Usabilità | Note |
|---|---|---|---|
| `intervento` | 3 | ✅ ottima | Garanzia Diretta / Controgaranzia / Cogaranzia |
| `settore` | 5 | ⚠️ incoerente | Compilato dall'intermediario, non derivato da ATECO |
| `processo` | 20 | ✅ buona | Semplificata, Microcredito, Rating, Nuova Sabatini… |
| `regione` | 22 | ✅ ottima | |
| `prov` | 113 | ✅ buona | Alternativa più fine a regione |
| `riserva` | 88 | ⚠️ tecnica | Sezioni speciali regionali/tematiche — utile per policy |
| `comune` | 8.401 | ❌ troppo fine | Solo per analisi atomiche, non nel cubo |
| `anno` | 4 | ❌ non è l'anno | Campo di testo con valori anomali (1991, 2002…) — ignorare |

## Dimensioni derivate da `delibera`

| Dimensione | Estrazione | Valori | Note |
|---|---|---|---|
| `anno` | `YEAR(delibera)` | 14 | 2012–2026 |
| `trimestre` | `QUARTER(delibera)` | 4 | |
| `mese` | `MONTH(delibera)` | 12 | solo se serve stagionalità fine |
| `semestre` | `CEIL(QUARTER/2)` | 2 | aggregazione intermedia |

## Dimensioni derivate da `ATECO`

| Dimensione | Estrazione | Valori | Note |
|---|---|---|---|
| `div2` | `LEFT(ATECO,2)` | 87 | divisione — buon compromesso |
| `div4` | `LEFT(ATECO,4)` | ~400 | gruppo — più fine, più sparso |
| sezione | lookup div2→lettera | 21 | richiede tabella esterna ATECO2007 |

## Dimensioni derivate da misure (fascia/bucket)

| Dimensione | Estrazione | Valori | Note |
|---|---|---|---|
| `fascia_garantito` | bucket su `garantito` | 4–6 | es. <25k / 25-100k / 100-500k / >500k |
| `fascia_finanziamento` | bucket su `finanziamento` | 4–6 | stessa logica |

## GOTCHA
- `anno` colonna diretta = inutile (valori anomali 1991, 2002, 2025 su pochi record)
- `settore` colonna diretta = incoerente con ATECO (stessa div2 in settori diversi)
- `comune` troppo granulare per il cubo → sparsità quasi totale
