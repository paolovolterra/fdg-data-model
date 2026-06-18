# Data model Fondo di Garanzia — Nota metodologica

## La fonte

Il **Fondo di Garanzia per le PMI** (FdG), gestito da Mediocredito Centrale per conto del MiSE/MIMIT, pubblica i microdati delle operazioni garantite con cadenza trimestrale. Il dataset copre le delibere di garanzia dal 2012 a oggi.

Ogni riga del dato grezzo rappresenta **una singola operazione** (una pratica deliberata dal Fondo), con le seguenti informazioni:

| Campo | Contenuto |
|---|---|
| `delibera` | Data di delibera della garanzia |
| `garantito` | Importo garantito (€) |
| `finanziamento` | Importo del finanziamento sottostante (€) |
| `ATECO` | Codice attività economica dell'impresa (6 digit) |
| `regione`, `prov`, `comune` | Localizzazione dell'impresa |
| `intervento` | Tipo di garanzia (Diretta / Controgaranzia / Cogaranzia) |
| `processo` | Procedura valutativa utilizzata |
| `riserva` | Sezione del Fondo attivata |
| `settore` | Macro-settore dichiarato dall'intermediario |

Il corpus analizzato comprende **4.450.355 operazioni** distribuite su file parquet trimestrali.

---

## Scelte di modellazione

### Grana temporale
La data di riferimento è `delibera` (data di delibera della garanzia). Da essa si estraggono `anno` e `trimestre`, che costituiscono le dimensioni temporali del cubo. Non si usa il campo `anno` presente nel dataset originale, perché contiene valori anomali non riconducibili all'anno di delibera.

### Classificazione settoriale
Il dataset include due campi settoriali:

- `settore` — macro-categoria dichiarata dall'intermediario (5 valori: Commercio, Industria, Servizi, Agricoltura, vuoto). È risultato **incoerente**: la stessa divisione ATECO può comparire assegnata a settori diversi a seconda dell'intermediario segnalante. Non è usato come dimensione analitica.
- `ATECO` — codice a 6 digit numerici (formato `DDGGSS`, es. `494100` = trasporto merci su strada). È il campo affidabile per la classificazione settoriale.

La dimensione usata nel cubo è `div2 = LEFT(ATECO, 2)`, la **divisione ATECO a 2 digit** (87 valori unici). È il livello di aggregazione che bilancia leggibilità e dettaglio settoriale.

Sono escluse le 269.471 righe (6,1%) con codice ATECO in formato a 5 digit (vecchio standard, presente nei dati più datati).

### Dimensioni selezionate

| Dimensione | Derivazione | Valori |
|---|---|---|
| `anno` | `YEAR(delibera)` | 14 (2012–2026) |
| `trimestre` | `QUARTER(delibera)` | 4 |
| `regione` | colonna diretta | 22 |
| `div2` | `LEFT(ATECO, 2)` | 87 |
| `intervento` | colonna diretta | 3 |
| `processo` | colonna diretta | 20 |

### Misure calcolate

| Misura | Aggregazione | Note |
|---|---|---|
| `n_operazioni` | COUNT(*) | numero pratiche nella cella |
| `garantito_mln` | SUM(garantito) / 1.000.000 | importo garantito totale in milioni € |
| `finanziamento_mln` | SUM(finanziamento) / 1.000.000 | finanziamento sottostante totale |
| `importo_medio` | AVG(garantito) | importo garantito medio per pratica |
| `copertura_media` | AVG(garantito / finanziamento) | tasso di copertura medio |

---

## Anomalie riscontrate

### 1. Campo `anno` inutilizzabile
Il campo `anno` nella sorgente non è l'anno di delibera. Contiene un numero limitato di valori (es. 1991, 2002, 2007, 2025) che non corrispondono alla distribuzione temporale attesa. L'anno viene sempre derivato da `delibera`.

### 2. Incoerenza `settore` vs `ATECO`
La stessa divisione ATECO appare assegnata a settori diversi nella stessa tabella. Esempio: la divisione 46 (Commercio all'ingrosso) compare sia come "Commercio" sia come "Servizi". La causa è che `settore` è compilato manualmente dall'intermediario segnalante, non derivato automaticamente dall'ATECO. Il campo è stato escluso dalle dimensioni.

### 3. Copertura anomala (`copertura_media` > 1)
In alcune righe il rapporto `garantito / finanziamento` supera il valore unitario, con punte fino a 357 (nella versione senza `processo`) e 2.857 (con `processo`). La garanzia non può superare il 100% del finanziamento sottostante. Le cause probabili sono errori di imputazione nei dati sorgente o operazioni con finanziamento registrato a zero. La misura `copertura_media` va usata con cautela e filtrata (`<= 1,0`) nelle analisi che la richiedono.

### 4. ATECO a 5 digit (vecchio formato)
Il 6,1% delle operazioni (269.471 righe) ha codici ATECO a 5 digit, corrispondenti a una classificazione precedente. Queste righe sono escluse dal cubo per garantire uniformità nella derivazione di `div2`. La copertura temporale degli esclusi si concentra negli anni più datati.

---

## Risultato

Il cubo prodotto (`fdg_cube.parquet`) aggrega le 4,18 milioni di operazioni valide in **212.167 righe**, con un **fattore di riduzione di 20×** rispetto al dato atomico.

| | Dato grezzo | Cubo |
|---|---|---|
| Righe | 4.180.884 | 212.167 |
| File | ~400 MB (parquet distribuiti) | **2,35 MB** |
| Colonne | 14 | 11 (6 dim + 5 misure) |

---

## Benefici

**Leggibilità analitica** — ogni riga del cubo è già una risposta: "quante operazioni, per quanto garantito, in Lombardia, nella divisione 47 (commercio al dettaglio), via Garanzia Diretta, con procedura Semplificata, nel Q2 2023." Non serve rielaborare il dato grezzo per ogni domanda.

**Compatibilità BI** — il file da 2,35 MB si carica in RAM su qualsiasi laptop, è importabile direttamente in Power BI, Metabase, Tableau, pandas o Excel senza preprocessing.

**Anonimizzazione implicita** — l'aggregazione rende non ricostruibili le singole imprese o operazioni. Il cubo è condivisibile senza esporre dati individuali, a differenza del dataset grezzo che contiene denominazione e codice fiscale dell'impresa.

**Versionabilità** — un file da 2,35 MB è gestibile su git o condivisibile via email, a differenza dei parquet grezzi che pesano centinaia di MB.

**Estensibilità** — il modello è parametrico: aggiungere o rimuovere una dimensione richiede di modificare una riga nel GROUP BY e rieseguire `build_cube.py`.
