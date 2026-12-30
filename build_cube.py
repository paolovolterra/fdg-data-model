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
    parser.add_argument('--raccordo', default=str(Path(__file__).resolve().parent/'data/raccordo_ateco2022_2025.csv'),
                        help='CSV codice_2022,codice_2025,gruppo_2025 (MCC format) from the ISTAT 2026 operational table')
    parser.add_argument('--gruppi', default=str(Path(__file__).resolve().parent/'data/gruppi_ateco_validi.csv'),
                        help='CSV edizione,gruppo with the valid 3-digit groups of each ATECO edition')
    parser.add_argument('--fino-a', help='Last decision date included (YYYY-MM-DD), to leave out a partial month')
    parser.add_argument('--escludi-copia', action='append', default=[], metavar='GIORNO=ORIGINALE',
                        help='Drop the rows of a decision date that the source repeats from another date '
                             '(YYYY-MM-DD=YYYY-MM-DD); refused unless at least 99%% of its rows match the original')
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
    raw=con.read_parquet(files, union_by_name=True)
    if args.fino_a:
        import datetime
        datetime.date.fromisoformat(args.fino_a)
        raw=raw.filter(f"delibera < DATE '{args.fino_a}' + INTERVAL 1 DAY")
    for coppia in args.escludi_copia:
        import datetime
        copia, originale = (datetime.date.fromisoformat(x) for x in coppia.split('='))
        raw.create_view('fonte', replace=True)
        campi = ','.join(f'"{c}"' for c in raw.columns if c != 'delibera')
        giorno = lambda g: f"SELECT {campi} FROM fonte WHERE CAST(delibera AS DATE) = DATE '{g}'"
        n = con.sql(f"SELECT COUNT(*) FROM ({giorno(copia)})").fetchone()[0]
        # Multiset comparison on every field except the date: a corrected source file must not be dropped.
        uguali = con.sql(f"SELECT COUNT(*) FROM (({giorno(copia)}) INTERSECT ALL ({giorno(originale)}))").fetchone()[0]
        if n == 0 or uguali < 0.99*n:
            parser.error(f'{copia} is not a copy of {originale}: {uguali} of {n} rows match; source changed, remove the option')
        raw = raw.filter(f"delibera IS NULL OR CAST(delibera AS DATE) <> DATE '{copia}'")
        print(f'Excluded {n} rows dated {copia}: {uguali} match {originale} in every other field')
    raw.create_view('raw')
    con.read_csv(args.raccordo, dtype={'codice_2022':'VARCHAR','codice_2025':'VARCHAR','gruppo_2025':'VARCHAR'}).create_view('raccordo25')
    con.read_csv(args.gruppi, dtype={'edizione':'VARCHAR','gruppo':'VARCHAR'}).create_view('gruppi_validi')
    if con.sql("SELECT COUNT(*) - COUNT(DISTINCT (edizione, gruppo)) FROM gruppi_validi").fetchone()[0]:
        parser.error('Duplicate rows in the valid groups table')
    dup=con.sql("SELECT COUNT(*) - COUNT(DISTINCT codice_2022) FROM raccordo25").fetchone()[0]
    bad=con.sql("SELECT COUNT(*) FROM raccordo25 WHERE NOT regexp_matches(codice_2022,'^[0-9]{6}$') OR NOT regexp_matches(codice_2025,'^[0-9]{6}$')").fetchone()[0]
    if dup or bad:
        parser.error('Conversion table must have one 6-digit codice_2025 per unique 6-digit codice_2022')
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
