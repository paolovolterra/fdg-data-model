# Fondo di Garanzia per le PMI — modello OLAP

Un dataset aggregato per esplorare le operazioni deliberate del Fondo di Garanzia per le PMI, gestito da Mediocredito Centrale (MCC).
La versione **2.0.0 del 5 dicembre 2026** conserva le componenti necessarie per riaggregare correttamente importi, medie e coperture.

**Copertura:** 28 giugno 2012 – 27 novembre 2026; **4.558.559 operazioni**, **534.125 celle**, otto chiavi di raggruppamento.
Il cubo pesa circa **8,47 MB**; il file separato dei conteggi distinti pesa circa **6 kB**.
I file pubblici non contengono nomi delle imprese o codici fiscali.

**[Scarica il cubo](https://raw.githubusercontent.com/paolovolterra/fdg-data-model/main/data/fdg_cube.parquet)** · [Imprese distinte](https://raw.githubusercontent.com/paolovolterra/fdg-data-model/main/data/imprese_distinte.parquet) · [Metadati e checksum](data/metadata.json) · [Schema semantico](data/schema.json) · [Verifiche](data/validation.json)

Il [deposito Zenodo di giugno 2026](https://doi.org/10.5281/zenodo.20751840) conserva una versione storica diversa.
Le revisioni GitHub includono correzioni dei dati, maggiore copertura, raccordi ATECO e un nuovo schema delle misure.

## Un primo sguardo

![Operazioni deliberate per anno](assets/operazioni_annuali.png)

**In parole semplici:** sono operazioni deliberate, non imprese uniche o credito effettivamente erogato.
Il 2012 parte dal 28 giugno e il 2026 termina il 27 novembre: gli estremi sono anni incompleti.

![Edizioni ATECO di origine](assets/edizioni_ateco.png)

**In parole semplici:** nello stesso anno coesistono diverse classificazioni di origine.
Il grafico descrive le edizioni dichiarate nelle operazioni, non il peso dei settori economici.

## Installazione e lettura con Python

```bash
git clone https://github.com/paolovolterra/fdg-data-model.git
cd fdg-data-model
python -m pip install -r requirements.txt
python examples/analisi.py
```

```python
import pandas as pd

cube = pd.read_parquet("data/fdg_cube.parquet")
annual = cube.groupby("anno", as_index=False)[
    ["n_operazioni", "garantito_cent", "finanziamento_cent"]
].sum()
annual["garantito_eur"] = annual["garantito_cent"] / 100
annual["importo_medio_garantito_eur"] = (
    annual["garantito_cent"] / 100 / annual["n_operazioni"]
)
print(annual.to_string(index=False))
```

La conversione in euro e l’arrotondamento per la visualizzazione avvengono dopo l’aggregazione.
I centesimi interi sono la misura di riferimento per le quadrature monetarie esatte.

## Medie e coperture con DuckDB

```python
import duckdb

con = duckdb.connect()
con.read_parquet("data/fdg_cube.parquet").create_view("fdg")

annual = con.sql("""
    SELECT anno,
        SUM(n_operazioni) AS operazioni,
        SUM(garantito_cent) / 100.0 AS garantito_eur,
        SUM(garantito_cent) / 100.0
            / NULLIF(SUM(n_operazioni), 0) AS importo_medio_garantito_eur,
        SUM(somma_rapporti)
            / NULLIF(SUM(n_rapporti_validi), 0) AS copertura_media,
        SUM(garantito_abbinato_cent)::DOUBLE
            / NULLIF(SUM(finanziamento_abbinato_cent), 0) AS rapporto_somme_abbinato
    FROM fdg
    GROUP BY anno
    ORDER BY anno
""").df()
print(annual.to_string(index=False))
```

**La media dei rapporti e il rapporto delle somme sono indicatori differenti.**
`copertura_media` assegna uguale peso a ciascuna operazione con finanziamento non nullo e diverso da zero.
`rapporto_somme_abbinato` confronta invece gli importi totali delle stesse osservazioni abbinate.
Gli importi negativi o i rapporti superiori a uno non sono eliminati automaticamente: sono conservati e segnalati da contatori dedicati.

Per ottenere gli stessi indicatori per regione o settore, modificare le chiavi del `GROUP BY`, mantenendo le formule basate sulle somme delle componenti.
Non fare la media delle medie delle celle.

## Imprese distinte: selezionare il livello corretto

`n_imprese_cella` è il numero di identificativi distinti non vuoti entro la cella completa: **non è additivo**.
Un’impresa può essere presente in anni, regioni, settori e interventi diversi.
Per evitare doppi conteggi il repository distribuisce `data/imprese_distinte.parquet`, ricalcolato direttamente dai microdati a quattro livelli.

| `livello` | Chiavi disponibili |
| :--- | :--- |
| `totale` | Intero corpus |
| `anno` | Anno di delibera |
| `anno_regione` | Anno e regione |
| `anno_div2` | Anno e divisione raccordata |

**In parole semplici:** scegliere un solo livello e leggere il relativo conteggio, senza sommare le righe per ricostruire livelli superiori.
Le chiavi non utilizzate dal livello sono nulle; una regione nulla dentro `anno_regione` avrebbe invece significato proprio della fonte.

```python
firms = pd.read_parquet("data/imprese_distinte.parquet")
annual_firms = firms.loc[firms["livello"] == "anno", ["anno", "n_imprese"]]
print(annual_firms.to_string(index=False))
```

Per conoscere, ad esempio, le imprese di uno specifico intervento servono i microdati o un conteggio dedicato: il file dei distinti non contiene quella dimensione.
Gli identificativi nulli, vuoti o composti da soli spazi sono esclusi dai conteggi delle imprese note.

## Chiavi e gerarchie

| Campo | Significato |
| :--- | :--- |
| `anno` | Anno della data di delibera |
| `trimestre` | Trimestre della data di delibera |
| `regione` | Regione riportata dalla fonte |
| `div2` | Divisione raccordata ATECO 2007/aggiornamento 2022; `ND` se non attribuibile univocamente |
| `intervento` | Tipo di intervento |
| `processo` | Processo di valutazione |
| `ng` | Natura giuridica derivata dalla denominazione |
| `edizione_ateco` | Classificazione originaria dichiarata: `1991`, `2002`, `2007`, `2025` |

**In parole semplici:** sono otto chiavi di raggruppamento, non necessariamente otto dimensioni concettuali indipendenti.
Anno e trimestre formano la gerarchia temporale; il trimestre va interpretato insieme all’anno.
L’edizione ATECO documenta la classificazione di origine, mentre `div2` è la destinazione comune del raccordo.

## Misure conservate e regole di aggregazione

| Campo | Aggregazione e significato |
| :--- | :--- |
| `n_operazioni` | Somma: righe/operazioni incluse |
| `garantito_cent` | Somma esatta: garantito in centesimi di euro |
| `finanziamento_cent` | Somma esatta: finanziamento in centesimi; i valori mancanti non contribuiscono |
| `n_finanziamenti_validi` | Somma: importi finanziati validi, inclusi zero e negativi |
| `somma_rapporti` | Somma: rapporti garantito/finanziamento; precisione floating point |
| `n_rapporti_validi` | Somma: numero dei rapporti con denominatore valido e non nullo |
| `garantito_abbinato_cent` | Somma: garantito delle osservazioni che hanno un rapporto valido |
| `finanziamento_abbinato_cent` | Somma: finanziamento delle stesse osservazioni abbinate |
| `n_rapporti_superiori_uno` | Somma: operazioni sorgente con rapporto superiore a 1 |
| `n_finanziamenti_nonpositivi` | Somma: operazioni con finanziamento minore o uguale a zero; esclusi i mancanti |
| `n_imprese_cella` | Nessuna somma fra celle: distinti entro la cella completa |

**In parole semplici:** le componenti additive si sommano; medie e rapporti si calcolano soltanto dopo aver scelto l’aggregazione.
Se tutti i finanziamenti di un gruppo sono mancanti, la somma memorizzata è zero ma `n_finanziamenti_validi` è zero: le medie devono restare nulle.
Le formule complete e il supporto dei livelli sono nello [schema semantico](data/schema.json).

## Mediana, quartili e decili

Un sistema OLAP può calcolarli, ma occorre conservare le informazioni necessarie.
Questo cubo **non permette di ricostruire quantili esatti** dei microdati: somme, conteggi e medie non determinano la distribuzione.
I quantili calcolati sulle medie delle celle descriverebbero le celle, non le operazioni originarie.

Per quantili esatti sotto filtri arbitrari servono i valori di dettaglio; per stime riaggregabili servono istogrammi o strutture statistiche combinabili, con errore e metodo dichiarati.
Nessuno di questi supporti è incluso nella versione 2.0.0.

## Evoluzione delle versioni e migrazione

L’edizione di giugno 2026 ha introdotto il cubo, il builder e la documentazione, con successive correzioni di colonne disallineate e traduzione inglese.
La manutenzione dei sorgenti ha poi recuperato righe perse, corretto la codifica del testo, ripristinato gli zeri ATECO ed eliminato i doppioni introdotti dall’importazione nel periodo sbagliato.
L’aggiornamento GitHub del 4 dicembre ha esteso la copertura, introdotto la divisione raccordata e aggiunto `edizione_ateco` come ottava chiave.
La versione **2.0.0 del 5 dicembre** mantiene le celle e le operazioni ma sostituisce le misure arrotondate e le medie memorizzate con componenti riaggregabili, aggiunge conteggi distinti esatti dedicati e un contratto semantico delle misure.

| Schema precedente | Schema 2.0.0 |
| :--- | :--- |
| `garantito_mln` | `SUM(garantito_cent) / 100000000` dopo aggregazione |
| `finanziamento_mln` | `SUM(finanziamento_cent) / 100000000` dopo aggregazione |
| `importo_medio` | `SUM(garantito_cent) / (100 × SUM(n_operazioni))` |
| `copertura_media` memorizzata | `SUM(somma_rapporti) / SUM(n_rapporti_validi)` |
| `n_imprese` entro la cella | `n_imprese_cella`; conteggi di livello nel file separato |

**In parole semplici:** i nomi delle misure cambiano e gli esempi precedenti vanno adattati.
Gli importi non sono più arrotondati a migliaia di euro per cella e la media può essere ricalcolata alla granularità richiesta.

## Qualità dei dati e verifiche

- La fonte comprende 4.558.622 righe; 63 sono escluse dai filtri per data, regione e importo garantito.
- Gli importi sono stati controllati sull’intero corpus prima della conversione a centesimi interi; le piccole differenze binarie dei DOUBLE non cambiano la precisione della fonte.
- Conteggi e somme monetarie sono stati confrontati esattamente con i microdati a sei livelli: totale, anno, anno–regione, anno–divisione, anno–edizione, anno–regione–divisione.
- Le somme dei rapporti sono controllate con tolleranza numerica dichiarata nei [risultati di validazione](data/validation.json).
- I distinti dei quattro livelli pubblicati sono verificati direttamente sulla fonte.
- Le 59.345 operazioni senza raccordo univoco restano in `div2='ND'` e nel totale.
- Le righe identiche già presenti nei dati MCC sono conservate: senza un identificativo di operazione non si applica una deduplicazione arbitraria.
- Le anomalie dei rapporti e dei finanziamenti restano osservabili nei contatori dedicati; non equivalgono automaticamente a errori accertati della fonte.
- Il confronto dei raccordi locali con l’ultima revisione ufficiale ISTAT 2026 resta da completare.
- Il cubo rappresenta delibere, non necessariamente erogazioni né stock di garanzie ancora in essere.

## Ricostruzione

```bash
python build_cube.py --help
python build_cube.py --source '/percorso/FdG/FdG_*.parquet' \
    --output OUT/fdg_cube_nuovo.parquet \
    --distinct-output OUT/imprese_distinte_nuovo.parquet
```

Il builder utilizza il modulo `fdg_model.py`, controlla la precisione monetaria e rifiuta output già esistenti.
La fonte deve essere già normalizzata e contenere almeno `delibera`, `regione`, `ATECO`, `anno`, `ATECO_div07`, `intervento`, `processo`, `impresa`, `CF`, `garantito`, `finanziamento`.
La colonna sorgente `anno` identifica l’edizione ATECO; `ATECO_div07` contiene il raccordo già verificato alle tavole ISTAT.
Acquisizione e normalizzazione dei microdati aperti [MCC](https://www.fondidigaranzia.it/) sono prerequisiti esterni al builder.
`fix_parquet_shift.py` documenta una riparazione storica specifica, non una pipeline completa.

## Documentazione e citazione

La documentazione storica italiana e inglese è disponibile nel [deposito Zenodo di giugno](https://zenodo.org/records/20751840).
Per lo schema attuale usare questo README, i [metadati](data/metadata.json) e lo [schema semantico](data/schema.json).

> Volterra, Paolo (2026). *Data Model for the Italian SME Guarantee Fund (FdG): OLAP Analytical Cube from Open Microdata (2012–2026).* Zenodo. https://doi.org/10.5281/zenodo.20751840

Per il dataset aggiornato indicare anche schema 2.0.0, URL del repository e revisione Git utilizzata.
Il deposito Zenodo dichiara la licenza **CC BY 4.0**.
