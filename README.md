# Fondo di Garanzia per le PMI — modello OLAP

Un dataset aggregato per esplorare le operazioni deliberate del Fondo di Garanzia per le PMI, gestito da Mediocredito Centrale (MCC).
La versione **2.2.0** conserva le componenti necessarie per riaggregare correttamente importi, medie e coperture e aggiunge il settore a 3 cifre, sia nella classificazione dichiarata dalla fonte sia convertito in ATECO 2025.

**Copertura:** 28 giugno 2012 – 29 dicembre 2026, ultima seduta dell’anno; **4.589.161 operazioni**, **893.577 celle**, dieci chiavi di raggruppamento.
Il cubo pesa circa **14,1 MB**; il file separato dei conteggi distinti pesa circa **16 kB**.
La seduta del 17 giugno 2022 è assente nei microdati della fonte: una [ricostruzione parziale](#la-seduta-del-17-giugno-2022) è distribuita in una tabella separata.
I file pubblici non contengono nomi delle imprese o codici fiscali.

**[Scarica il cubo](https://raw.githubusercontent.com/paolovolterra/fdg-data-model/main/data/fdg_cube.parquet)** · [Imprese distinte](https://raw.githubusercontent.com/paolovolterra/fdg-data-model/main/data/imprese_distinte.parquet) · [Metadati e checksum](data/metadata.json) · [Schema semantico](data/schema.json) · [Verifiche](data/validation.json)

La stessa versione, con la documentazione in italiano e in inglese (PDF), è depositata su [Zenodo](https://doi.org/10.5281/zenodo.20751283); il DOI 10.5281/zenodo.20751283 porta sempre alla versione più recente e da lì alle precedenti.

## Un primo sguardo

![Operazioni deliberate per anno](assets/operazioni_annuali.png)

**In parole semplici:** sono operazioni deliberate, non imprese uniche o credito effettivamente erogato.
Il 2012 parte dal 28 giugno ed è incompleto; il 2022 non comprende la seduta del 17 giugno.

![Edizioni ATECO di origine](assets/edizioni_ateco.png)

**In parole semplici:** nello stesso anno coesistono diverse classificazioni di origine.
Il grafico descrive le edizioni dichiarate nelle operazioni, non il peso dei settori economici.

## Quadratura con le statistiche MCC e verifiche in corso

Il cubo è confrontato con tre pubblicazioni MCC: le relazioni trimestrali (operazioni accolte dal 1° gennaio), i report regionali al 31 dicembre e la pagina «La prossima seduta del Consiglio di Gestione», che indica il numero di operazioni deliberate in ogni seduta.

| Anno | Operazioni MCC (31/12) | Operazioni cubo | Differenza | Stato |
| :--- | ---: | ---: | ---: | :--- |
| 2019 | 124.954 | 121.930 | −3.024 | verifica in corso |
| 2020 | 1.585.344 | 1.578.025 | −7.319 | verifica in corso |
| 2021 | 999.064 | 992.475 | −6.589 | verifica in corso |
| 2022 | 283.056 | 277.515 | −5.541 | causa individuata: seduta del 17/06/2022 assente |
| 2023 | 235.893 | 235.905 | +12 | quadra |
| 2024 | 228.909 | 228.909 | 0 | quadra |
| 2025 | 247.808 | 247.808 | 0 | quadra |

**In parole semplici:** dal 2023 il cubo conta le stesse operazioni di MCC; fra il 2019 e il 2022 nei file pubblicati mancano alcune migliaia di operazioni all'anno.

Combinazioni verificate:

- trimestre × tipologia di intervento (garanzia diretta, controgaranzia), 2019–2026;
- regione e regione × tipologia di intervento, 2019–2025;
- provincia, 2019–2022 (17–19 regioni lette per intero in ogni anno);
- regione × procedura di accesso, 2021 (6 regioni) e 2022 (19 regioni);
- regione × divisione ATECO, 2021 (5 regioni) e 2022 (16 regioni).

La dimensione d'impresa non è nei microdati aperti e non si può confrontare.

Esito:

- **2022.** La differenza corrisponde alla seduta del 17/06/2022: 5.544 operazioni deliberate secondo MCC, assenti nei microdati (vedi [sotto](#la-seduta-del-17-giugno-2022)). Nella stessa finestra la seduta del 3/06/2022 ha −102 operazioni.
- **2019–2021.** Le differenze si concentrano in alcuni trimestri: 2019 T1 (−1.802) e T4 (−1.232); 2020 T2 (−480), T3 (−2.691) e T4 (−4.152); 2021 T1 (−924) e T3 (−5.707). Dentro ciascun trimestre sono in gran parte proporzionali per regione, provincia, procedura e settore. Il numero di operazioni per seduta di questi periodi non è disponibile, quindi le sedute interessate non sono ancora individuate.
- **Gruppi in verifica**, con più operazioni mancanti di quante ne mancherebbero in proporzione: Campania 2020 (−1.066; Salerno −668) e 2021 (−609); Piemonte 2020 (−769; Cuneo −454); provincia di Milano 2020 (−697); Sicilia 2021 (−529); Toscana, controgaranzia 2021 (−125).
- **Province attribuite diversamente**, non operazioni mancanti: Lecco +329 e Cremona −362 nel 2020; Forlì-Cesena +718 e Rimini −786 nel 2021.
- **Importi.** Dal secondo trimestre gli importi del cubo superano quelli delle relazioni dello 0,3–1%, con uno scarto che cresce nel corso dell'anno; una lettura possibile, non verificata, è che i cumulati MCC incorporino riduzioni successive alla delibera.

## La seduta del 17 giugno 2022

**Che cosa non va nella fonte.** Nel file MCC di giugno 2022 le 2.228 righe con data di delibera 17/06/2022 ripetono la seduta del 7/06/2022: 2.219 coincidono in tutti i campi tranne la data, le altre 9 differiscono solo nell'importo del finanziamento.
Le operazioni realmente deliberate il 17 giugno (5.544 secondo la pagina MCC delle sedute) non ci sono.

**Che cosa fa il cubo.** `data/fdg_cube.parquet` esclude la copia (2.228 operazioni, 309,6 milioni di euro di garantito), che contava due volte la seduta del 7 giugno.
Il cubo non contiene quindi operazioni del 17 giugno 2022: il 2022 e il suo secondo trimestre sono sottostimati di circa 5.500 operazioni.

**Ricostruzione parziale.** `data/seduta_20220617_ricostruita.parquet` raccoglie **3.973 operazioni, il 71,7% delle 5.544 dichiarate**, da due fonti pubbliche: il Registro nazionale degli aiuti (RNA, concedente Mediocredito Centrale) e l'elenco MCC delle operazioni con controgaranzia CDP-FEI-EGF al 31/12/2022.

| `fonte` | Operazioni |
| :--- | ---: |
| Presenti in RNA e nell'elenco EGF | 1.213 |
| Solo RNA | 1.929 |
| Solo elenco EGF | 831 |
| **Totale ricostruito** | **3.973** |
| Non ricostruite | 1.571 |

**In parole semplici:** è una parte della seduta, non la seduta intera; va usata per capire che cosa manca, non per sostituire il dato ufficiale.

Avvertenze:

- **La tabella è separata e non è sommata nel cubo**, perché viene da fonti diverse e non ha tutti i campi.
- `intervento`, `processo` e `ng` non sono disponibili (`ND`); la regione è nota per il 78,1% delle operazioni, `gruppo25` solo per quelle con codice ATECO a sei cifre.
- **Gli importi sono parziali:** il finanziamento è noto per 3.139 operazioni (599,9 milioni di euro), il garantito per 1.078 (111,8 milioni). Non si sommano fra loro e non rappresentano il totale della seduta. I contatori sono `n_finanziamenti_validi` e `n_garantiti_validi`.
- In RNA l'importo è letto come finanziamento per gli aiuti notificati Covid e come garantito per de minimis ed esenzione. È una regola ricavata dalle sedute vicine, dove l'importo coincide a meno di 1 euro in circa 85 casi su 100 per i primi e 90 su 100 per i de minimis.
- L'abbinamento fra le due fonti usa impresa, giorno e importo. Applicato alle sedute del 10, 14, 21 e 24 giugno 2022 ritrova il 95–97% delle operazioni dei microdati.

```python
seduta = pd.read_parquet("data/seduta_20220617_ricostruita.parquet")
print(seduta.groupby("fonte")["n_operazioni"].sum())
```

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

## Settori: tre chiavi ATECO

MCC dichiara per ogni operazione l'edizione della classificazione ATECO (1991, 2002, 2007, 2025); dal 27 marzo 2026 compaiono codici ATECO 2025, mentre righe in ATECO 2007 continuano fino a ottobre 2026.

| Chiave | Contenuto | Uso |
| :--- | :--- | :--- |
| `div2` | Divisione ATECO 2007 (aggiornamento 2022), raccordata | Serie per divisione con la classificazione precedente |
| `gruppo25` | Gruppo ATECO 2025 a 3 cifre | Serie per gruppo con la classificazione nuova |
| `gruppo` + `edizione_ateco` | Gruppo a 3 cifre così come dichiarato | Controllo del dato originale; confrontare solo dentro la stessa edizione |

`gruppo25` converte i codici 2007/2022 con il codice ATECO 2025 «rappresentativo» della tabella operativa Istat (aggiornamento 2026), distribuita in `data/raccordo_ateco2022_2025.csv`.
È `ND` per le edizioni 1991 e 2002 (operazioni 2012–2021, circa il 4%) e quando Istat indica solo una divisione con più gruppi.
Sulle imprese presenti in entrambe le edizioni il gruppo convertito coincide con quello poi dichiarato in ATECO 2025 in circa 9 casi su 10.
La conversione è una stima per le serie storiche, non il codice che l'impresa avrebbe dichiarato.

| Edizione dichiarata | Operazioni | Anni | con `div2` | con `gruppo25` |
| :--- | ---: | :--- | ---: | ---: |
| ATECO 1991 | 852 | 2012–2021 | 0% | 0% |
| ATECO 2002 | 176.483 | 2012–2021 | 75,5% | 0% |
| ATECO 2007 | 4.224.486 | 2012–2026 | 100% | 99,6% |
| ATECO 2025 | 187.340 | 2026 | 90,7% | 99,7% |

**In parole semplici:** quasi tutte le operazioni sono classificate in ATECO 2007 e ricevono sia la divisione 2007 sia il gruppo 2025; quelle in ATECO 1991 e 2002 non hanno una conversione ufficiale verso il 2025.

La colonna «Anno di riferimento della classificazione ATECO» dei microdati non è l'anno della delibera: indica l'edizione in cui è espresso il codice. L'anno del cubo deriva sempre dalla data di delibera.

```python
by_group = con.sql("""
    SELECT anno, gruppo25, SUM(n_operazioni) AS operazioni,
           SUM(garantito_cent) / 100.0 AS garantito_eur
    FROM fdg WHERE gruppo25 <> 'ND'
    GROUP BY ALL ORDER BY anno, garantito_eur DESC
""").df()
```

## Imprese distinte: selezionare il livello corretto

`n_imprese_cella` è il numero di identificativi distinti non vuoti entro la cella completa: **non è additivo**.
Un’impresa può essere presente in anni, regioni, settori e interventi diversi.
Per evitare doppi conteggi il repository distribuisce `data/imprese_distinte.parquet`, ricalcolato direttamente dai microdati a cinque livelli.

| `livello` | Chiavi disponibili |
| :--- | :--- |
| `totale` | Intero corpus |
| `anno` | Anno di delibera |
| `anno_regione` | Anno e regione |
| `anno_div2` | Anno e divisione raccordata |
| `anno_gruppo25` | Anno e gruppo ATECO 2025 |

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
| `gruppo` | Gruppo a 3 cifre nell'edizione dichiarata; `ND` se il codice non è a livello di gruppo o l'edizione è 1991 |
| `gruppo25` | Gruppo ATECO 2025 a 3 cifre, convertito con la tabella operativa Istat; `ND` se non convertibile |

**In parole semplici:** sono dieci chiavi di raggruppamento, non necessariamente dieci dimensioni concettuali indipendenti.
Anno e trimestre formano la gerarchia temporale; il trimestre va interpretato insieme all’anno.
L’edizione ATECO e `gruppo` documentano la classificazione di origine; `div2` (ATECO 2007) e `gruppo25` (ATECO 2025) sono due destinazioni comuni alternative.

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
Nessuno di questi supporti è incluso.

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

La versione **2.1** aggiunge le chiavi `gruppo` e `gruppo25`, le tabelle ATECO in `data/` e il livello `anno_gruppo25` dei distinti; le misure non cambiano.
La versione **2.2.0** copre tutto il 2026, esclude la copia datata 17/06/2022 e aggiunge la tabella della seduta ricostruita; chiavi e misure del cubo sono quelle della 2.1 (`schema_version` 2.1.0).
Le query 2.0.0 restano valide: sommando su `gruppo` e `gruppo25` si ottengono gli stessi totali.

**In parole semplici:** dalla 2.0.0 i nomi delle misure cambiano e gli esempi precedenti vanno adattati.
Gli importi non sono più arrotondati a migliaia di euro per cella e la media può essere ricalcolata alla granularità richiesta.

## Qualità dei dati e verifiche

- La fonte comprende 4.591.453 righe; 2.228 sono escluse perché copia della seduta del 7/06/2022 e 64 dai filtri per data, regione e importo garantito.
- Dal 2023 il numero di operazioni coincide con le relazioni trimestrali MCC (unica eccezione: +12 al 31/12/2023).
- **Verifica in corso:** nei file 2019–2021 mancano operazioni rispetto alle relazioni MCC (al 31/12: 2019 −3.024; 2020 −7.319; 2021 −6.589), concentrate in alcuni trimestri (2019 T1 e T4; 2020 T2–T4; 2021 T1 e T3). Per il 2022 (−5.541) la causa è la seduta del 17/06/2022.
- Dicembre 2026 contiene tutte e sette le sedute in calendario; nella seduta del 18/12 i microdati hanno 137 operazioni in meno delle 3.913 indicate da MCC, causa non accertata.
- Gli importi sono stati controllati sull’intero corpus prima della conversione a centesimi interi; le piccole differenze binarie dei DOUBLE non cambiano la precisione della fonte.
- Conteggi e somme monetarie sono stati confrontati esattamente con i microdati a otto livelli: totale, anno, anno–regione, anno–divisione, anno–edizione, anno–gruppo 2025, anno–edizione–gruppo, anno–regione–gruppo 2025.
- Le somme dei rapporti sono controllate con tolleranza numerica dichiarata nei [risultati di validazione](data/validation.json).
- I distinti dei cinque livelli pubblicati sono verificati direttamente sulla fonte.
- Le 61.708 operazioni senza raccordo univoco restano in `div2='ND'` e nel totale; le 194.618 senza gruppo ATECO 2025 restano in `gruppo25='ND'`.
- Le quote per divisione ATECO 2025 ottenute da `gruppo25` sono vicine a quelle della relazione MCC al 31 marzo 2026, Tavola 1 (correlazione 0,99), che parte però dal 2000.
- Le righe identiche già presenti nei dati MCC sono conservate: senza un identificativo di operazione non si applica una deduplicazione arbitraria.
- Le anomalie dei rapporti e dei finanziamenti restano osservabili nei contatori dedicati; non equivalgono automaticamente a errori accertati della fonte.
- `gruppo25` usa la tabella operativa Istat dell'aggiornamento 2026; `div2` usa ancora la tavola di raccordo Istat di febbraio 2025.
- Il cubo rappresenta delibere, non necessariamente erogazioni né stock di garanzie ancora in essere.

## Ricostruzione

```bash
python build_cube.py --help
python build_cube.py --source '/percorso/FdG/FdG_*.parquet' \
    --output OUT/fdg_cube_nuovo.parquet \
    --distinct-output OUT/imprese_distinte_nuovo.parquet \
    --fino-a 2026-12-31 \
    --escludi-copia 2022-06-17=2022-06-07
```

Il builder utilizza il modulo `fdg_model.py`, controlla la precisione monetaria e rifiuta output già esistenti.
La fonte deve essere già normalizzata e contenere almeno `delibera`, `regione`, `ATECO`, `anno`, `ATECO_div07`, `intervento`, `processo`, `impresa`, `CF`, `garantito`, `finanziamento`.
La colonna sorgente `anno` identifica l’edizione ATECO; `ATECO_div07` contiene il raccordo già verificato alle tavole ISTAT.
`--raccordo` e `--gruppi` indicano le due tabelle ATECO (predefinite in `data/`); `--fino-a` esclude un mese ancora parziale.
`--escludi-copia` toglie una seduta che la fonte ripete con un’altra data; il builder si ferma se meno del 99% delle righe coincide, così un file corretto dalla fonte non viene scartato.
Acquisizione e normalizzazione dei microdati aperti [MCC](https://www.fondidigaranzia.it/) sono prerequisiti esterni al builder.
`fix_parquet_shift.py` documenta una riparazione storica specifica, non una pipeline completa.

## Documentazione e citazione

La documentazione, in italiano e in inglese, è nel [deposito Zenodo](https://doi.org/10.5281/zenodo.20751283).
Per lo schema usare anche questo README, i [metadati](data/metadata.json) e lo [schema semantico](data/schema.json).

> Volterra, Paolo (2026). *Data Model for the Italian SME Guarantee Fund (FdG): OLAP Analytical Cube from Open Microdata (2012–2026).* Versione 2.2.0. Zenodo. https://doi.org/10.5281/zenodo.20751283

Il DOI indicato vale per tutte le versioni; per i dati presi da GitHub indicare anche l'URL del repository e la revisione Git utilizzata.
Il deposito Zenodo dichiara la licenza **CC BY 4.0**.
