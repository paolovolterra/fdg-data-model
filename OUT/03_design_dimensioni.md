# Design delle dimensioni — scelte di granularità

## Gerarchia ATECO disponibile

| Livello | Esempio | Valori unici | Note |
|---|---|---|---|
| Sezione (lettera) | C, G, F | ~21 | troppo macro? coincide quasi con `settore` |
| Divisione (2 digit) | 10, 46, 41 | ~88 | buon compromesso BI |
| Classe (4 digit) | 1011, 4611 | ~600–800 | granulare, celle sparse |
| Codice completo | 29563, ... | 3.262 | inutile nel cubo, solo dato atomico |

## Dimensione `settore` già presente (5 valori)
- Commercio, Industria, Servizi, Agricoltura, (vuoto)
- È già un raggruppamento macro — corrisponde approssimativamente alla sezione ATECO

## Dimensioni candidate per il cubo

| Dimensione | Cardinalità | Includi? |
|---|---|---|
| anno | ~14 (2012–2026) | ✅ |
| trimestre | 4 | ✅ |
| regione | 22 | ✅ |
| settore | 5 | ✅ (invece di ATECO se vogliamo restare leggero) |
| ATECO 2-digit | ~88 | ⚠️ opzionale — aumenta celle 18× rispetto a settore |
| intervento | 3 | ✅ (Garanzia Diretta / Controgaranzia / Cogaranzia) |
| processo | 20 | ⚠️ valutare — molto tecnico |
| riserva | 88 | ❌ troppo granulare, meglio escludere o raggruppare |

## Stima celle cubo

### Config leggera (settore invece di ATECO):
14 anni × 4 trim × 22 regioni × 5 settori × 3 interventi = 18.480 celle teoriche
→ con sparsità ~50%: ~9.000 righe effettive

### Config media (ATECO 2-digit):
14 × 4 × 22 × 88 × 3 = 326.000 celle teoriche
→ sparsità alta (~80%): ~65.000 righe effettive

## Decisione da prendere
- Usare `settore` (5 valori) per cubo leggero/BI → ~9k righe
- Usare ATECO 2-digit per analisi settoriale fine → ~65k righe
- Entrambi in due viste separate (fatto + dimensione lookup ATECO→settore)
