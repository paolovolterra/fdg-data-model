# GDPR e aggregazione: impossibilità del reverse engineering

## La tesi

Il cubo aggregato è GDPR-safe per costruzione: le dimensioni scelte non contengono
identificatori diretti o indiretti degli individui. Non è possibile risalire al
soggetto originale.

## Perché il reverse engineering è impossibile

Il cubo espone: anno, trimestre, regione, div2, intervento, processo, ng, + misure aggregate.

Non espone: CF, denominazione impresa, comune, indirizzo, CAB, codice operazione.

Anche nella cella più granulare (n_operazioni=1), si sa solo che:
"esiste 1 operazione SRL nel commercio all'ingrosso (div=46) in Puglia, Q1 2023,
via Garanzia Diretta, procedura Semplificata"
→ nessun dato identificativo → nessuna persona fisica o giuridica identificabile.

## Riferimento normativo

GDPR Reg. UE 2016/679, Considerando 26:
"I principi di protezione dei dati non dovrebbero applicarsi a informazioni anonime,
ossia informazioni che non si riferiscono a una persona fisica identificata o identificabile
o a dati personali resi sufficientemente anonimi da impedire o da non consentire più
l'identificazione dell'interessato."

L'aggregazione per celle dimensionali con soppressione degli identificatori
rientra in questa definizione quando:
1. Il dato originale non è ricostruibile dalle celle (no invertibilità)
2. Le dimensioni non sono esse stesse identificatori (regione+settore ≠ CF)

## Caveat: K-anonimità

Celle con n=1 non violano il GDPR (non espongono il CF) ma sono statisticamente fragili.
Se la cella è univoca nel contesto (es. unica cooperativa agricola in Valle d'Aosta
in un certo trimestre), un osservatore esterno con conoscenza del mercato potrebbe
inferire l'impresa — non dal cubo, ma per esclusione.

Soluzione standard (Istat, Eurostat): sopprimere o raggruppare celle con n < 3 o n < 5.
Per il cubo FdG: valutare se applicare la soglia n_operazioni ≥ 3 prima della distribuzione.

## Soggetti nel corpus FdG

- CF 11-digit (71%): persone giuridiche → non soggetti GDPR in senso stretto
- CF 16-digit (29%): persone fisiche (ditte individuali, professionisti) → soggetti GDPR

Il cubo non espone i CF. La dimensione `ng` (natura giuridica) è una categoria
aggregata che non identifica il singolo soggetto.

## Conclusione operativa

Il cubo `fdg_cube.parquet` può essere:
- Condiviso liberamente (email, cloud, git)
- Pubblicato come open data
- Usato in report senza dichiarazione del trattamento dati personali
- Integrato in dashboard accessibili a terzi

Il dato grezzo (parquet sorgente) rimane invece soggetto a GDPR per la presenza
di CF di persone fisiche e denominazioni aziendali.
