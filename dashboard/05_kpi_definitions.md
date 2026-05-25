# KPI Definitions — Netflix Analytics

This document is the single source of truth for every KPI surfaced in the
Power BI dashboard, the Jupyter notebooks and the SQL pack. Each KPI is
defined with: business meaning, calculation, source column(s), grain, and
the file/query that owns it.

> Naming convention: `snake_case` in code, `Title Case` on the dashboard.

---

## 1. Headline KPIs (Executive Overview page)

| # | KPI | Definition | Formula | Source | Grain |
|---|---|---|---|---|---|
| 1 | **Total Titles** | All unique pieces of content in the catalog | `COUNT(DISTINCT show_id)` | `netflix_titles` | Catalog |
| 2 | **Total Movies** | Movies in the catalog | `COUNT(*) WHERE type = 'Movie'` | `netflix_titles.type` | Catalog |
| 3 | **Total TV Shows** | TV shows in the catalog | `COUNT(*) WHERE type = 'Tv Show'` | `netflix_titles.type` | Catalog |
| 4 | **Movie Share %** | Movies as a % of total | `Total Movies / Total Titles` | derived | Catalog |
| 5 | **Countries Represented** | Distinct producing countries | `COUNT(DISTINCT country_name)` from `netflix_countries` | long table | Catalog |
| 6 | **Unique Genres** | Distinct genre tags in `listed_in` | `COUNT(DISTINCT genre)` from `netflix_genres` | long table | Catalog |
| 7 | **Catalog Span (years)** | Range between oldest and newest release | `MAX(release_year) − MIN(release_year)` | `netflix_titles.release_year` | Catalog |

## 2. Content Performance KPIs

| # | KPI | Definition | Formula |
|---|---|---|---|
| 8 | **Avg Movie Duration (min)** | Mean runtime for movies | `AVG(duration_minutes) WHERE type='Movie'` |
| 9 | **Median Movie Duration (min)** | More robust runtime measure | `MEDIAN(duration_minutes) WHERE type='Movie'` |
| 10 | **Avg Seasons per TV Show** | Show longevity proxy | `AVG(duration_seasons) WHERE type='Tv Show'` |
| 11 | **% Long-Form (≥120m)** | Share of feature/epic-length movies | `COUNT(duration_minutes >= 120) / Total Movies` |

## 3. Growth & Trend KPIs

| # | KPI | Definition | Formula |
|---|---|---|---|
| 12 | **Titles Added (YTD)** | Titles added in the current year | `COUNT(*) WHERE year_added = YEAR(TODAY())` |
| 13 | **YoY Growth %** | Growth in additions vs previous year | `(this_year_titles − last_year_titles) / last_year_titles` |
| 14 | **3-Yr CAGR of Catalog** | Compound annual growth rate | `(end/start)^(1/3) − 1` |
| 15 | **Peak Addition Year** | Year with the largest catalog growth | `ARGMAX year_added BY COUNT(*)` |
| 16 | **Best Drop Month** | Calendar month with most additions | `ARGMAX month_name_added BY COUNT(*)` |

## 4. Genre & Audience KPIs

| # | KPI | Definition | Formula |
|---|---|---|---|
| 17 | **Most Popular Genre** | Genre with the most titles | `ARGMAX genre BY COUNT(*)` (from `netflix_genres`) |
| 18 | **Genre Concentration (HHI)** | Herfindahl–Hirschman Index on genre share | `Σ (genre_share)²`  |
| 19 | **Adult Content Share %** | Share of titles rated `R / TV-MA / NC-17` | derived via `audience_maturity = 'Adult'` |
| 20 | **Kids/Family Share %** | Share of titles in Kids + Family tiers | derived |

## 5. Country & Geography KPIs

| # | KPI | Definition | Formula |
|---|---|---|---|
| 21 | **Most Active Country** | Country producing the most titles | `ARGMAX country_name BY COUNT(*)` (excluding `Unknown`) |
| 22 | **Top-5 Country Share %** | Share of catalog from top 5 countries | derived |
| 23 | **International Titles %** | Titles whose primary country is **not** USA | `COUNT(primary_country != 'United States') / Total` |

## 6. Talent KPIs

| # | KPI | Definition | Formula |
|---|---|---|---|
| 24 | **Top Director** | Director with most titles | `ARGMAX director BY COUNT(*)` (excluding `Unknown`) |
| 25 | **Top Actor (by appearances)** | Most-credited actor | `ARGMAX actor BY COUNT(*)` (from `netflix_cast`) |
| 26 | **Avg Cast Size** | Mean cast members per title | `AVG(cast_count)` |

---

## DAX measure templates (Power BI)

```DAX
Total Titles          = DISTINCTCOUNT(netflix_titles[show_id])
Total Movies          = CALCULATE([Total Titles], netflix_titles[type] = "Movie")
Total TV Shows        = CALCULATE([Total Titles], netflix_titles[type] = "Tv Show")

Avg Movie Duration    =
    CALCULATE( AVERAGE(netflix_titles[duration_minutes]),
               netflix_titles[type] = "Movie" )

YoY Growth %          =
VAR _this = CALCULATE([Total Titles], FILTER(ALL(netflix_titles), netflix_titles[year_added] = SELECTEDVALUE(netflix_titles[year_added])))
VAR _prev = CALCULATE([Total Titles], FILTER(ALL(netflix_titles), netflix_titles[year_added] = SELECTEDVALUE(netflix_titles[year_added]) - 1))
RETURN DIVIDE(_this - _prev, _prev)

Adult Content Share % =
    DIVIDE(
        CALCULATE([Total Titles], netflix_titles[audience_maturity] = "Adult"),
        [Total Titles]
    )
```
