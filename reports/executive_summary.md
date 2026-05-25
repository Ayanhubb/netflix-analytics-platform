# Executive Summary — Netflix Movies & TV Shows Analytics

## Project at a glance
An end-to-end, production-grade analytics solution built on the public
Kaggle "Netflix Movies and TV Shows" dataset. The pipeline takes a single
raw CSV, runs it through a **10-stage cleaning and feature-engineering
pipeline**, persists dashboard-ready outputs, and powers a
**5-page Power BI executive dashboard**, a **21-query SQL analytics
pack**, and **13 production-quality visualizations**.

| | |
|---|---|
| **Domain** | Streaming media — content strategy |
| **Dataset** | [Netflix Movies and TV Shows (Kaggle)](https://www.kaggle.com/datasets/shivamb/netflix-shows) |
| **Tech stack** | Python · Pandas · NumPy · Matplotlib · Seaborn · Plotly · SQLite/MySQL · Jupyter · Power BI |
| **Deliverables** | Cleaned CSVs · 3 notebooks · 21 SQL queries · 5-page dashboard spec · KPI catalog · Insight report |
| **Code style** | PEP-8 · Modular · Logged · Validated · No hardcoded paths |

---

## Business problem
Netflix's competitive moat is its catalog. Yet the catalog is a moving
target — titles are added, retired, regionalized and reweighted in the
recommender daily. Programming and regional investment leaders need a
**single, reliable, decision-grade view** of what is in the catalog, how
it has evolved, and where the white space is.

This project answers:
1. **Composition** — what is the current Movie / TV mix, and how is it changing?
2. **Growth** — how fast (and where) is the catalog growing year-over-year?
3. **Geography** — which countries are over- or under-represented?
4. **Audience** — what is the maturity-tier mix? Where are we under-investing?
5. **Talent** — which directors and actors anchor the catalog?
6. **Programming** — what are the best months / days to drop new content?

---

## Solution architecture

```text
data/raw/netflix_titles.csv
        │
        ▼
src/cleaning_pipeline.py    ── load → standardize → impute → dedupe →
        │                      clean_text → parse_dates → parse_duration →
        │                      feature_engineering → validate → export
        ▼
data/cleaned/
   ├── cleaned_netflix_data.csv     ← canonical fact table
   ├── netflix_genres_long.csv      ← long-format for BI
   ├── netflix_countries_long.csv
   ├── netflix_cast_long.csv
   ├── agg_*_summary.csv            ← pre-aggregates
   └── netflix.db                   ← SQLite database
        │
        ├──► notebooks/02_eda_analysis.ipynb    → visuals/*.png + *.html
        ├──► sql/netflix_queries.sql            → 21 business queries
        └──► Power BI dashboard (5 pages)
```

---

## Methodology highlights

- **Pipeline-first design.** Every transformation lives in
  `src/cleaning_pipeline.py` so it can be unit-tested, scheduled or
  containerised. Notebooks merely *call* the pipeline.
- **Resilient ingestion.** UTF-8 / latin-1 fallback, intelligent NA
  imputation per column, validation step that surfaces (rather than
  silently drops) schema breaks.
- **Dashboard-ready outputs.** Long-format CSVs for genres, countries and
  cast eliminate runtime explosions in Power BI.
- **SQL parity.** Every Python KPI has a SQL counterpart in
  `sql/netflix_queries.sql`, validated against a SQLite build.

---

## Key findings

1. **70/30 Movie–TV mix** — movies dominate volume; TV drives retention.
2. **2017–2019 surge** built the modern catalog; growth has since flattened.
3. **US-led supply** with **India / UK / South Korea** as breakout origins.
4. **5-genre concentration** — top 5 tags account for the bulk of titles.
5. **Adult-skewed maturity mix** — Kids / Family under-indexed vs household demand.
6. **Friday-and-Q4 release clustering** creates marketing inefficiency.

Full insights with recommendations: [`business_insights.md`](./business_insights.md).

---

## Engineering quality

- ✅ PEP-8 compliant, type-hinted helpers
- ✅ Logger-based observability (not `print`)
- ✅ Defensive IO (encoding fallback, parent-dir auto-create)
- ✅ No absolute or hardcoded paths
- ✅ Smoke-tested SQL (all 21 queries verified against SQLite)
- ✅ Idempotent pipeline — re-runs are safe
- ✅ Markdown explanations interleaved with every notebook step
- ✅ Reusable functions (helper module + dataclass-based config)

---

## How to reproduce

```bash
git clone <repo>
cd Netflix_Analytics_Project
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1. Place data/raw/netflix_titles.csv (or generate a sample)
python -m src.generate_sample_data

# 2. Run the cleaning + feature pipeline
python -m src.cleaning_pipeline

# 3. Build the SQLite database and run the SQL pack
python -m src.build_sqlite_db
sqlite3 data/cleaned/netflix.db < sql/netflix_queries.sql

# 4. Open and run the notebooks
jupyter notebook notebooks/
```

---

## Why this matters to a hiring manager

This project demonstrates the full **Data Analyst → BI Developer → Data
Engineer** stack on a single dataset:

- **Data engineering** — modular pipeline, validation, persistence.
- **Analytics** — KPI definitions, EDA, statistical visualization.
- **SQL fluency** — window functions, CTEs, self-joins, aggregations.
- **BI** — dashboard architecture, DAX measures, performance budgeting.
- **Communication** — clean READMEs, insight memos, executive narrative.

Every artifact in this repo is recruiter-friendly and ready to be lifted
into a portfolio.
