# 20260618_FdgDataModel

## Scopo

Questo progetto si occupa **esclusivamente** della costruzione e del refresh del cubo analitico FdG.

I parquet sorgente (`~/notebooks/files/FdG/FdG_*.parquet`) sono mantenuti aggiornati da un progetto dedicato e vanno considerati **già disponibili** prima di eseguire qualsiasi script qui.

## Unico script operativo

```bash
/home/papo/miniconda3/envs/ai3080/bin/python build_cube.py
```

Legge tutti i parquet in `~/notebooks/files/FdG/`, costruisce il cubo e salva `OUT/fdg_cube.parquet`.
Tempo di esecuzione: < 30 secondi su 4,5M righe.

## Output

| File | Descrizione |
|---|---|
| `OUT/fdg_cube.parquet` | Cubo analitico (475k righe, ~5 MB) |
| `index.qmd` / `index.html` / `index.pdf` | Documentazione metodologica (IT) |
| `index_en.qmd` / `index_en.pdf` | Documentazione metodologica (EN) |

## Render QMD

Il kernel `studibase` non è visibile al Quarto di sistema — usare sempre:

```bash
QUARTO_PYTHON=/home/papo/miniconda3/envs/studibase/bin/python3 quarto render index.qmd --to html
QUARTO_PYTHON=/home/papo/miniconda3/envs/studibase/bin/python3 quarto render index_en.qmd --to typst
```

## Zenodo

| Versione | DOI | Contenuto |
|---|---|---|
| v1 | 10.5281/zenodo.20751284 | deprecata (garantito errato) |
| v2 | 10.5281/zenodo.20751632 | IT PDF + cube + build_cube.py |
| **v3** | **10.5281/zenodo.20751840** | **v2 + index_en.pdf (EN translation)** |

Il DOI canonico che punta alla versione più recente è `10.5281/zenodo.20751840`.

## Schema cubo

**Dimensioni**: anno · trimestre · regione · div2 · intervento · processo · ng
**Misure**: n_operazioni · n_imprese · garantito_mln · finanziamento_mln · importo_medio · copertura_media

## Note metodologiche chiave

- `div2 = LEFT(ATECO,2)` — codici ATECO a 6 digit
- `fix_parquet_shift.py` — ripara 3 parquet con colonne shiftate (2012-4, 2017-3, 2020-M10): CSV a 15 col parsati con schema 14-col, colonna `impresa` persa. Fix: re-download + re-parse con COLS_15
- `ng` (natura giuridica): estratta da campo `impresa`, stessa logica di `fdgq` — 18 categorie canoniche
- `n_imprese = COUNT(DISTINCT CF)` — il CF non compare mai come colonna esposta (GDPR)
- Campo `settore` raw ignorato: incoerente con ATECO, compilato dall'intermediario
- Campo `anno` raw ignorato: valori anomali — usare sempre `YEAR(delibera)`
- `copertura_media > 1` in alcune celle: errori di imputazione nel sorgente — filtrare `<= 1.0` se necessario

## Variabili derivate (al volo, non nel cubo)

```python
import pandas as pd
cubo = pd.read_parquet("OUT/fdg_cube.parquet")

cubo['fascia_garantito'] = pd.cut(cubo['importo_medio'],
    bins=[0, 25_000, 100_000, 500_000, 1_500_000, float('inf')],
    labels=['Micro','Piccola','Media','Grande','Molto grande'])

cubo['fascia_copertura'] = pd.cut(cubo['copertura_media'],
    bins=[0, 0.50, 0.80, 0.90, 1.001],
    labels=['Bassa','Standard','Alta','Massima'])
```
