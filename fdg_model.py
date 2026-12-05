"""FdG aggregate facts: monetary cents and additive components; source view: raw."""

DIMENSIONS = ['anno',
 'trimestre',
 'regione',
 'div2',
 'intervento',
 'processo',
 'ng',
 'edizione_ateco']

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
    END                    AS ng, TRIM(anno) AS edizione_ateco, CF,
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
SELECT anno,trimestre,regione,div2,intervento,processo,ng,edizione_ateco,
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
GROUP BY anno,trimestre,regione,div2,intervento,processo,ng,edizione_ateco
ORDER BY anno,trimestre,regione,div2,intervento,processo,ng,edizione_ateco
"""

DISTINCT_SQL = """WITH base AS (
 SELECT YEAR(delibera) AS anno, regione, COALESCE(ATECO_div07,'ND') AS div2,
 NULLIF(TRIM(CF),'') AS CF
 FROM raw
 WHERE delibera IS NOT NULL AND regione IS NOT NULL AND isfinite(TRY_CAST(garantito AS DOUBLE))
)
SELECT CASE GROUPING_ID(anno,regione,div2)
 WHEN 7 THEN 'totale' WHEN 3 THEN 'anno' WHEN 1 THEN 'anno_regione' WHEN 2 THEN 'anno_div2' END AS livello,
 anno,regione,div2, COUNT(DISTINCT CF)::BIGINT AS n_imprese
FROM base
GROUP BY GROUPING SETS ((),(anno),(anno,regione),(anno,div2))
ORDER BY livello,anno,regione,div2
"""
