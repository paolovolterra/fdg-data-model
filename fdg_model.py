"""FdG aggregate facts: monetary cents and additive components.

Source view: raw. Reference views: raccordo25(codice_2022, codice_2025, gruppo_2025) with codes in
MCC format (no dots, zero-padded to 6 digits), built from the ISTAT 2026 operational table;
gruppi_validi(edizione, gruppo) with the 3-digit groups of ATECO 2002, 2007/2022 and 2025 (ISTAT).
"""

DIMENSIONS = ['anno',
 'trimestre',
 'regione',
 'div2',
 'intervento',
 'processo',
 'ng',
 'edizione_ateco',
 'gruppo',
 'gruppo25']

# Group (3 digits). A code in MCC format (zero-padded, no dots) does not say its level: "410000" is
# group 41.0 in ATECO 2025, "010000" is only division 01. The group is kept only if it exists in the
# classification of the declared edition (view gruppi_validi: edizione, gruppo). Groups ending in 0
# exist (e.g. 12.0, 41.0, 62.0), so a "third digit is not 0" rule would be wrong (tried and discarded 2026-12-09).
GRUPPO_ORIG = """COALESCE((SELECT left(ATECO,3) FROM gruppi_validi v
 WHERE v.edizione = TRIM(anno) AND v.gruppo = left(ATECO,3)), 'ND')"""
# ATECO 2025 group: declared group for edition 2025; for edition 2007 (which in MCC includes the 2022
# update) the group of the ISTAT 2026 representative 2025 code (view raccordo25, column gruppo_2025,
# empty when ISTAT gives only a division with several groups); editions 1991 and 2002 -> ND.
GRUPPO_25 = """CASE
 WHEN TRIM(anno) = '2025' THEN (SELECT left(ATECO,3) FROM gruppi_validi v WHERE v.edizione = '2025' AND v.gruppo = left(ATECO,3))
 WHEN TRIM(anno) = '2007' THEN (SELECT r.gruppo_2025 FROM raccordo25 r WHERE r.codice_2022 = ATECO)
END"""

