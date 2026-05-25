# Power BI Design Guide — Netflix Analytics

> Goal: a dark, executive-grade, Netflix-branded BI experience that
> communicates the catalog story in under 90 seconds per page.

## 1. Design system

### 1.1 Color palette
| Token | Hex | Usage |
|---|---|---|
| Netflix Red | `#E50914` | Primary accent · KPI emphasis · highlight series |
| Crimson Dark | `#831010` | Hover state · diverging mid value |
| Coral Light | `#FF6B6B` | Secondary accent · positive deltas |
| Off-White | `#F5F5F1` | Primary text |
| Slate 60 | `#B3B3B3` | Secondary text · axis labels |
| Slate 40 | `#564D4D` | Borders · grid lines (subtle) |
| Slate 20 | `#2F2F2F` | Card dividers |
| Canvas | `#0B0B0B` | Page background |
| Surface | `#141414` | Card / visual background |
| Good | `#46D369` | Positive delta · upward trend |
| Neutral | `#F5C518` | Flat / warning |
| Bad | `#E50914` | Negative delta · downward trend |

All values are codified in `dashboard/netflix_theme.json`. Import once
via **View → Themes → Browse for themes**.

### 1.2 Typography
| Role | Font | Size | Weight |
|---|---|---|---|
| Page title | Segoe UI Semibold | 22 | 600 |
| Section title | Segoe UI Semibold | 16 | 600 |
| Visual title | Segoe UI Semibold | 12 | 600 |
| KPI callout | Segoe UI Bold | 36 | 700 |
| KPI label | Segoe UI | 11 | 400 |
| Body | Segoe UI | 11 | 400 |
| Axis | Segoe UI | 10 | 400 |

### 1.3 Spacing grid
- Canvas: **1280 × 720** (16 : 9), bleed-free.
- 12-column grid: column = 96 px, gutter = 8 px.
- Card corner radius: **6 px**.
- KPI card height: **96 px**; default visual height: **240 px** or **320 px**.
- Header strip: **64 px** tall, full-bleed, contains logo + page title + global filters indicator.
- Footer strip: **32 px** tall, contains data freshness timestamp + drill-through hint.

### 1.4 Iconography
Use the built-in **Power BI icon library** (Vector). Restrict to:
- Filter, Bookmark, Reset, Drill, Focus, Info.

### 1.5 Motion
- Cross-filter highlight: 200 ms ease-out.
- Page transition (when using bookmarks): 250 ms slide-left.

## 2. Page-by-page layout

Each page follows the same skeleton:

```
┌──────────────────────────────────────────────────────────────────────┐
│  HEADER (64 px)  [LOGO] Netflix Analytics · <Page Title>      [⚙]   │
├──────────────────────────────────────────────────────────────────────┤
│  KPI STRIP (96 px) — 4 to 6 cards                                    │
├──────────────────────────────────────────────────────────────────────┤
│  PRIMARY VISUAL (320 px) — the page's hero chart                     │
├──────────────────────────────────────────────────────────────────────┤
│  SECONDARY VISUALS (240 px) — 2-3 supporting charts side-by-side     │
├──────────────────────────────────────────────────────────────────────┤
│  FOOTER (32 px)  Last refresh: {LastRefreshDate}     Drill →         │
└──────────────────────────────────────────────────────────────────────┘
```

### Page 1 — Executive Overview
| Slot | Visual | Field(s) | Notes |
|---|---|---|---|
| KPI 1 | Card | `[Total Titles]` | Format `#,0` |
| KPI 2 | Card | `[Total Movies]` | sub-label: Movie Share % |
| KPI 3 | Card | `[Total TV Shows]` | |
| KPI 4 | Card | `[Avg Movie Duration]` | suffix " min" |
| KPI 5 | Card | `[Countries Represented]` | |
| KPI 6 | Card | `[Most Common Rating]` | text card |
| Hero | Line + column combo | X: `dim_date[year]`, Col: `[Titles Added]`, Line: `[YoY Growth %]` | Dual y-axis |
| Sec 1 | Donut | Legend: `dim_type[type_name]`, Value: `[Total Titles]` | 60% inner radius |
| Sec 2 | Horizontal bar | Axis: `dim_genre[genre_name]` Top 10, Value: `[Total Titles]` | |
| Sec 3 | Filled map | Location: `dim_country[country_name]`, Color: `[Total Titles]` | |

