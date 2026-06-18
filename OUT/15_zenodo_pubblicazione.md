# Zenodo — piano di pubblicazione

**DOI**: 10.5281/zenodo.20751284  
**ORCID**: 0009-0004-2229-7519

## File da pubblicare

| File | Dimensione | Motivo |
|---|---|---|
| `index.pdf` (da rendere) | ~1 MB | Documento principale |
| `index.html` | 1,4 MB | Versione interattiva (code-fold, CSS) |
| `fdg_cube.parquet` | 4,8 MB | Dato principale — GDPR-safe |
| `build_cube.py` | 6 KB | Riproducibilità |

## File da NON pubblicare
- `OUT/NN_*.md` — note di lavoro interne
- `OUT/99_memo_interno.md` — appunti interni
- FdG parquet sorgente — contengono CF persone fisiche (GDPR)
- `CLAUDE.md`, `AGENTS.md` — infrastruttura interna

## Stato
- PDF: da rendere (typst o latex)
- HTML: già pronto (embed-resources=true, standalone)
- fdg_cube.parquet: pronto
- build_cube.py: pronto
