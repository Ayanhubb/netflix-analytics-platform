# Dashboard — Power BI Production Package

This folder contains **everything needed to build (and verify) the
Netflix Analytics Power BI dashboard**, plus a self-contained
interactive HTML preview you can open in any browser right now.

## What's in here

### 1. The live preview (open this first)
- [`netflix_dashboard.html`](./netflix_dashboard.html) — fully interactive
  5-page dashboard built with Plotly. No Power BI installation needed —
  just double-click to open in any browser. This is a visual proxy for
  the Power BI build so you can show the design to stakeholders before
  you've finished the .pbix.

### 2. Power BI design package (read in order)
1. [`01_design_guide.md`](./01_design_guide.md) — colors, typography, grid, motion, page skeleton
2. [`02_dax_measures.md`](./02_dax_measures.md) — full DAX library (50+ measures)
3. [`03_data_model.md`](./03_data_model.md) — star schema + relationships + build steps
4. [`04_layout_specification.md`](./04_layout_specification.md) — pixel-perfect coordinates per page
5. [`05_kpi_definitions.md`](./05_kpi_definitions.md) — 26 KPIs (definitions + DAX templates)
6. [`06_visual_interactions.md`](./06_visual_interactions.md) — cross-filter / drill-through / bookmarks
7. [`07_best_practices.md`](./07_best_practices.md) — model + DAX + perf + a11y checklist
8. [`08_business_insights_for_bi.md`](./08_business_insights_for_bi.md) — 10 insights mapped to dashboard pages
9. [`netflix_theme.json`](./netflix_theme.json) — drop-in Power BI theme (dark Netflix)

### 3. Legacy / first-pass spec
- [`dashboard_requirements.md`](./dashboard_requirements.md) — original
  one-page summary spec (kept for backward compatibility; superseded
  by the numbered docs above).

## How to build the Power BI dashboard

> Prerequisite: cleaned data + star schema must exist. Run
> `python -m src.run_all` once from the project root.

1. **Install Power BI Desktop (free)** — https://powerbi.microsoft.com/desktop/
2. Open Power BI Desktop → **Get Data → Folder** → select
   `data/cleaned/star_schema/`. Combine and load all 8 CSVs.
3. **Model view** → wire up the 8 relationships per
   [`03_data_model.md`](./03_data_model.md).
4. **Modeling → Mark as Date Table** on `dim_date[date]`.
5. **View → Themes → Browse for themes** → `netflix_theme.json`.
6. Create a `_Measures` table (Home → Enter Data → blank) and paste
   every measure from [`02_dax_measures.md`](./02_dax_measures.md).
7. Build the 5 pages following
   [`04_layout_specification.md`](./04_layout_specification.md) and
   [`01_design_guide.md`](./01_design_guide.md).
8. Configure interactions per
   [`06_visual_interactions.md`](./06_visual_interactions.md).
9. Save as `dashboard/netflix_analytics.pbix`.
10. Publish to Power BI Service when ready.

## Want to skip Power BI?

Open `netflix_dashboard.html` in your browser. It's a faithful preview
of the same 5 pages built with Plotly — interactive charts, KPI cards,
the dark Netflix theme — all in one ~170 KB file.
