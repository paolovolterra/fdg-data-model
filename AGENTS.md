# Repository Guidelines

## Project Structure & Module Organization

This repository builds and documents the Fondo di Garanzia (FdG) analytical cube. The main operational code is `build_cube.py`, which reads source parquet files from `/home/papo/notebooks/files/FdG/*.parquet` and writes `OUT/fdg_cube.parquet`. The methodological report is authored in `index.qmd`; `index.html` is generated and ignored by Git. Supporting citations live in `references.bib`. `OUT/` contains report chapters and generated analytical outputs; avoid editing generated files unless the change is explicitly documentary.

## Build, Test, and Development Commands

Run the cube build with the project Python environment:

```bash
/home/papo/miniconda3/envs/ai3080/bin/python build_cube.py
```

Render the Quarto documentation after changing `index.qmd`:

```bash
quarto render index.qmd --to html
```

Use `git status` before and after changes to confirm which files were touched. The source parquet corpus is external to this repository and must already exist before running the build.

## Coding Style & Naming Conventions

Use straightforward Python with `pandas` and `duckdb`, following the existing script style. Keep derived cube dimensions and measures explicit in SQL so methodology is auditable. Prefer lowercase snake_case for Python variables and output columns, matching existing names such as `n_operazioni`, `garantito_mln`, and `copertura_media`. Keep comments short and focused on non-obvious data modeling decisions.

## Testing Guidelines

There is no separate test suite. Validate changes by running `build_cube.py` and checking the printed totals, cube row count, measure ranges, and output file size. For documentation changes, render `index.qmd` and inspect the generated HTML. If aggregation logic changes, compare key totals against the previous cube or a direct DuckDB query over the source parquet files.

## Commit & Pull Request Guidelines

The current Git history uses concise, imperative commit messages, for example `Initial commit: FdG OLAP data model`. Keep commits focused on one logical change. Pull requests should describe the modeling or documentation change, list commands run for validation, and call out any changes to dimensions, measures, GDPR handling, or source-data assumptions.

## Security & Configuration Tips

Do not commit raw FdG source parquet files, regenerated `OUT/fdg_cube.parquet`, `index.html`, caches, or internal memos. Never expose full codice fiscale values in committed outputs; the cube may use `CF` only for aggregate counts such as `COUNT(DISTINCT CF)`.
