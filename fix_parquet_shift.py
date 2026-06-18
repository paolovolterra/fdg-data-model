"""
Ripara i 3 parquet FdG con colonne shiftate.

Bug: il CSV ha 15 colonne (include "Tipologia di operazione" in col 5),
ma lo script originale usava uno schema 14 colonne → la colonna `impresa`
(denominazione + forma giuridica) veniva persa e tutte le successive shiftavano.

Fix: scarica i CSV originali, li riparsa con COLS_15, drop tipologia_op,
salva in ~/notebooks/files/FdG/ sovrascrivendo i parquet difettosi.
"""
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

BASE_DIR = Path.home() / "notebooks" / "files" / "FdG"
HEADERS  = {"User-Agent": "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36"}

COLS_15 = [
    "impresa", "CF", "intervento", "garantito", "tipologia_op",
    "riserva", "delibera", "finanziamento", "ATECO", "anno",
    "settore", "regione", "prov", "comune", "processo"
]
COLS_14 = [c for c in COLS_15 if c != "tipologia_op"]

TARGETS = {
    "FdG_2012-4.parquet":   "https://www.fondidigaranzia.it/wp-content/uploads/amm_aperta/2012-4.csv",
    "FdG_2017-3.parquet":   "https://www.fondidigaranzia.it/wp-content/uploads/amm_aperta/2017-3.csv",
    "FdG_2020-M10.parquet": "https://www.fondidigaranzia.it/wp-content/uploads/amm_aperta/2020-M10.csv",
}

def to_float_it(s):
    try:
        return float(str(s).replace(".", "").replace(",", ".").strip())
    except Exception:
        return float("nan")

def parse_csv(text):
    n_cols = len(text.splitlines()[0].split(","))
    cols = COLS_15 if n_cols >= 15 else COLS_14
    df = pd.read_csv(
        StringIO(text),
        header=0, sep=",", quotechar='"',
        names=cols,
        dtype=str, na_filter=False,
        skipinitialspace=True, on_bad_lines="skip",
        encoding_errors="replace",
    )
    for c in ("garantito", "finanziamento"):
        if c in df.columns:
            df[c] = df[c].apply(to_float_it)
    df["delibera"] = pd.to_datetime(df["delibera"], errors="coerce", dayfirst=True)
    return df[[c for c in COLS_14 if c in df.columns]]

for fname, url in TARGETS.items():
    out = BASE_DIR / fname
    print(f"\n=== {fname} ===")
    print(f"URL: {url}")
    try:
        resp = requests.get(url, headers=HEADERS, timeout=90)
        resp.raise_for_status()
        text = resp.text
    except Exception as e:
        print(f"[ERRORE download] {e}")
        continue

    n_lines = text.count("\n")
    print(f"CSV scaricato: {len(text):,} byte, ~{n_lines:,} righe")

    df = parse_csv(text)
    before = len(df)
    df = df[df["delibera"].notna()].copy()
    print(f"Righe: {before:,} totali, {len(df):,} con data valida")

    # verifica rapida: garantito deve essere numerico
    n_num = df["garantito"].notna().sum()
    print(f"garantito numerico: {n_num:,}/{len(df):,} ({n_num/len(df)*100:.1f}%)")
    print(f"impresa sample: {df['impresa'].iloc[0][:60]}")
    print(f"garantito range: {df['garantito'].min():.0f} – {df['garantito'].max():.0f}")

    df.to_parquet(out, index=False)
    print(f"Salvato: {out}  ({out.stat().st_size/1e6:.2f} MB)")
    time.sleep(1)

print("\nFine. Riesegui build_cube.py per aggiornare il cubo.")
