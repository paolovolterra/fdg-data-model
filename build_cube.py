"""Build aggregate FdG facts and exact distinct counts at supported grains."""
import argparse
import glob
from pathlib import Path
import duckdb
from fdg_model import CUBE_SQL, DISTINCT_SQL


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, help='Glob of normalized source Parquet files')
    parser.add_argument('--output', required=True, help='New cube Parquet path')
    parser.add_argument('--distinct-output', help='New exact distinct-count Parquet path')
    args = parser.parse_args()
    dest = Path(args.output)
    distinct = Path(args.distinct_output) if args.distinct_output else dest.with_name(dest.stem+'_imprese_distinte.parquet')
    if dest.resolve()==distinct.resolve():
        parser.error('Cube and distinct counts require different output paths')
    if dest.exists() or distinct.exists():
        parser.error('Output already exists; choose new paths to preserve previous versions')
    files = sorted(glob.glob(args.source))
    if not files:
        parser.error('No source Parquet files matched')
    con = duckdb.connect()
    con.read_parquet(files, union_by_name=True).create_view('raw')
    required={'delibera','regione','ATECO','anno','ATECO_div07','intervento','processo','impresa','CF','garantito','finanziamento'}
    missing=required-set(con.table('raw').columns)
    if missing:
        parser.error('Missing normalized source columns: '+', '.join(sorted(missing)))
    # Currency precision is validated before converting DOUBLE source values to integer cents.
    invalid=con.sql("""SELECT COUNT(*) FROM raw WHERE
        (garantito IS NOT NULL AND (NOT isfinite(garantito) OR ABS(garantito*100-ROUND(garantito*100))>0.00001))
        OR (finanziamento IS NOT NULL AND (NOT isfinite(finanziamento) OR ABS(finanziamento*100-ROUND(finanziamento*100))>0.00001))
        OR anno IS NULL OR TRIM(anno) NOT IN ('1991','2002','2007','2025')""").fetchone()[0]
    if invalid:
        parser.error('Source contains unexpected currency precision, nonfinite amounts or classification editions')
    dest.parent.mkdir(parents=True,exist_ok=True)
    distinct.parent.mkdir(parents=True,exist_ok=True)
    con.sql(CUBE_SQL).write_parquet(str(dest),compression='zstd')
    con.sql(DISTINCT_SQL).write_parquet(str(distinct),compression='zstd')
    print('Cube:',dest)
    print('Exact distinct counts:',distinct)


if __name__=='__main__':
    main()
