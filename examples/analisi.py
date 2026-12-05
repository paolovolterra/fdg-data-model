"""Read the distributed cube; aggregate components before calculating indicators."""
from pathlib import Path
import duckdb

root = Path(__file__).resolve().parents[1]
con = duckdb.connect()
con.read_parquet(str(root/'data/fdg_cube.parquet')).create_view('fdg')
con.read_parquet(str(root/'data/imprese_distinte.parquet')).create_view('imprese')

annual = con.sql("""
SELECT anno,
 SUM(n_operazioni)::BIGINT AS n_operazioni,
 SUM(garantito_cent)/100.0 AS garantito_eur,
 SUM(finanziamento_cent)/100.0 AS finanziamento_eur,
 SUM(garantito_cent)/100.0/NULLIF(SUM(n_operazioni),0) AS importo_medio_garantito_eur,
 SUM(finanziamento_cent)/100.0/NULLIF(SUM(n_finanziamenti_validi),0) AS importo_medio_finanziamento_eur,
 SUM(somma_rapporti)/NULLIF(SUM(n_rapporti_validi),0) AS copertura_media,
 SUM(garantito_abbinato_cent)::DOUBLE/NULLIF(SUM(finanziamento_abbinato_cent),0) AS rapporto_somme_abbinato,
 SUM(n_rapporti_superiori_uno)::BIGINT AS n_rapporti_superiori_uno
FROM fdg GROUP BY anno ORDER BY anno
""").df()
print(annual.to_string(index=False))

# Use one exact supported grain; do not sum distinct counts from other grains.
firms = con.sql("""
 SELECT anno,n_imprese FROM imprese WHERE livello='anno' ORDER BY anno
""").df()
print(firms.to_string(index=False))
