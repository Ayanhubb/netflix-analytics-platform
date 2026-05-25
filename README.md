# Netflix Movies & TV Shows — Production Analytics Project

End-to-end Data Analytics + BI project built on the public Kaggle
[Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows)
dataset. Includes a production-grade Python cleaning pipeline, three
Jupyter notebooks, a 21-query SQL analytics pack, a 5-page Power BI
dashboard spec, KPI catalog, and full business-insight reports.

> Designed to look — and behave — like an enterprise analytics codebase
> suitable for a Data Analyst / BI Analyst / Junior Data Scientist
> portfolio.

---

## Table of contents
- [Project overview](#project-overview)
- [Architecture](#architecture)
- [Tech stack](#tech-stack)
- [Folder structure](#folder-structure)
- [Installation](#installation)
- [Quick start (4 commands)](#quick-start-4-commands)
- [KPIs](#kpis)
- [SQL analytics pack](#sql-analytics-pack)
- [Power BI dashboard](#power-bi-dashboard)
- [Business problem & insights](#business-problem--insights)
- [Engineering quality checklist](#engineering-quality-checklist)
- [Future improvements](#future-improvements)
- [License](#license)

---

## Project overview

The Netflix catalog is the company's competitive moat. This project
turns the raw `netflix_titles.csv` into:

- A **clean, validated, dashboard-ready dataset**
- A **dimensional star schema** with three long-format helper tables
  (genre / country / cast)
- **13 production-quality visualizations** (PNG + interactive Plotly HTML)
- A **5-page executive Power BI dashboard** specification
- A **21-query SQL pack** verified against SQLite
- A **business-insights report** with 10 actionable recommendations

## Architecture

```text
data/raw/netflix_titles.csv
        │
        ▼
src/cleaning_pipeline.py   (10-stage pipeline)
        │
        ▼
data/cleaned/
   ├── cleaned_netflix_data.csv
   ├── netflix_genres_long.csv
   ├── netflix_countries_long.csv
   ├── netflix_cast_long.csv
   ├── agg_*_summary.csv
   ├── kpi_scorecard.csv
   └── netflix.db                      (SQLite, built by src.build_sqlite_db)
        │
        ├──► notebooks/02_eda_analysis.ipynb     → visuals/*.png + *.html
        ├──► sql/netflix_queries.sql              → 21 business queries
        └──► Power BI dashboard (5 pages, see dashboard/)
```

## Tech stack

| Layer | Tools |
|---|---|
| Language | Python 3.11 |
| Data wrangling | pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Plotly |
| Notebook | Jupyter (`.ipynb`) |
| SQL | SQLite (default), MySQL (compatible) |
| BI | Power BI Desktop / Service |
| Style | PEP-8, type hints, logger-based observability |

## Folder structure

```text
Netflix_Analytics_Project/
├── data/
│   ├── raw/                          # netflix_titles.csv lives here
│   └── cleaned/                      # pipeline outputs (CSV + .db)
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_eda_analysis.ipynb
│   └── 03_feature_engineering.ipynb
├── sql/
│   └── netflix_queries.sql           # 21 business queries
├── dashboard/
│   ├── README.md                     # Dashboard package index
│   ├── netflix_dashboard.html        # Interactive 5-page preview (open in browser)
│   ├── netflix_theme.json            # Power BI theme (Netflix dark)
│   ├── 01_design_guide.md            # Colors, typography, grid, motion
│   ├── 02_dax_measures.md            # 50+ DAX measures
│   ├── 03_data_model.md              # Star schema + relationships
│   ├── 04_layout_specification.md    # Pixel-perfect coordinates per page
│   ├── 05_kpi_definitions.md         # 26 KPI catalog
│   ├── 06_visual_interactions.md     # Cross-filter, drill-through, bookmarks
│   ├── 07_best_practices.md          # Model + DAX + perf + a11y
│   ├── 08_business_insights_for_bi.md
│   └── dashboard_requirements.md     # (legacy summary spec)
├── reports/
│   ├── business_insights.md          # 10 insights with recommendations
│   └── executive_summary.md          # Recruiter-friendly summary
├── visuals/                          # PNG + interactive HTML charts
├── src/
│   ├── __init__.py
│   ├── helper_functions.py           # IO, paths, parsing, validation
│   ├── cleaning_pipeline.py          # 10-stage pipeline
│   ├── generate_sample_data.py       # offline-mode dataset generator
│   ├── build_star_schema.py          # CSV → 1 fact + 5 dims + 2 bridges
│   ├── build_sqlite_db.py            # CSV → SQLite loader
│   ├── build_html_dashboard.py       # 5-page interactive HTML dashboard
│   └── run_all.py                    # one-shot orchestrator
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

```bash
git clone <repo-url>
cd Netflix_Analytics_Project

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Quick start (one command)

```bash
# 0. (Optional) Place the real Kaggle file at data/raw/netflix_titles.csv
#    Otherwise, a schema-compatible sample is generated automatically.

# 1. Run everything: clean → star schema → SQLite → HTML dashboard
python -m src.run_all
```

That single command produces:
- `data/cleaned/cleaned_netflix_data.csv` + 3 long tables + 3 aggregates
- `data/cleaned/star_schema/*.csv` (1 fact + 5 dims + 2 bridges) for Power BI
- `data/cleaned/netflix.db` (SQLite — runs the entire SQL pack)
- `dashboard/netflix_dashboard.html` (interactive 5-page preview)

To also refresh the EDA notebooks + static visuals:

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_cleaning.ipynb notebooks/03_feature_engineering.ipynb notebooks/02_eda_analysis.ipynb
```

### Open the interactive dashboard

Double-click `dashboard/netflix_dashboard.html` — it opens in any
browser, no Power BI install needed.

## KPIs

26 KPIs grouped into six categories — Headline, Content Performance,
Growth & Trend, Genre & Audience, Country & Geography, and Talent.

Full definitions, formulas and DAX measure templates are in
[`dashboard/kpi_definitions.md`](dashboard/kpi_definitions.md). A live
scorecard CSV is generated at `data/cleaned/kpi_scorecard.csv` every
time the EDA notebook runs.

## SQL analytics pack

`sql/netflix_queries.sql` contains 21 queries organised into 10 sections:

1. Headline KPIs
2. Content Mix & Year-over-Year Growth (incl. `LAG` window functions)
3. Top Genres (incl. genre co-occurrence via self-join)
4. Country Analysis (filled-map ready)
5. Ratings & Audience Insights
6. Directors (incl. creative-range metric)
7. Actors (top appearances)
8. Duration Analysis (longest movies, decade trend, season ranking)
9. Release Patterns (month + weekday)
10. Decade Analysis (incl. top-N-per-group via `ROW_NUMBER()`)

All 21 queries are smoke-tested against the SQLite build.

## Power BI dashboard

> **Want to see it now without installing Power BI?**
> Open [`dashboard/netflix_dashboard.html`](dashboard/netflix_dashboard.html) — it's a 5-page interactive preview built with Plotly, using the same dark Netflix theme as the .pbix.

A full Power BI production package ships under `dashboard/`:
- Star-schema model (1 fact + 5 dims + 2 bridges) auto-generated by
  `python -m src.build_star_schema` into `data/cleaned/star_schema/`
- 50+ DAX measures in `02_dax_measures.md`
- Drop-in Power BI theme (`netflix_theme.json`)
- Pixel-perfect layout spec, interactions guide, best-practices checklist

See [`dashboard/README.md`](dashboard/README.md) for the full build flow.
The original one-page spec lives in
[`dashboard/dashboard_requirements.md`](dashboard/dashboard_requirements.md):

| Page | Purpose |
|---|---|
| 1. Executive Overview | KPI scorecard + headline trends |
| 2. Content Trends | Year/month heatmaps, weekday patterns |
| 3. Genre Analytics | Treemap + genre × decade matrix |
| 4. Country Analysis | Filled map + regional split |
| 5. Ratings & Audience Insights | Maturity mix + top talent |

Screenshot placeholders for each page are referenced in the spec — drop
in the exported PNGs from Power BI Desktop after building.

### Screenshot placeholders
- `visuals/dashboard_page1_overview.png`
- `visuals/dashboard_page2_trends.png`
- `visuals/dashboard_page3_genres.png`
- `visuals/dashboard_page4_country.png`
- `visuals/dashboard_page5_audience.png`

## Business problem & insights

- **Problem:** Programming and regional-investment leaders need a single
  decision-grade view of the catalog.
- **Output:** Ten insights with explicit "observation → implication →
  recommendation" structure, e.g. *"Audience mix skews adult; commit to
  ≥18% Kids/Family in net new titles per quarter."*

Full insights in [`reports/business_insights.md`](reports/business_insights.md).
Executive narrative in [`reports/executive_summary.md`](reports/executive_summary.md).

## Engineering quality checklist

- [x] Modular `src/` package — every transformation is reusable & testable
- [x] PEP-8 compliant, type-hinted helpers
- [x] Logger-based observability (`setup_logger`) instead of `print`
- [x] Defensive IO (encoding fallback, auto-create parent dirs)
- [x] Dataclass-based pipeline configuration (`PipelineConfig`)
- [x] Validation step that surfaces — not silently drops — schema breaks
- [x] No absolute/hardcoded paths (all paths derived from `PROJECT_ROOT`)
- [x] Idempotent pipeline (safe to re-run)
- [x] All 21 SQL queries smoke-tested against SQLite
- [x] Notebooks executed top-to-bottom with markdown narration
- [x] `requirements.txt` with pinned-range versions

## Future improvements

- Wrap the pipeline in an **Airflow / Prefect / Dagster** DAG with daily
  scheduling.
- Add **unit tests** for `src/helper_functions.py` (e.g. `pytest`).
- Plug a **content-recommender** module (Surprise / LightFM) using the
  cleaned long-format tables.
- Ingest **incremental** updates with a hash-based change-detection layer.
- Replace SQLite with **DuckDB** for sub-second analytics on the full
  Kaggle dataset.
- Publish the Power BI dashboard to a public **Power BI Service**
  workspace and embed it in this README.

## License

This project is released under the MIT License. The underlying dataset is
governed by the [Kaggle dataset license](https://www.kaggle.com/datasets/shivamb/netflix-shows).
