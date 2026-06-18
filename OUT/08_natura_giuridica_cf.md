# Natura giuridica e Codice Fiscale — note di progettazione

## Cosa si può estrarre

### Da `CF` (lunghezza)
- CF 11 digit numerici → persona giuridica (società)
- CF 16 char alfanumerici → persona fisica / ditta individuale

### Da `impresa` (CASE su testo)
Molto più ricco — consente di distinguere:
SRL (44.9%), Ditta individuale (25.7%), SNC (9.0%), SAS (6.8%), SPA (2.5%), Cooperativa (1.4%)

## Come trattare il CF nel data model

Il CF è un dato personale (GDPR) per le persone fisiche (CF a 16 char).
Nel cubo NON deve mai comparire come colonna esposta.

Uso corretto:
1. `COUNT(DISTINCT CF)` → misura `n_imprese` (imprese distinte, non operazioni)
2. derivare `forma_giuridica` da `impresa` → dimensione nel cubo
3. Il CF resta nei parquet grezzi (fonte) ma scompare nel cubo aggregato

Questo rende il cubo GDPR-safe: nessun dato individuale esposto, solo aggregati.

## Misure da aggiungere al cubo
- `n_imprese`: COUNT(DISTINCT CF) → quante imprese distinte nella cella
  Utile per distinguere "un'impresa con 10 operazioni" da "10 imprese con 1 operazione"

## Dimensione da aggiungere
- `forma_giuridica`: SRL / Ditta individuale / SNC / SAS / SPA / Cooperativa / Altro

## Impatto sul cubo
Con forma_giuridica (7 valori) il cubo passa da ~212k a ~500-700k righe.
Valutare se aggiungere o mantenere come dimensione opzionale.
