# Fondo di Garanzia per le PMI — cubo analitico

Un dataset aggregato per esplorare le operazioni deliberate del Fondo di Garanzia per le PMI (FdG), gestito da Mediocredito Centrale.
Il cubo deriva dai microdati aperti MCC e consente analisi per tempo, territorio, attività economica, intervento, processo di valutazione e natura giuridica.

**Aggiornamento GitHub del 4 dicembre 2026:** dati dal **28 giugno 2012 al 27 novembre 2026**, **4.558.559 operazioni**, **534.125 celle**, otto dimensioni e sei misure.
Il file Parquet pesa circa **5,88 MB** e non contiene nomi delle imprese o codici fiscali.

**[Scarica il cubo aggiornato](https://raw.githubusercontent.com/paolovolterra/fdg-data-model/main/data/fdg_cube.parquet)** · [Metadati e SHA256](data/metadata.json)

Il [deposito Zenodo, DOI 10.5281/zenodo.20751840](https://doi.org/10.5281/zenodo.20751840), conserva la versione di giugno 2026, con sette dimensioni.
Il nuovo cubo GitHub comprende aggiornamenti e correzioni storiche, il raccordo delle classificazioni ATECO e la dimensione dell’edizione originaria; non coincide con quel deposito.

## Un primo sguardo

![Operazioni deliberate per anno](assets/operazioni_annuali.png)

**In parole semplici:** il grafico mostra il numero di operazioni deliberate, non le imprese uniche o il credito effettivamente erogato.
Il 2012 parte dal 28 giugno e il 2026 si ferma al 27 novembre: gli estremi sono anni incompleti.

![Edizioni ATECO dichiarate per anno](assets/edizioni_ateco.png)

**In parole semplici:** nello stesso anno possono comparire classificazioni ATECO diverse.
Le quote rappresentano le edizioni dichiarate nelle operazioni, non il peso dei settori economici.

## Esempio 1 — aprire il cubo con Python

Clonare il repository e installare le dipendenze:

```bash
git clone https://github.com/paolovolterra/fdg-data-model.git
cd fdg-data-model
python -m pip install -r requirements.txt
```

```python
import pandas as pd

cube = pd.read_parquet("data/fdg_cube.parquet")
annual = cube.groupby("anno", as_index=False)["n_operazioni"].sum()
print(annual.to_string(index=False))
```

L’esempio somma una misura additiva, `n_operazioni`.
La stessa somma applicata a `n_imprese` può contare più volte un’impresa presente in celle diverse.

## Esempio 2 — interrogare il Parquet con DuckDB

```python
import duckdb

con = duckdb.connect()
con.read_parquet("data/fdg_cube.parquet").create_view("fdg")

annual = con.sql("""
    SELECT anno, SUM(n_operazioni) AS operazioni
    FROM fdg
    GROUP BY anno
    ORDER BY anno
""").df()
print(annual.to_string(index=False))

sectors = con.sql("""
    SELECT div2, SUM(n_operazioni) AS operazioni
    FROM fdg
    WHERE anno = 2026
    GROUP BY div2
    ORDER BY operazioni DESC
""").df()
print(sectors.to_string(index=False))
```

`div2 = 'ND'` conserva le operazioni senza un raccordo settoriale univoco.
Non escluderle dal totale nazionale se l’obiettivo è misurare tutte le operazioni.

## Esempio 3 — distinguere anno ed edizione ATECO

```python
subset = cube.loc[
    (cube["anno"] == 2026)
    & (cube["edizione_ateco"] == "2025")
]
print("Operazioni:", int(subset["n_operazioni"].sum()))
```

`anno` indica l’anno di delibera; `edizione_ateco` identifica la classificazione originaria dichiarata dalla fonte.
`div2` è invece la divisione raccordata alla classificazione comune ATECO 2007/aggiornamento 2022, soltanto quando il raccordo è univoco a livello di divisione.
Aggiungere l’edizione non rende automaticamente confrontabili i codici originari: il confronto settoriale passa da `div2`.

## Schema

| Dimensione | Significato |
| :--- | :--- |
| `anno` | Anno della data di delibera |
| `trimestre` | Trimestre della data di delibera |
| `regione` | Regione riportata dalla fonte |
| `div2` | Divisione ATECO raccordata 2007/2022; `ND` se non attribuibile univocamente |
| `intervento` | Tipo di intervento |
| `processo` | Processo di valutazione |
| `ng` | Natura giuridica derivata dalla denominazione |
| `edizione_ateco` | Edizione ATECO di origine: `1991`, `2002`, `2007`, `2025` |

**In parole semplici:** una cella rappresenta una combinazione delle otto dimensioni.
L’edizione è conservata come testo e resta distinta dalla classificazione di destinazione del raccordo.

| Misura | Significato e unità |
| :--- | :--- |
| `n_operazioni` | Numero di righe/operazioni incluse |
| `n_imprese` | Codici fiscali distinti entro la cella |
| `garantito_mln` | Somma del garantito, milioni di euro |
| `finanziamento_mln` | Somma del finanziamento deliberato, milioni di euro |
| `importo_medio` | Media del garantito, euro |
| `copertura_media` | Media dei rapporti garantito/finanziamento validi nella cella |

**In parole semplici:** i conteggi delle operazioni e gli importi si possono aggregare; le imprese distinte e le medie richiedono attenzione alla granularità.
Il cubo non conserva tutti i denominatori necessari a ricostruire esattamente ogni media a un livello superiore.

## Qualità dei dati e limiti

- La ricostruzione utilizza i Parquet sorgente corretti: recupero di righe, correzioni di colonne disallineate, codifica del testo, zeri iniziali ATECO e rimozione delle righe importate nel periodo sbagliato.
- Le righe identiche già presenti nella fonte MCC restano incluse: senza identificativo di operazione non sono eliminate come doppioni automaticamente.
- Il corpus comprende 4.558.622 righe; 63 sono escluse dai filtri per data, regione e importo garantito.
- **59.345 operazioni** rimangono in `div2='ND'`: classificazioni non raccordate, raccordi ambigui e codici non validi/non trovati.
- Sono presenti **404 celle con copertura media superiore a 1**; non vengono corrette o filtrate automaticamente. La causa richiede approfondimento: evitare interpretazioni economiche automatiche di questi valori.
- Gli importi sono arrotondati per cella a 0,001 milioni di euro (1.000 euro): sommare le celle può differire dal totale non arrotondato dei microdati e dal cubo con diversa granularità.
- I raccordi sono stati verificati contro le tabelle ISTAT locali; il confronto con l’ultima revisione ufficiale 2026 delle corrispondenze resta da completare.
- Il cubo rappresenta delibere, non necessariamente erogazioni né stock di garanzie ancora in essere.

## Ricostruire il cubo

Il repository distribuisce il cubo aggregato, non i microdati sorgente.
La loro acquisizione e normalizzazione è un prerequisito esterno a questo builder.
I dati originali provengono dal [portale del Fondo di Garanzia](https://www.fondidigaranzia.it/).

```bash
python build_cube.py --help
python build_cube.py --source '/percorso/FdG/FdG_*.parquet' --output OUT/fdg_cube_nuovo.parquet
```

I sorgenti devono avere almeno `delibera`, `regione`, `ATECO`, `anno`, `ATECO_div07`, `intervento`, `processo`, `impresa`, `CF`, `garantito`, `finanziamento`.
La colonna sorgente `anno` contiene l’edizione ATECO; `ATECO_div07` deve essere già normalizzata e raccordata alle tavole ISTAT.
Il builder conserva `ND` per i raccordi non univoci e rifiuta un percorso di output già esistente.

`fix_parquet_shift.py` documenta una riparazione storica specifica: non è una pipeline generale di acquisizione e non è necessario eseguirlo per leggere il cubo distribuito.

## Evoluzione delle versioni

La prima edizione del giugno 2026 ha introdotto il cubo OLAP con sette dimensioni e sei misure, il codice di costruzione e la documentazione metodologica; le revisioni di giugno hanno corretto anomalie negli importi garantiti dovute al disallineamento delle colonne e aggiunto la documentazione in inglese.
La successiva manutenzione dei dati sorgente ha corretto ulteriori file con colonne disallineate, recuperato righe perse, risolto problemi di codifica del testo, ripristinato gli zeri iniziali dei codici ATECO ed eliminato i doppioni prodotti dall’importazione di delibere nel periodo sbagliato.
Le righe identiche già presenti nei dati MCC sono invece conservate, perché non è disponibile un identificativo che consenta di stabilire se rappresentino operazioni distinte.
L’aggiornamento GitHub del 4 dicembre 2026 incorpora queste correzioni e le delibere disponibili fino al 27 novembre, sostituisce il semplice prefisso del codice ATECO con una divisione raccordata alla classificazione comune 2007/2022 e conserva in `ND` i casi non attribuibili univocamente.
Aggiunge inoltre l’ottava dimensione `edizione_ateco`, che distingue le classificazioni originarie 1991, 2002, 2007 e 2025 dall’anno di delibera e dalla divisione di destinazione.
Il codice accetta percorsi di ingresso e uscita configurabili e impedisce la sovrascrittura di un cubo esistente; il repository include anche metadati con checksum, esempi Python/DuckDB e grafici.
Il confronto con la versione di giugno deve quindi tenere conto sia della maggiore copertura temporale sia della revisione dei dati storici e del criterio settoriale.

## Documentazione e citazione

La documentazione metodologica storica in italiano e inglese è disponibile nel [deposito Zenodo di giugno 2026](https://zenodo.org/records/20751840).
Per il nuovo schema a otto dimensioni e i limiti dell’aggiornamento fare riferimento a questo README e ai [metadati](data/metadata.json).

Per citare il deposito storico:

> Volterra, Paolo (2026). *Data Model for the Italian SME Guarantee Fund (FdG): OLAP Analytical Cube from Open Microdata (2012–2026).* Zenodo. https://doi.org/10.5281/zenodo.20751840

Per il cubo aggiornato indicare anche l’URL del repository e la revisione Git utilizzata.
Il deposito Zenodo dichiara la licenza **CC BY 4.0**.
