# Data Model — Netflix Analytics Star Schema

The Power BI model is a **classic star schema** with one fact table,
five dimensions, two bridges (for the many-to-many genre + country
relationships) and a custom date dimension. The schema is materialised
as CSV by `src.build_star_schema` into `data/cleaned/star_schema/`.

## 1. ER diagram

```text
                       ┌─────────────────┐
                       │   dim_date      │
                       │ PK: date_key    │
                       └────────┬────────┘
                                │ 1
                                │  (date_added_key)
                                ▼ *
┌──────────────┐  1   ┌─────────────────────────────┐   *  ┌──────────────┐
│  dim_type    │─────►│   fact_netflix_content      │◄─────│ dim_rating   │
│ PK: type_key │      │ PK: show_id                 │      │ PK:rating_key│
└──────────────┘      │ FK: type_key                │      └──────────────┘
                      │ FK: rating_key              │
                      │ FK: primary_country_key     │      ┌──────────────┐
                      │ FK: date_added_key          │  *   │ dim_country  │
                      │ Measures: duration, age...  │◄─────│PK:country_key│
                      └──────────────┬──────────────┘  1   └──────┬───────┘
                                     │ 1                          │ 1
                                     │                            │
                       ┌─────────────┴───────────┐    ┌───────────┴────────────┐
                       │ bridge_show_genre       │    │ bridge_show_country    │
                       │ FK: show_id             │    │ FK: show_id            │
                       │ FK: genre_key           │    │ FK: country_key        │
                       └──────────┬──────────────┘    └──────────────┬─────────┘
                                  │ *                                │ *
                                  ▼ 1                                ▼ 1
                       ┌──────────────────┐               (back to dim_country)
                       │   dim_genre      │
                       │ PK: genre_key    │
                       └──────────────────┘
```

## 2. Tables

### 2.1 Fact — `fact_netflix_content`
One row per show. Granularity: **show_id**.

| Column | Type | Description | Source |
|---|---|---|---|
| `show_id`              | TEXT (PK) | Netflix show id | raw |
| `title`                | TEXT | Show title | raw |
| `type_key`             | INT (FK → dim_type) | | derived |
| `rating_key`           | INT (FK → dim_rating) | | derived |
| `primary_country_key`  | INT (FK → dim_country) | First country in `country` | derived |
| `date_added_key`       | INT (FK → dim_date) | YYYYMMDD surrogate | derived |
| `release_year`         | INT | Year of release | raw |
| `release_decade`       | TEXT | e.g. `2010s` | engineered |
| `content_age`          | INT | reference year − release year | engineered |
| `duration_minutes`     | INT | for Movies | engineered |
| `duration_seasons`     | INT | for TV shows | engineered |
| `duration_bucket`      | TEXT | Short/Standard/Feature/Long/Epic | engineered |
| `cast_count`           | INT | Credited cast size | engineered |
| `genre_count`          | INT | Number of genre tags | engineered |
| `is_movie`             | INT | 0/1 flag | engineered |
| `is_tv_show`           | INT | 0/1 flag | engineered |

### 2.2 Dim — `dim_date`
Full calendar from 2008-01-01 to today.

Columns: `date_key (PK)`, `date`, `year`, `quarter`, `quarter_name`,
`month`, `month_name`, `month_short`, `day`, `day_of_week`,
`weekday_name`, `is_weekend`, `year_month`, `year_quarter`, `decade`.

> **Mark as Date Table** on the `date` column (Modeling tab) so
> time-intelligence DAX (`SAMEPERIODLASTYEAR`, `TOTALYTD`, etc.) works.

### 2.3 Dim — `dim_type`
`type_key (PK)`, `type_name`, `is_movie`, `is_tv`.

### 2.4 Dim — `dim_rating`
`rating_key (PK)`, `rating_name`, `audience_tier`, `audience_tier_sort`.
Use `audience_tier_sort` as "Sort by column" on `audience_tier` so the
order is *Kids → Family → Teen → Adult*, not alphabetical.

### 2.5 Dim — `dim_genre`
`genre_key (PK)`, `genre_name`.

### 2.6 Dim — `dim_country`
`country_key (PK)`, `country_name`, `region` (e.g. *North America*, *Asia*).

### 2.7 Bridge — `bridge_show_genre`
`show_id (FK)`, `genre_key (FK)`. Used to resolve the many-to-many
relationship between content and genre.

### 2.8 Bridge — `bridge_show_country`
`show_id (FK)`, `country_key (FK)`. Same as above, for country.

## 3. Relationships

| From | To | Cardinality | Cross-filter | Active |
|---|---|---|---|---|
| `fact[type_key]` | `dim_type[type_key]` | Many → One | Single | Yes |
| `fact[rating_key]` | `dim_rating[rating_key]` | Many → One | Single | Yes |
| `fact[primary_country_key]` | `dim_country[country_key]` | Many → One | Single | Yes |
| `fact[date_added_key]` | `dim_date[date_key]` | Many → One | Single | Yes |
| `bridge_show_genre[show_id]` | `fact[show_id]` | Many → One | Single | Yes |
| `bridge_show_genre[genre_key]` | `dim_genre[genre_key]` | Many → One | Single | Yes |
| `bridge_show_country[show_id]` | `fact[show_id]` | Many → One | Single | Yes |
| `bridge_show_country[country_key]` | `dim_country[country_key]` | Many → One | Single | Yes |

> Bridges keep a **single direction** in the schema. Promote to BOTH
> only inside DAX measures via `CROSSFILTER(..., BOTH)` to avoid
> ambiguity and the dreaded *"limited relationship"* errors.

## 4. Build steps in Power BI Desktop

1. **Get Data → Folder** → point to `data/cleaned/star_schema/`. Combine
   all CSVs (each one becomes a table named after its filename).
2. **Model view** → wire up the 8 relationships in the table above.
3. **Modeling → Mark as Date Table** on `dim_date[date]`.
4. **Modeling → Sort by column**: `dim_rating[audience_tier]` by
   `audience_tier_sort`; `dim_date[month_name]` by `dim_date[month]`.
5. Create the **`_Measures`** table (Enter Data → blank) and paste the
   DAX from `02_dax_measures.md`. Move it to the top of the field list
   via right-click → "Move to top".
6. **View → Themes → Browse for themes** → load `netflix_theme.json`.

## 5. Storage & refresh

- All sources are CSV → suitable for **Import mode** (in-memory VertiPaq).
- Model size at full Kaggle scale (8,807 titles): ≈ 3-4 MB.
- For a production deployment, migrate the CSVs to Azure SQL / Blob and
  schedule a **daily refresh** via the Power BI Service gateway.
- Enable **incremental refresh** partitioned on `dim_date[year]` (keep
  last 5 years hot).

## 6. Optimization checklist

| Item | Why |
|---|---|
| Avoid bi-directional filters except on bridges | Prevents ambiguity & "limited" relationships |
| Disable Auto Date/Time | Stops Power BI generating hidden per-year date tables (huge memory saving) |
| Hide `*_key` columns | Cleaner field list for report authors |
| Replace high-cardinality columns with categorical buckets | (`duration_minutes` → `duration_bucket`) |
| Use `SUMMARIZE` / `SUMMARIZECOLUMNS` over nested iterators | Engine-friendly |
| Use Performance Analyzer (View tab) | Find slow visuals; aim < 200 ms DAX time |
