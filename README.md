# Fondo di Garanzia per le PMI — modello dati OLAP

Codice e documentazione per costruire un cubo analitico dai microdati aperti del Fondo di Garanzia per le PMI (FdG), gestito da Mediocredito Centrale.
Il modello aggrega le operazioni per periodo, territorio, attività economica, intervento, processo di valutazione e natura giuridica.

Il dataset pubblicato e la documentazione sono disponibili su **[Zenodo — DOI 10.5281/zenodo.20751840](https://doi.org/10.5281/zenodo.20751840)**.
Il repository contiene il codice; il cubo Parquet si scarica dal deposito Zenodo.

## Contenuto

| File | Contenuto |
| :--- | :--- |
| `build_cube.py` | Costruzione del cubo da file Parquet sorgente già preparati |
| `fix_parquet_shift.py` | Correzione storica di tre file sorgente con colonne disallineate |
| `index.pdf` / `index_en.pdf` | Documentazione metodologica in italiano e inglese |
| `index.qmd` / `index_en.qmd` | Sorgenti Quarto della documentazione |
| `references.bib` | Riferimenti bibliografici |

## Usare il dataset pubblicato

Scaricare `fdg_cube.parquet` dal [record Zenodo](https://zenodo.org/records/20751840).
Per leggerlo con Python:

```bash
python -m pip install pandas pyarrow
```

```python
import pandas as pd

cube = pd.read_parquet("fdg_cube.parquet")
print(cube.head())
```

## Ricostruire il cubo

```bash
python -m pip install duckdb pandas pyarrow
```

Lo script richiede i Parquet sorgente già normalizzati: non scarica e non converte l’intero archivio CSV originale.
I microdati di partenza provengono dal [portale del Fondo di Garanzia](https://www.fondidigaranzia.it/).
Prima dell’esecuzione, impostare nel file `build_cube.py`:

- `SRC`: percorso o glob dei Parquet sorgente;
- `OUT`: cartella di destinazione esistente.

Questi due percorsi sono attualmente quelli dell’ambiente originale dell’autore e vanno adattati alla propria macchina.
Le colonne richieste includono `delibera`, `regione`, `ATECO`, `intervento`, `processo`, `impresa`, `CF`, `garantito` e `finanziamento`.

```bash
mkdir -p OUT
python build_cube.py
```

Il risultato è `fdg_cube.parquet` nella cartella configurata.
La copertura temporale di una ricostruzione dipende dai file sorgente disponibili e può differire dalla versione depositata su Zenodo.

`fix_parquet_shift.py` documenta una riparazione specifica dei file 2012-Q4, 2017-Q3 e 2020-M10.
Non è necessario per usare il cubo pubblicato; eseguirlo riscrive i tre Parquet corrispondenti nella cartella sorgente configurata.

## Dimensioni e misure

**Dimensioni:** `anno`, `trimestre`, `regione`, `div2`, `intervento`, `processo`, `ng`.

**Misure:** `n_operazioni`, `n_imprese`, `garantito_mln`, `finanziamento_mln`, `importo_medio`, `copertura_media`.

- `garantito_mln` e `finanziamento_mln` sono espressi in milioni di euro; `importo_medio` in euro.
- `n_imprese` conta i codici fiscali distinti entro ciascuna cella: sommare le celle può contare la stessa impresa più volte.
- Medie e rapporti non si sommano; per aggregazioni ulteriori consultare la metodologia.
- Anno e trimestre sono ricavati dalla data di delibera; la divisione ATECO deriva dai codici a sei caratteri, altrimenti è `ND`.
- Lo script esclude le righe con data, regione o importo garantito mancanti/non validi secondo i filtri espliciti nel codice.
- Il cubo non espone nomi delle imprese o codici fiscali; i microdati sorgente non sono distribuiti qui.

## Documentazione e citazione

Leggere [la metodologia italiana](index.pdf) oppure [quella inglese](index_en.pdf) per scelte, anomalie e limiti.
I sorgenti Quarto fanno riferimento a stile, template e kernel dell’ambiente originale: per renderizzarli altrove occorre adattare tali riferimenti.

Per citare la versione depositata:

> Volterra, Paolo (2026). *Data Model for the Italian SME Guarantee Fund (FdG): OLAP Analytical Cube from Open Microdata (2012–2026).* Zenodo. https://doi.org/10.5281/zenodo.20751840

Il deposito Zenodo dichiara la licenza **CC BY 4.0**.
