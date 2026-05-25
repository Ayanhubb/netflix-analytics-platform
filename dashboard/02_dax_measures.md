# DAX Measures Library — Netflix Analytics

Copy each measure into a dedicated **Measure Table** in Power BI named
`_Measures`. Every measure is grouped by **display folder** so the
fields pane stays organized.

> Convention: measure names use Title Case + spaces; calculated columns
> use snake_case. All measures live on the fact table by default.

---

## Table of contents
1. [Base measures (counts)](#1-base-measures-counts)
2. [Duration measures](#2-duration-measures)
3. [Time-intelligence](#3-time-intelligence)
4. [Growth, CAGR & moving averages](#4-growth-cagr--moving-averages)
5. [Ranking & Top-N](#5-ranking--top-n)
6. [Share-of-total & contribution](#6-share-of-total--contribution)
7. [Genre-level (many-to-many via bridge)](#7-genre-level)
8. [Country-level (many-to-many via bridge)](#8-country-level)
9. [Dynamic titles & labels](#9-dynamic-titles--labels)
10. [Utility & switches](#10-utility--switches)

---

## 1. Base measures (counts)

```DAX
Total Titles =
    DISTINCTCOUNT( fact_netflix_content[show_id] )

Total Movies =
    CALCULATE(
        [Total Titles],
        dim_type[type_name] = "Movie"
    )

Total TV Shows =
    CALCULATE(
        [Total Titles],
        dim_type[type_name] = "Tv Show"
    )

Movie Share % =
    DIVIDE( [Total Movies], [Total Titles] )

TV Show Share % =
    DIVIDE( [Total TV Shows], [Total Titles] )
```

## 2. Duration measures

```DAX
Avg Movie Duration =
    CALCULATE(
        AVERAGE( fact_netflix_content[duration_minutes] ),
        dim_type[type_name] = "Movie"
    )

Median Movie Duration =
    CALCULATE(
        MEDIAN( fact_netflix_content[duration_minutes] ),
        dim_type[type_name] = "Movie"
    )

Avg Seasons per Show =
    CALCULATE(
        AVERAGE( fact_netflix_content[duration_seasons] ),
        dim_type[type_name] = "Tv Show"
    )

Long-Form Share % =
    VAR _long =
        CALCULATE(
            [Total Movies],
            fact_netflix_content[duration_minutes] >= 120
        )
    RETURN DIVIDE( _long, [Total Movies] )
```

## 3. Time-intelligence

Requires `dim_date` marked as a date table on the `date` column.

```DAX
Titles Added =
    -- count of titles whose date_added falls in the filtered period
    CALCULATE( [Total Titles], USERELATIONSHIP( fact_netflix_content[date_added_key], dim_date[date_key] ) )

Titles Added LY =
    CALCULATE( [Titles Added], SAMEPERIODLASTYEAR( dim_date[date] ) )

Titles Added YTD =
    TOTALYTD( [Titles Added], dim_date[date] )

Titles Added MTD =
    TOTALMTD( [Titles Added], dim_date[date] )

Running Total Titles =
    CALCULATE(
        [Titles Added],
        FILTER( ALL( dim_date[date] ), dim_date[date] <= MAX( dim_date[date] ) )
    )
```

## 4. Growth, CAGR & moving averages

```DAX
YoY Growth % =
    DIVIDE( [Titles Added] - [Titles Added LY], [Titles Added LY] )

YoY Growth Abs =
    [Titles Added] - [Titles Added LY]

Titles Added 3M MA =
    AVERAGEX(
        DATESINPERIOD( dim_date[date], MAX( dim_date[date] ), -3, MONTH ),
        [Titles Added]
    )

Titles Added 12M MA =
    AVERAGEX(
        DATESINPERIOD( dim_date[date], MAX( dim_date[date] ), -12, MONTH ),
        [Titles Added]
    )

CAGR 3Y =
VAR _end   = [Titles Added YTD]
VAR _start = CALCULATE( [Titles Added YTD],
              DATEADD( dim_date[date], -3, YEAR ) )
RETURN
    IF( _start > 0,
        POWER( DIVIDE( _end, _start ), 1/3 ) - 1,
        BLANK() )

Peak Addition Year =
    CALCULATE(
        VALUES( dim_date[year] ),
        TOPN( 1, ALL( dim_date[year] ), [Titles Added], DESC )
    )

Best Drop Month =
    CALCULATE(
        VALUES( dim_date[month_name] ),
        TOPN( 1, ALL( dim_date[month_name] ), [Titles Added], DESC )
    )
```

## 5. Ranking & Top-N

```DAX
Genre Rank =
    RANKX(
        ALL( dim_genre[genre_name] ),
        [Total Titles],
        ,
        DESC,
        DENSE
    )

Country Rank =
    RANKX(
        ALL( dim_country[country_name] ),
        [Total Titles],
        ,
        DESC,
        DENSE
    )

Is Top N Genre =
    IF( [Genre Rank] <= [TopN Selected], 1, 0 )

TopN Selected =
    SELECTEDVALUE( 'TopN'[TopN], 10 )   -- bind to a what-if parameter
```

## 6. Share-of-total & contribution

```DAX
Genre Contribution % =
    DIVIDE(
        [Total Titles],
        CALCULATE( [Total Titles], ALL( dim_genre ) )
    )

Country Contribution % =
    DIVIDE(
        [Total Titles],
        CALCULATE( [Total Titles], ALL( dim_country ) )
    )

Genre Concentration HHI =
    -- Herfindahl-Hirschman Index on genre share (0..1)
    SUMX(
        VALUES( dim_genre[genre_name] ),
        VAR _share = [Genre Contribution %] RETURN _share * _share
    )

Top-5 Country Share % =
    VAR _top5 =
        TOPN( 5, ALL( dim_country[country_name] ), [Total Titles], DESC )
    RETURN
        DIVIDE(
            CALCULATE( [Total Titles], KEEPFILTERS( _top5 ) ),
            CALCULATE( [Total Titles], ALL( dim_country ) )
        )
```

## 7. Genre-level (many-to-many via bridge)

The fact table relates to genres via `bridge_show_genre`. Set the
relationship `bridge_show_genre[show_id]` → `fact_netflix_content[show_id]`
to **Single direction (Bridge → Fact)** for filter propagation.

```DAX
Titles per Genre =
    CALCULATE( [Total Titles], CROSSFILTER( bridge_show_genre[show_id], fact_netflix_content[show_id], BOTH ) )

Most Popular Genre =
    CALCULATE(
        VALUES( dim_genre[genre_name] ),
        TOPN( 1, ALL( dim_genre[genre_name] ), [Titles per Genre], DESC )
    )
```

## 8. Country-level (many-to-many via bridge)

```DAX
Titles per Country =
    CALCULATE( [Total Titles], CROSSFILTER( bridge_show_country[show_id], fact_netflix_content[show_id], BOTH ) )

Most Active Country =
    CALCULATE(
        VALUES( dim_country[country_name] ),
        TOPN( 1,
              FILTER( ALL( dim_country[country_name] ), dim_country[country_name] <> "Unknown" ),
              [Titles per Country], DESC )
    )

International Titles % =
    VAR _international =
        CALCULATE( [Total Titles],
                   dim_country[country_name] <> "United States",
                   dim_country[country_name] <> "Unknown" )
    RETURN DIVIDE( _international, [Total Titles] )
```

## 9. Dynamic titles & labels

```DAX
Page Title :=
    "Netflix Analytics — " &
    SELECTEDVALUE( dim_type[type_name], "All Content" ) &
    " · " &
    SELECTEDVALUE( dim_date[year], "All Years" )

Adult Share Label =
    FORMAT( [Adult Share %], "0.0%" ) & " of catalog"

YoY Arrow =
    SWITCH( TRUE(),
        [YoY Growth %] > 0, "▲ " & FORMAT([YoY Growth %], "0.0%"),
        [YoY Growth %] < 0, "▼ " & FORMAT(ABS([YoY Growth %]), "0.0%"),
        "■ 0.0%"
    )
```

## 10. Utility & switches

```DAX
-- Audience-tier filter for genre/audience matrix
Adult Share % =
    DIVIDE(
        CALCULATE( [Total Titles], dim_rating[audience_tier] = "Adult" ),
        [Total Titles]
    )

Kids+Family Share % =
    DIVIDE(
        CALCULATE( [Total Titles],
                   dim_rating[audience_tier] IN { "Kids", "Family" } ),
        [Total Titles]
    )

-- KPI color (use in Conditional formatting)
KPI Color YoY =
    SWITCH( TRUE(),
        [YoY Growth %] > 0.05, "#46D369",
        [YoY Growth %] < -0.05, "#E50914",
        "#F5C518" )

-- Selected measure switch (field-parameter pattern)
Selected Measure =
    SWITCH(
        SELECTEDVALUE( 'Measure Picker'[Measure] ),
        "Titles", [Total Titles],
        "Movies", [Total Movies],
        "TV Shows", [Total TV Shows],
        "Avg Duration", [Avg Movie Duration],
        BLANK()
    )
```

---

## Optimization notes
- **Always wrap** boolean filters in `CALCULATE(..., dim[col] = "x")`
  rather than relying on row context.
- Replace `FILTER( table, ... )` with `KEEPFILTERS` + column predicate
  when possible; the engine pushes it down to the storage layer.
- For very large datasets, materialize `[Running Total Titles]` as a
  pre-aggregated column to avoid per-row context.
- Avoid `DISTINCTCOUNT` inside iterators; use a measure variable.
- Set bridge relationships to **single direction** in the model, then
  flip with `CROSSFILTER(..., BOTH)` only in measures that need it.