CUBE_SQL = """WITH base AS (
 SELECT YEAR(delibera) AS anno, QUARTER(delibera) AS trimestre,
 regione, COALESCE(ATECO_div07,'ND') AS div2, intervento, processo,
 CASE UPPER(translate(replace(replace(TRIM(regexp_extract(impresa, ',([^,]*)$', 1)),
                                         chr(195)||chr(160), 'a'), chr(39), ''),
               'àáâãäèéêëìíîïòóôõöùúûüÀÁÂÃÄÈÉÊËÌÍÎÏÒÓÔÕÖÙÚÛÜ',
               'aaaaaeeeeiiiioooouuuuAAAAEEEEIIIIOOOOUUUU'))
        WHEN 'SOC A RESPONSABILITA LIMITATA'                             THEN 'SRL'
        WHEN 'SOCIETA A RESPONSABILITA LIMITATA UNIPERS.'               THEN 'SRL'
        WHEN 'SOCIETA A RESPONSABILITA LIMITATA CON UNICO SOCIO'        THEN 'SRL'
        WHEN 'SOCIETA A RESPONSABILITA LIMITATA A CAPITALE RIDOTTO'     THEN 'SRL'
        WHEN 'SOCIETA CONSORTILE A RESPONSABILITA LIMITATA'             THEN 'SRL'
        WHEN 'SOCIETA A RESPONSABILITA LIMITATA SEMPLIFICATA'           THEN 'SRLS'
        WHEN 'SOC. PER AZIONI'                                          THEN 'SPA'
        WHEN 'SOCIETA PER AZIONI CON UNICO SOCIO'                       THEN 'SPA'
        WHEN 'SOCIETA ANONIMA'                                          THEN 'SPA'
        WHEN 'SOCIETA EUROPEA'                                          THEN 'SPA'
        WHEN 'SOCIETA CONSORTILE PER AZIONI'                            THEN 'SPA'
        WHEN 'SOC. IN ACCOMANDITA SEMPLICE'                             THEN 'SAS'
        WHEN 'SOCIETA CONSORTILE IN ACCOMANDITA SEMPLICE'               THEN 'SAS'
        WHEN 'SOC. IN NOME COLLETTIVO'                                  THEN 'SNC'
        WHEN 'SOCIETA CONSORTILE IN NOME COLLETTIVO'                    THEN 'SNC'
        WHEN 'SOC. IN ACCOMANDITA PER AZIONI'                           THEN 'SAPA'
        WHEN 'SOC. SEMPLICE'                                            THEN 'SS'
        WHEN 'SOCIETA COPERATIVA'                                       THEN 'COOP'
        WHEN 'SOC. COOP. RESPONSABILITA LIMITATA'                       THEN 'COOP'
        WHEN 'SOC. COOP. RESPONSABILITA ILLIMITATA'                     THEN 'COOP'
        WHEN 'COOPERATIVA SOCIALE'                                      THEN 'COOP'
        WHEN 'PICCOLA SOCIETA COOPERATIVA A RESPONSABILITA LIMITATA'    THEN 'COOP'
        WHEN 'PICCOLA SOCIETA COOPERATIVA'                              THEN 'COOP'
        WHEN 'SOCIETA COOPERATIVA CONSORTILE'                           THEN 'COOP'
        WHEN 'SOCIETA CONSORTILE COOPERATIVA A RESPONSABILITA LIMITATA' THEN 'COOP'
        WHEN 'SOCIETA COOPERATIVA EUROPEA'                              THEN 'COOP'
        WHEN 'CONSORZIO'                                                THEN 'CONSORZIO'
        WHEN 'CONSORZIO CON ATTIVITA ESTERNA'                           THEN 'CONSORZIO'
        WHEN 'IMPRESA INDIVIDUALE'                                      THEN 'IMPRESA IND.'
        WHEN 'PERSONA FISICA'                                           THEN 'IMPRESA IND.'
        WHEN 'IMPRESA A CARATTERE FAMILIARE'                            THEN 'IMPRESA IND.'
        WHEN 'PERSONA FISICA / PROFESSIONISTI'                          THEN 'PROFESSIONISTA'
        WHEN 'PROFESSIONISTI'                                           THEN 'PROFESSIONISTA'
        WHEN 'STUDIO PROFESSIONALE'                                     THEN 'PROFESSIONISTA'
        WHEN 'ASSOCIAZIONE'                                             THEN 'ENTE'
        WHEN 'FONDAZIONE'                                               THEN 'ENTE'
        WHEN 'ONLUS'                                                    THEN 'ENTE'
        WHEN 'ENTE PUBBLICO'                                            THEN 'ENTE PUB.'
        WHEN 'ENTE PUBBLICO ECONOMICO'                                  THEN 'ENTE PUB.'
        WHEN 'SOCIETA ESTERA'                                           THEN 'ESTERO'
        WHEN 'SOGGETTO ESTERO'                                          THEN 'ESTERO'
        ELSE 'ALTRO'
    END                    AS ng, TRIM(anno) AS edizione_ateco,
 """ + GRUPPO_ORIG + """ AS gruppo,
 COALESCE(""" + GRUPPO_25 + """, 'ND') AS gruppo25, CF,
 CAST(ROUND(TRY_CAST(garantito AS DOUBLE)*100) AS BIGINT) AS garantito_cent,
 CASE WHEN isfinite(TRY_CAST(finanziamento AS DOUBLE)) THEN CAST(ROUND(TRY_CAST(finanziamento AS DOUBLE)*100) AS BIGINT) END AS finanziamento_cent
 FROM raw
 WHERE delibera IS NOT NULL AND regione IS NOT NULL
 AND isfinite(TRY_CAST(garantito AS DOUBLE))
), paired AS (
 SELECT *, CASE WHEN finanziamento_cent <> 0
 THEN garantito_cent::DOUBLE/finanziamento_cent END AS rapporto
 FROM base
)
SELECT anno,trimestre,regione,div2,intervento,processo,ng,edizione_ateco,gruppo,gruppo25,
 COUNT(*)::BIGINT AS n_operazioni,
 COUNT(DISTINCT NULLIF(TRIM(CF),''))::BIGINT AS n_imprese_cella,
 SUM(garantito_cent)::BIGINT AS garantito_cent,
 COALESCE(SUM(finanziamento_cent),0)::BIGINT AS finanziamento_cent,
 COUNT(finanziamento_cent)::BIGINT AS n_finanziamenti_validi,
 COALESCE(FSUM(rapporto),0) AS somma_rapporti,
 COUNT(rapporto)::BIGINT AS n_rapporti_validi,
 COALESCE(SUM(garantito_cent) FILTER (WHERE rapporto IS NOT NULL),0)::BIGINT AS garantito_abbinato_cent,
 COALESCE(SUM(finanziamento_cent) FILTER (WHERE rapporto IS NOT NULL),0)::BIGINT AS finanziamento_abbinato_cent,
 COUNT(*) FILTER (WHERE rapporto>1)::BIGINT AS n_rapporti_superiori_uno,
 COUNT(*) FILTER (WHERE finanziamento_cent<=0)::BIGINT AS n_finanziamenti_nonpositivi
FROM paired
GROUP BY anno,trimestre,regione,div2,intervento,processo,ng,edizione_ateco,gruppo,gruppo25
ORDER BY anno,trimestre,regione,div2,intervento,processo,ng,edizione_ateco,gruppo,gruppo25
"""

DISTINCT_SQL = """WITH base AS (
 SELECT YEAR(delibera) AS anno, regione, COALESCE(ATECO_div07,'ND') AS div2,
 COALESCE(""" + GRUPPO_25 + """, 'ND') AS gruppo25,
 NULLIF(TRIM(CF),'') AS CF
 FROM raw
 WHERE delibera IS NOT NULL AND regione IS NOT NULL AND isfinite(TRY_CAST(garantito AS DOUBLE))
)
SELECT CASE GROUPING_ID(anno,regione,div2,gruppo25)
 WHEN 15 THEN 'totale' WHEN 7 THEN 'anno' WHEN 3 THEN 'anno_regione' WHEN 5 THEN 'anno_div2' WHEN 6 THEN 'anno_gruppo25' END AS livello,
 anno,regione,div2,gruppo25, COUNT(DISTINCT CF)::BIGINT AS n_imprese
FROM base
GROUP BY GROUPING SETS ((),(anno),(anno,regione),(anno,div2),(anno,gruppo25))
ORDER BY livello,anno,regione,div2,gruppo25
"""
