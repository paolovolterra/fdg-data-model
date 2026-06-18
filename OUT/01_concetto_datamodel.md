# Concetto: data model come strumento di sintesi anonimizzata

## Definizione operativa emersa

Un data model è una struttura che:
1. **Aggrega** i dati a una grana scelta (grain)
2. **Anonimizza** implicitamente: l'aggregazione rende non ricostruibili le righe individuali
3. **Abilita la BI**: le dimensioni × misure resultanti sono interrogabili via dashboard, report, SPARQL, SQL

## Tensione aggregazione ↔ anonimizzazione

L'aggregazione anonimizza solo se le celle hanno cardinalità sufficiente.
Regola pratica: celle con n < 3–5 vanno soppresse (K-anonimità minima).
Implicazione per FdG: alcune combinazioni rare (settore × regione × trimestre) potrebbero rivelare singole imprese → soppressione o raggruppamento.

## Differenza data model vs groupby

| | Data model | Groupby |
|---|---|---|
| Cosa è | Schema (struttura) | Operazione (query) |
| Quando si definisce | Prima dell'analisi | Durante l'analisi |
| Garantisce | Coerenza e grain corretto | Risultato numerico |

## Prossimi passi FdG

- Identificare le dimensioni rilevanti (settore ATECO, regione/provincia, forma tecnica, classe importo…)
- Scegliere la grana minima (operazione singola? trimestre × settore × regione?)
- Definire le misure (n. operazioni, importo garantito, % inadempienza…)
- Verificare soglie di soppressione per celle rare
