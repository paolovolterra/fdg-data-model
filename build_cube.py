import duckdb, os, sys
import pandas as pd

SRC  = "/home/papo/notebooks/files/FdG/*.parquet"
OUT  = "/home/papo/notebooks/ClaudeCode/2026/202606/20260618_FdgDataModel/OUT"
DEST = f"{OUT}/fdg_cube.parquet"

con = duckdb.connect()

# --- conteggio base ---
n_tot = con.execute(f"SELECT COUNT(*) FROM read_parquet('{SRC}', union_by_name=True)").fetchone()[0]
n_6   = con.execute(f"SELECT COUNT(*) FROM read_parquet('{SRC}', union_by_name=True) WHERE LENGTH(ATECO)=6").fetchone()[0]
n_nd  = n_tot - n_6
print(f"Righe totali:        {n_tot:>10,}")
print(f"Righe ATECO 6-digit: {n_6:>10,}  ({n_6/n_tot*100:.1f}%)")
print(f"Righe ATECO n.d.:    {n_nd:>10,}  ({n_nd/n_tot*100:.1f}%)  → div2='ND'")

cubo = con.execute(f"""
SELECT
    -- DIMENSIONI
    YEAR(delibera)         AS anno,
    QUARTER(delibera)      AS trimestre,
    regione,
    CASE WHEN LENGTH(ATECO) = 6 THEN LEFT(ATECO, 2) ELSE 'ND' END AS div2,
    intervento,
    processo,
    -- Natura giuridica: stessa logica di fdgq (UPPER+normalize, 18 categorie)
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
    END                    AS ng,

    -- MISURE
    COUNT(*)                                           AS n_operazioni,
    COUNT(DISTINCT CF)                                 AS n_imprese,
    ROUND(SUM(TRY_CAST(garantito AS DOUBLE))    / 1e6, 3)                   AS garantito_mln,
    ROUND(SUM(TRY_CAST(finanziamento AS DOUBLE))/ 1e6, 3)                   AS finanziamento_mln,
    ROUND(AVG(TRY_CAST(garantito AS DOUBLE)),          0)                   AS importo_medio,
    ROUND(AVG(TRY_CAST(garantito AS DOUBLE) /
              NULLIF(TRY_CAST(finanziamento AS DOUBLE),0)), 4)               AS copertura_media

FROM read_parquet('{SRC}', union_by_name=True)
WHERE delibera     IS NOT NULL
  AND regione      IS NOT NULL
  AND TRY_CAST(garantito AS DOUBLE) IS NOT NULL
GROUP BY 1,2,3,4,5,6,7
ORDER BY 1,2,3,4,5,6,7
""").df()

# --- statistiche cubo ---
print(f"\nRighe cubo:          {len(cubo):>10,}")
print(f"Fattore riduzione:   {n_6/len(cubo):>10.0f}x")
print(f"\nMisure — range:")
print(f"  n_operazioni:    {cubo.n_operazioni.min():.0f} – {cubo.n_operazioni.max():.0f}")
print(f"  garantito_mln:   {cubo.garantito_mln.min():.3f} – {cubo.garantito_mln.max():.1f}")
print(f"  copertura_media: {cubo.copertura_media.min():.2f} – {cubo.copertura_media.max():.2f}")

print(f"\nSample (top 5 per n_operazioni):")
print(cubo.nlargest(5, 'n_operazioni')[
    ['anno','trimestre','regione','div2','intervento','n_operazioni','garantito_mln','copertura_media']
].to_string(index=False))

# --- salva ---
cubo.to_parquet(DEST, index=False)
size_mb = os.path.getsize(DEST) / 1e6
print(f"\nSalvato: {DEST}")
print(f"Dimensione file: {size_mb:.2f} MB")
