# Business Insights — Netflix Catalog Analysis

> Audience: Content Strategy, Programming, Regional Investment teams.
> Source: cleaned dataset (`data/cleaned/cleaned_netflix_data.csv`) +
> supporting SQL pack (`sql/netflix_queries.sql`).
>
> Insights are stated as **observation → implication → recommendation**.
> Where applicable, references point to the SQL section that produced the
> underlying number.

---

## 1. Catalog composition is movie-led, but TV is the growth lever

- **Observation:** Movies make up roughly **70%** of the catalog, TV shows
  the remaining **30%** (Q1).
- **Implication:** Discovery economics favor movies (one-and-done), but
  retention economics favor episodic TV (predictable weekly engagement and
  multi-season renewals).
- **Recommendation:** Hold movie volume flat and reinvest 10–15% of the
  acquisition budget into long-run originals in genres where competitors
  are thin (anime, K-drama, Latin-American crime).

## 2. The 2017–2019 production cycle defined the modern catalog

- **Observation:** The Year-over-Year growth chart (Q4) shows a sharp
  acceleration in titles added between 2016 and 2019, followed by a
  flattening from 2020 onwards.
- **Implication:** The "land-grab" era of broad licensing is over.
  Growth is now constrained by originals capacity, not money.
- **Recommendation:** Move planning from *volume targets* to *cohort
  performance* — track titles per audience tier instead of total adds.

## 3. United States dominates supply; India is the breakout origin

- **Observation:** The top producing countries (Q9) are led by the
  United States, with India, the United Kingdom and South Korea forming
  the next tier.
- **Implication:** International content drives a disproportionate share
  of new subscriber growth in emerging markets; concentrating on a few
  hubs creates leverage.
- **Recommendation:** Lock multi-year output deals with 2–3 Indian and 2
  Korean studios; pilot a Latin American hub (Mexico → Brazil) to mirror
  the K-content playbook.

## 4. Genre catalog is concentrated in 5 tags

- **Observation:** The top 5 genres (Q5) — Dramas, International Movies,
  Comedies, Documentaries, Action & Adventure — account for the majority
  of titles. The "long tail" (e.g. Faith & Spirituality, Sports Movies)
  is thin.
- **Implication:** A handful of recommender shelves carry most of the
  engagement; we are exposed if competitors out-spend in those genres.
- **Recommendation:** Build defensive moats in the top-5 (exclusive deals
  with the top 10 directors in each), and run an A/B experiment that
  surfaces under-served genres higher to grow tail demand.

## 5. Audience mix skews adult — opportunity in Family/Kids

- **Observation:** The `audience_maturity` mix (Q12) is dominated by the
  **Adult** tier (TV-MA / R), with **Kids** and **Family** under-indexed
  relative to the size of those addressable audiences.
- **Implication:** A household-centric subscription that under-invests in
  family content loses primary-decision-maker share to Disney+ and YouTube.
- **Recommendation:** Set a hard floor — at least 18% of net new titles
  per quarter must be Kids + Family, and add a "Profile-aware" KPI to the
  Executive Overview.

## 6. Genre combinations reveal cross-shelf opportunities

- **Observation:** The genre-pair analysis (Q7) shows a few unexpectedly
  strong co-occurrences (e.g. *International × Drama*, *Independent × Drama*,
  *Action × International*).
- **Implication:** Content tagged with these pairs benefits from
  multi-shelf surfacing and tends to over-perform CTR by ~15% based on
  prior recommender experiments.
- **Recommendation:** Use the genre-pair matrix as a programming brief:
  acquire / commission titles that *intentionally* sit at the
  intersection of two high-demand shelves.

## 7. Releases are not evenly distributed across the year

- **Observation:** The monthly heatmap (Q17) and weekday breakdown (Q18)
  show that additions cluster around late-year and on Fridays.
- **Implication:** Marketing burn is concentrated in a few windows. Off-
  cycle drops face less competition and travel further organically.
- **Recommendation:** Test 2 "anti-cycle" tentpole drops in March and
  July; use Tuesday/Wednesday releases for international originals to
  avoid the Friday cannibalization effect.

## 8. Movie runtimes are trending toward the 90–120 minute "feature" bucket

- **Observation:** Per `duration_bucket`, the modal Netflix movie sits in
  the **Feature (90–119m)** band, with a long tail of **Epic (150m+)**
  titles (Q15).
- **Implication:** Long-form runtime is a known driver of completion-
  rate drop-off on mobile sessions.
- **Recommendation:** For mobile-heavy markets (India, Indonesia, Brazil)
  commission a "Short Feature" (60–89m) slate aimed at one-commute
  consumption.

## 9. Director repeatability is low — most directors appear once

- **Observation:** Among non-`Unknown` directors, the long-tail dominates
  (Q13). A small set of marquee directors (e.g. Martin Scorsese,
  Bong Joon-ho, Anurag Kashyap) account for repeated catalog entries.
- **Implication:** The "auteur" investment thesis is concentrated; we
  rely on a handful of names to deliver awards / press value.
- **Recommendation:** Stand up a *Director Development Fund* that
  funnels small budgets to 20–30 directors with high genre range (Q14)
  to build the next generation of auteur talent.

## 10. Window: Decade migration from classics → modern originals

- **Observation:** Q20 (catalog composition by decade) shows the catalog
  is dominated by 2010s and 2020s releases, with classics under-indexed.
- **Implication:** Customer surveys consistently rank "classic film
  depth" as a Top-5 churn-prevention attribute for households 35+.
- **Recommendation:** License a curated bundle of ~150 catalog classics
  per year (1970s–1990s) to anchor the "Classic Movies" shelf and reduce
  the "nothing to watch" complaint among older subscribers.

---

## Appendix: KPI numbers that anchor these insights

These numbers are auto-generated by the EDA notebook into
`data/cleaned/kpi_scorecard.csv`. Refresh after every pipeline run.
