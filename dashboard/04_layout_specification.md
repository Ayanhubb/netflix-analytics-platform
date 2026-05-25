# Layout Specification — Netflix Analytics Dashboard

Pixel-level layout for each of the 5 pages. Canvas: **1280 × 720**.
Coordinates use top-left origin. Header / footer are repeated on every
page (sync to a "page template" via the Selection pane).

> Symbols: `X` = x-position, `Y` = y-position, `W` = width, `H` = height.

---

## Global page template

| Element | X | Y | W | H | Notes |
|---|---|---|---|---|---|
| Header bar (rect) | 0 | 0 | 1280 | 64 | Fill `#141414`, border-bottom `#1F1F1F` |
| Logo / icon | 16 | 14 | 36 | 36 | PNG `assets/netflix_n.png` |
| Page title | 64 | 18 | 600 | 28 | Text · 22pt Semibold |
| Filter chip strip | 720 | 22 | 460 | 20 | Shows active slicer summary |
| Reset bookmark btn | 1208 | 18 | 56 | 28 | Bookmark → `bm_clear_filters` |
| Footer bar | 0 | 688 | 1280 | 32 | Last refresh + drill hint |
| Slicer rail (panel) | 1100 | 64 | 180 | 624 | Collapsible; bookmark `bm_rail_open` |

---

## Page 1 — Executive Overview

```
┌─────────────────────────── HEADER (0-64) ───────────────────────────┐
├─── KPI 1 ────┬─── KPI 2 ────┬─── KPI 3 ────┬─── KPI 4 ────┬───…────┤  72-168
├──────────── HERO: Year-over-Year Combo Chart ─────────────────────────┤ 184-504
├── DONUT ──┬──── TOP GENRES BAR ──────┬──── FILLED MAP ───────────────┤ 520-688
└─────────────────────────── FOOTER (688-720) ─────────────────────────┘
```

| Slot | Visual | X | Y | W | H |
|---|---|---|---|---|---|
| KPI 1 — Total Titles | Card | 16 | 80 | 200 | 88 |
| KPI 2 — Total Movies | Card | 224 | 80 | 200 | 88 |
| KPI 3 — Total TV Shows | Card | 432 | 80 | 200 | 88 |
| KPI 4 — Avg Duration | Card | 640 | 80 | 200 | 88 |
| KPI 5 — Countries | Card | 848 | 80 | 116 | 88 |
| KPI 6 — Top Rating | Card (text) | 972 | 80 | 116 | 88 |
| Hero — Titles per year + YoY line | Combo | 16 | 184 | 1072 | 320 |
| Sec 1 — Movie vs TV donut | Donut | 16 | 520 | 280 | 168 |
| Sec 2 — Top 10 Genres | H. Bar | 304 | 520 | 400 | 168 |
| Sec 3 — Country map | Filled Map | 712 | 520 | 376 | 168 |
| Slicer rail | (rail) | 1100 | 64 | 180 | 624 |

## Page 2 — Content Trend Analytics

| Slot | Visual | X | Y | W | H |
|---|---|---|---|---|---|
| KPI 1 — CAGR 3Y | Card | 16 | 80 | 200 | 88 |
| KPI 2 — Peak Year | Card | 224 | 80 | 200 | 88 |
| KPI 3 — Best Drop Month | Card | 432 | 80 | 200 | 88 |
| KPI 4 — Running Total | Card | 640 | 80 | 200 | 88 |
| Hero — Cumulative growth | Area | 16 | 184 | 1072 | 320 |
| Sec 1 — Titles/year by type | Line (multi) | 16 | 520 | 528 | 168 |
| Sec 2 — Month × Year heatmap | Matrix | 560 | 520 | 528 | 168 |

## Page 3 — Genre & Audience Analytics

| Slot | Visual | X | Y | W | H |
|---|---|---|---|---|---|
| KPI 1 — Most Popular Genre | Card (text) | 16 | 80 | 264 | 88 |
| KPI 2 — Genre HHI | Card | 288 | 80 | 200 | 88 |
| KPI 3 — Adult Share % | Card | 496 | 80 | 200 | 88 |
| KPI 4 — Kids+Family % | Card | 704 | 80 | 200 | 88 |
| Hero — Genre Treemap | Treemap | 16 | 184 | 720 | 320 |
| Sec 1 — Genre × Audience matrix | Matrix | 744 | 184 | 344 | 320 |
| Sec 2 — Audience donut | Donut | 16 | 520 | 280 | 168 |
| Sec 3 — Genre split by type | Stacked Bar | 304 | 520 | 784 | 168 |

## Page 4 — Country & Global Analytics

| Slot | Visual | X | Y | W | H |
|---|---|---|---|---|---|
| KPI 1 — Most Active Country | Card | 16 | 80 | 264 | 88 |
| KPI 2 — Top-5 Country Share | Card | 288 | 80 | 200 | 88 |
| KPI 3 — International Titles % | Card | 496 | 80 | 200 | 88 |
| KPI 4 — Country Diversity | Card | 704 | 80 | 200 | 88 |
| Hero — Filled Map | Filled Map | 16 | 184 | 720 | 320 |
| Sec 1 — Top 15 producing countries | Bar | 744 | 184 | 344 | 320 |
| Sec 2 — Movie / TV split per top country | 100% Stacked Bar | 16 | 520 | 720 | 168 |
| Sec 3 — Region trend line | Line | 744 | 520 | 344 | 168 |

## Page 5 — Director & Cast Insights

| Slot | Visual | X | Y | W | H |
|---|---|---|---|---|---|
| KPI 1 — Top Director | Card (text) | 16 | 80 | 264 | 88 |
| KPI 2 — Top Actor | Card (text) | 288 | 80 | 264 | 88 |
| KPI 3 — Avg Cast Size | Card | 560 | 80 | 200 | 88 |
| KPI 4 — Director Coverage % | Card | 768 | 80 | 200 | 88 |
| Hero — Top 15 Directors | Bar | 16 | 184 | 528 | 320 |
| Sec 1 — Top 15 Actors | Bar | 560 | 184 | 528 | 320 |
| Sec 2 — Director × Genre matrix | Matrix | 16 | 520 | 528 | 168 |
| Sec 3 — Cast-co-appearance network | Custom (Force) | 560 | 520 | 528 | 168 |

---

## Drill-through pages (hidden)

### Title Detail
- Card: title, type, year, rating, country
- Table: full cast list
- Card: director
- Slicer of comparable titles (same genre + same audience tier)

### Country Detail
- KPIs: titles, movie share, TV share, avg release year
- Line: titles added by year
- Top genres in this country
- Top directors / actors in this country

### Genre Detail
- KPIs: titles, share %, HHI rank
- Map: production geography
- Top 10 titles in this genre (table)
- Audience tier breakdown

---

## Mobile layout (Power BI Desktop → View → Mobile layout)

Stack order (top → bottom):
1. KPI 1 (full width)
2. KPI 2 + KPI 3 (50/50)
3. Hero visual (full width)
4. Sec 1
5. Sec 2
6. Sec 3
7. Slicers (full width, swipeable carousel)