### Page 2 — Content Trend Analytics
| Slot | Visual | Field(s) |
|---|---|---|
| KPI 1 | Card | `[CAGR 3Y]` |
| KPI 2 | Card | `[Peak Addition Year]` |
| KPI 3 | Card | `[Best Drop Month]` |
| KPI 4 | Card | `[Running Total Titles]` |
| Hero | Area | X: `dim_date[year_month]`, Value: `[Running Total Titles]` |
| Sec 1 | Line | X: year, Series: `dim_type`, Y: `[Titles Added]` |
| Sec 2 | Bar | X: `dim_date[decade]`, Y: `[Total Titles]` |
| Sec 3 | Matrix heatmap | Rows: `dim_date[month_name]`, Cols: year, Values: `[Titles Added]` |

### Page 3 — Genre & Audience Analytics
| Slot | Visual | Field(s) |
|---|---|---|
| KPI 1 | Card | `[Most Popular Genre]` |
| KPI 2 | Card | `[Genre Concentration HHI]` |
| KPI 3 | Card | `[Adult Share %]` |
| KPI 4 | Card | `[Kids+Family Share %]` |
| Hero | Treemap | Group: `dim_genre[genre_name]`, Value: `[Total Titles]` |
| Sec 1 | Matrix | Rows: `dim_genre[genre_name]`, Cols: `dim_rating[audience_tier]`, Value: `[Total Titles]` |
| Sec 2 | Donut | `dim_rating[audience_tier]` × `[Total Titles]` |
| Sec 3 | Stacked bar | Axis: top 10 genres, Legend: `dim_type[type_name]` |

### Page 4 — Country & Global Analytics
| Slot | Visual | Field(s) |
|---|---|---|
| KPI 1 | Card | `[Most Active Country]` |
| KPI 2 | Card | `[Top-5 Country Share %]` |
| KPI 3 | Card | `[International Titles %]` |
| KPI 4 | Card | `[Country Diversity Score]` |
| Hero | Filled map | `dim_country[country_name]` × `[Total Titles]` |
| Sec 1 | Horizontal bar | Top 15 countries |
| Sec 2 | 100% stacked bar | Top 10 countries × `dim_type` split |
| Sec 3 | Line | Year × top 5 countries (slope chart proxy) |

### Page 5 — Director & Cast Insights
| Slot | Visual | Field(s) |
|---|---|---|
| KPI 1 | Card | `[Most Active Director]` |
| KPI 2 | Card | `[Top Actor by Appearances]` |
| KPI 3 | Card | `[Avg Cast Size]` |
| Hero | Bar | Top 15 directors |
| Sec 1 | Bar | Top 15 actors |
| Sec 2 | Matrix | Director × top 5 genres |
| Sec 3 | Custom (Force-directed) | Actor–Actor co-appearance network |

## 3. Slicer strategy

Place slicers in a **collapsible right rail** (160 px wide). Always
sync across pages.

| Slicer | Field | Type | Default |
|---|---|---|---|
| Year added | `dim_date[year]` | Range | last 5 years |
| Type | `dim_type[type_name]` | Buttons | all |
| Audience tier | `dim_rating[audience_tier]` | Buttons | all |
| Region | `dim_country[region]` | Dropdown | all |
| Country | `dim_country[country_name]` | Searchable list | all |

## 4. Bookmarks
- `bm_default` — initial state of every page
- `bm_clear_filters` — reset slicers (bound to a "Reset" button)
- `bm_focus_genre`, `bm_focus_country`, `bm_focus_talent` — pre-filtered states for storytelling
- `bm_mobile` — mobile-layout snapshot

## 5. Drill-through pages
Hidden pages activated from right-click context on:
- Country → "Country Detail" (Page 4 expanded)
- Genre → "Genre Detail" (Page 3 expanded)
- Title row → "Title Card" (single-record sheet)

## 6. Mobile layout
Power BI Desktop → **View → Mobile layout**. Reorder:
1. Top KPI cards (stacked, 2 per row)
2. Hero visual (full width)
3. One secondary visual at a time, swipeable.

## 7. Performance budget
- DAX query duration per visual: ≤ 200 ms (use Performance Analyzer).
- Page initial render: ≤ 2 s.
- Model size: ≤ 50 MB at .pbix scale.
- Avoid bidirectional relationships except on bridges (genre, country).
