# Visual Interactions & Drill-through

Defines every cross-filter, drill-down, drill-through and bookmark in
the dashboard. Configure under **Format → Edit interactions** in Power
BI Desktop.

## 1. Cross-filtering matrix (per page)

`F` = cross-filter, `H` = highlight, `N` = none.

### Page 1 — Executive Overview
| Source ↓ / Target → | KPI cards | Donut | Top Genres | Filled Map | Hero combo |
|---|---|---|---|---|---|
| Donut (Type) | F | — | F | F | F |
| Top Genres bar | F | F | — | F | F |
| Filled Map | F | F | F | — | F |
| Hero combo | N | N | N | N | — |

KPI cards: source = none (they should always reflect the page filter
context, never their own selection).

### Page 2 — Content Trend
- Area hero filters all secondary visuals (year click → sets `dim_date[year]`).
- Heatmap month click filters everything else.
- KPI cards always honour the page context.

### Page 3 — Genre & Audience
- Treemap genre click filters the matrix + donut + stacked bar.
- Donut audience-tier click filters the matrix + treemap.
- Stacked-bar genre click filters the matrix only.

### Page 4 — Country & Global
- Filled map country click filters top-15 bar + stacked bar + region line.
- Region-line region click filters the map.

### Page 5 — Director & Cast
- Director bar click filters director × genre matrix + cast list.
- Actor bar click filters director × genre matrix.

## 2. Drill-down hierarchies

| Visual | Hierarchy |
|---|---|
| Hero combo (Page 1, 2) | `dim_date[year]` → `dim_date[quarter]` → `dim_date[month]` |
| Region line (Page 4) | `dim_country[region]` → `dim_country[country_name]` |
| Genre × audience matrix (Page 3) | `audience_tier` → `rating_name` |
| Director × Genre matrix (Page 5) | `director` → `title` |

Enable via **Add to Hierarchy** in the visual's axis field.

## 3. Drill-through configuration

| From visual | To page | Field passed |
|---|---|---|
| Page 1 Filled Map → country | `Country Detail` | `dim_country[country_name]` |
| Page 1 Top Genres bar | `Genre Detail` | `dim_genre[genre_name]` |
| Page 3 Treemap → genre | `Genre Detail` | `dim_genre[genre_name]` |
| Page 4 Filled Map → country | `Country Detail` | `dim_country[country_name]` |
| Page 5 Director bar → director | `Title Detail` (filtered) | `fact[director]` |

On each drill-through target page:
- Add the **Drillthrough filter field** in the visualization pane.
- Add a **back button** (Insert → Buttons → Back) bookmarked to the
  originating page.

## 4. Tooltips

### Custom tooltip pages
Build hidden pages sized 320 × 180 and bind them via **Visual format
→ Tooltip → Page**.

| Tooltip page | Bound to | Contents |
|---|---|---|
| `tt_country` | Filled Map + Region line | Card: Top genre · Card: titles · Bar: top 5 directors |
| `tt_genre`   | Treemap + Genre matrix | Card: titles · Bar: top 5 countries · Donut: type split |
| `tt_director`| Director bar           | Card: titles · Card: avg cast size · Bar: top genres |

### Default tooltip enhancements
- **Format → Tooltip → Type: Page** when using custom pages, or "Default"
  with explicit fields otherwise.
- Show **[YoY Arrow]** on every KPI tooltip via conditional formatting
  (`KPI Color YoY` measure).

## 5. Bookmarks

| Bookmark | Captures | Bound to |
|---|---|---|
| `bm_default` | initial state (page open) | "Reset View" button |
| `bm_clear_filters` | empties all slicers | header "↺" icon |
| `bm_focus_genre` | Page 3 with treemap drilled into top genre | "Drill" button |
| `bm_focus_country` | Page 4 with map zoomed to top region | "Drill" button |
| `bm_focus_talent` | Page 5 with top director pre-selected | "Drill" button |
| `bm_mobile_state` | mobile layout snapshot | Mobile devices only |

Configure via **View → Bookmarks**. Bind to a Button via
**Format → Action → Bookmark**.

## 6. Buttons

| Button | Page | Action |
|---|---|---|
| ← Back | Drill-through targets | Action → Type: Back |
| ↺ Reset | All pages (header) | Bookmark `bm_clear_filters` |
| ☰ Slicers | All pages | Bookmark `bm_rail_open` / `bm_rail_closed` |
| ⤓ Export | All pages | Action → Type: Web URL (Power BI Service export endpoint) |

## 7. Sync slicers

**View → Sync slicers**. Tick **Sync** AND **Visible** on every page for:
- Year added
- Type
- Audience tier
- Region

Untick **Visible** but keep **Sync** on the drill-through pages.

## 8. Q&A and Smart Narrative

- Add a **Q&A visual** on Page 1 (bottom-right, hidden under the slicer
  rail) with sample questions:
  - "Top 5 genres last year"
  - "Total titles added in 2022 by country"
  - "Average movie duration by decade"
- Add a **Smart Narrative** to Page 2 to auto-generate a 3-sentence
  description of the trend.
