# Power BI Best Practices — Netflix Analytics

A condensed playbook used during the build of this dashboard. Follow
top-to-bottom for new pages or new measures.

## 1. Model

- [ ] **Star schema** — one fact, many dims. No "loose" tables.
- [ ] **Surrogate integer keys**, not text. (Native columns hidden.)
- [ ] **One date table** marked as date table. **Disable** Auto Date/Time
  (File → Options → Data Load).
- [ ] **Hide** every `*_key` column from report view.
- [ ] **Single direction** relationships by default. Use `CROSSFILTER`
  inside measures when you need bidirectional behaviour.
- [ ] **Bridge tables** for any many-to-many relationship (genre, country).
- [ ] Set **data category** for `country_name` to "Country/Region" so
  maps work without geocoding hints.
- [ ] Set **sort-by column** on `audience_tier` and `month_name`.

## 2. DAX

- [ ] One **`_Measures`** table. Never put measures on the fact table.
- [ ] Use **display folders** to group: `Base`, `Time Intelligence`,
  `Growth`, `Ranking`, `Audience`, `Utility`.
- [ ] Prefer **variables** (`VAR ... RETURN`) for readability and to
  avoid recomputation.
- [ ] Prefer **`KEEPFILTERS`** over `FILTER` whenever the filter is a
  simple column predicate — engine pushes it down to storage.
- [ ] Use **`SELECTEDVALUE(col, fallback)`** instead of
  `IF( HASONEVALUE(col), VALUES(col), fallback )`.
- [ ] Don't use **`DISTINCTCOUNT` inside iterators** — cache it in a
  variable first.
- [ ] Avoid **`IFERROR`** in measures — fix the underlying division-by-zero
  with `DIVIDE`.
- [ ] Use **`SWITCH(TRUE(), ...)`** instead of nested `IF`.

## 3. Visuals

- [ ] **Title every visual** with the metric and the granularity
  ("Titles added per year", not "Yearly").
- [ ] **Hide data labels** on cluttered visuals; rely on the tooltip.
- [ ] Use **conditional formatting** with the `KPI Color` measures
  instead of static color rules.
- [ ] **Format → Properties → Background** transparency: 0 (dark theme
  requires opaque cards).
- [ ] Lock visual positions via **Selection pane → padlock icon** to
  avoid accidental drag on touch displays.

## 4. Performance

- [ ] Aim for **≤ 200 ms DAX time per visual** (View → Performance
  Analyzer → Start recording → Refresh visuals).
- [ ] **Reduce visuals per page** — > 12 visuals slow the page below the
  2-second budget.
- [ ] Replace **tables with > 1000 rows** with paginated reports.
- [ ] **Pre-aggregate** anything you compute in measures more than 3x
  on the same page (e.g. compute Running Total in a calculated table).
- [ ] Use **Vertipaq Analyzer** (DAX Studio) for storage / column-size
  audits. Compress strings into integer surrogates where possible.

## 5. Accessibility

- [ ] Set **alt text** on every visual (Format → Accessibility).
- [ ] Maintain **4.5 : 1 contrast** for body text on dark backgrounds.
- [ ] Pair color with **shape, position, or label** for color-blind
  users (don't rely on red/green alone).
- [ ] Set **tab order** via Selection pane so screen-readers go
  KPIs → Hero → Sec1 → Sec2 → Sec3.

## 6. Theme

- [ ] Load `dashboard/netflix_theme.json` once via **View → Themes →
  Browse for themes**.
- [ ] Override only at the visual level — never at the data-point level
  (it leaks into exports).
- [ ] Use the same **3 accent colors** across the report
  (Netflix Red, Crimson Dark, Coral Light).

## 7. Governance

- [ ] Pin a **README page** (hidden in report mode) documenting the
  data sources, refresh cadence and last review date.
- [ ] Use **endorsement & certification** in the Power BI Service.
- [ ] Apply **row-level security** (RLS) if regional teams should only
  see their region — already supported by `dim_country[region]`.

## 8. Common pitfalls (and the fix)

| Symptom | Cause | Fix |
|---|---|---|
| "Couldn't load model" on Service | Date table not marked | Modeling → Mark as Date Table |
| "Limited relationship" warning | Bi-directional bridge | Switch bridge to single direction |
| KPI card shows "(Blank)" | Measure depends on bridge | `CROSSFILTER(..., BOTH)` inside the measure |
| Page > 5 s load | Too many visuals / heavy DAX | Performance Analyzer → kill the worst 3 |
| Country map shows wrong locations | Data category not set | Modeling → Data Category → Country/Region |
| Auto-generated date hierarchies bloat the model | Auto Date/Time enabled | Disable in Options |
| Slicer doesn't filter another visual | Edit interactions disabled | Format → Edit interactions → Filter |
