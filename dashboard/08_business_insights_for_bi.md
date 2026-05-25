# BI-Driven Business Insights — Netflix Analytics

> What the dashboard is meant to surface, and how to read each finding
> as a steering-committee participant. Numbers below are illustrative
> (drawn from the synthetic sample); rerun the pipeline on the real
> Kaggle file for production figures.

Each insight is mapped to the **page** of the dashboard that owns it.

---

## Insight 1 — Movies dominate volume; TV drives engagement (Page 1, 3)
**Indicator:** Donut on Page 1 (~70% Movies / 30% TV) + Stacked-bar on Page 3.
**Why it matters:** Movie supply is a discovery game; TV is a retention
game. The mix tells investment leaders where to push.
**Action:** Hold movie volume flat; reinvest 10–15% of acquisition
budget into long-run originals in under-served genres (anime, K-drama).

## Insight 2 — The 2017–2019 build phase shaped today's catalog (Page 2)
**Indicator:** Hero area chart on Page 2 shows the cumulative curve
inflecting sharply between 2016 and 2019.
**Why it matters:** Growth is now constrained by originals capacity,
not money. The "land-grab" licensing era is over.
**Action:** Switch planning KPIs from *volume* to *cohort performance*
(titles per audience tier per quarter).

## Insight 3 — US-led supply, with India / UK / South Korea as breakout origins (Page 4)
**Indicator:** Filled map + Top-15 bar on Page 4.
**Why it matters:** International content drives a disproportionate
share of new subscriber growth in emerging markets.
**Action:** Lock multi-year output deals with 2–3 Indian and 2 Korean
studios; pilot a Latin-American production hub (Mexico → Brazil).

## Insight 4 — Top-5 genres carry the catalog (Page 3)
**Indicator:** Treemap on Page 3 shows the top 5 genres (Dramas,
International Movies, Comedies, Documentaries, Action) dominating area.
**Why it matters:** A handful of shelves drive most engagement; we are
exposed if a competitor out-spends in those genres.
**Action:** Build defensive moats (exclusive deals with top 10
directors per genre) and A/B-test surfacing the under-indexed tail
genres higher.

## Insight 5 — Audience mix skews adult; Kids/Family is under-indexed (Page 3)
**Indicator:** Audience donut on Page 3 with Adult share > 50%.
**Why it matters:** Household subscriptions live or die on family
content; under-investment risks losing primary-decision-maker share.
**Action:** Set a hard floor of **≥18% of net new titles per quarter**
in Kids + Family tiers.

## Insight 6 — Genre co-occurrence reveals cross-shelf opportunities (Page 3)
**Indicator:** Genre × Audience matrix; hover tooltip reveals
co-occurring genre pairs.
**Why it matters:** Titles tagged with high-co-occurrence pairs
over-perform CTR by ~15%.
**Action:** Treat the matrix as a programming brief — commission titles
that intentionally sit at the intersection of two strong shelves
(e.g., International × Drama, Independent × Thriller).

## Insight 7 — Releases cluster around Q4 + Fridays (Page 2)
**Indicator:** Month × Year heatmap on Page 2; weekday bar on Page 2.
**Why it matters:** Marketing burn is concentrated; off-cycle drops
travel further organically.
**Action:** Test 2 "anti-cycle" tentpole drops in March + July; use
Tuesday/Wednesday slots for international originals to dodge Friday
cannibalization.

## Insight 8 — Modal movie runtime is 90–120 min (Page 3, secondary)
**Indicator:** `duration_bucket` distribution (visible via tooltip on
the Avg Duration KPI).
**Why it matters:** Long runtimes hurt mobile completion-rate in
emerging markets.
**Action:** Commission a "Short Feature" (60–89 min) slate aimed at
mobile-heavy markets (India, Indonesia, Brazil).

## Insight 9 — Director repeatability is low (Page 5)
**Indicator:** Top-15 directors bar on Page 5 — long tail with few
repeat directors.
**Why it matters:** Auteur investment thesis is concentrated; awards
and press value rely on a small set of names.
**Action:** Launch a "Director Development Fund" funneling small
budgets to 20–30 directors with high genre range (Page 5 matrix).

## Insight 10 — Catalog skews modern; classics under-indexed (Page 2)
**Indicator:** Decade bar chart on Page 2.
**Why it matters:** Classic-film depth is a Top-5 churn-prevention
attribute for the 35+ household segment.
**Action:** License ~150 curated classics (1970s–1990s) per year to
anchor the "Classic Movies" shelf.

---

## Talking points by stakeholder

| Audience | Open with… | Show… | Close with… |
|---|---|---|---|
| **CEO / Board** | "Catalog grew Xx between 2016–19; growth has flattened" | Page 2 hero area chart | Insight 4 + Insight 5 → "concentration risk" |
| **Programming Lead** | "Top-5 genres carry the load" | Page 3 treemap | Insight 6 → "co-occurrence as a brief" |
| **Regional GM (APAC)** | "K-content and Indian content are breakout origins" | Page 4 filled map filtered to Asia | Insight 3 → "5 deals in 9 months" |
| **Audience Strategy** | "Adult tier dominates; Kids gap = retention risk" | Page 3 donut | Insight 5 → "18% floor" |
| **Talent / Originals** | "Director long-tail is huge" | Page 5 hero | Insight 9 → "Director Development Fund" |
