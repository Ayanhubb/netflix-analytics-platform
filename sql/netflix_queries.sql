-- =====================================================================
-- Netflix Analytics — SQL Analytics Pack
-- =====================================================================
-- Engine:      SQLite / MySQL (both dialects, ANSI-friendly)
-- Source:      data/cleaned/cleaned_netflix_data.csv  (loaded as `netflix_titles`)
-- Helpers:     data/cleaned/netflix_genres_long.csv     -> `netflix_genres`
--              data/cleaned/netflix_countries_long.csv  -> `netflix_countries`
--              data/cleaned/netflix_cast_long.csv       -> `netflix_cast`
--
-- Run order:
--   1. Section A — Schema bootstrap (idempotent)
--   2. Section B — Load helper (SQLite shell example included as comment)
--   3. Sections C..L — Business queries
--
-- All queries are read-only.
-- =====================================================================


-- ---------------------------------------------------------------------
-- A. Schema bootstrap (SQLite-compatible; MySQL works with minor edits)
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS netflix_titles;
CREATE TABLE netflix_titles (
    show_id            TEXT PRIMARY KEY,
    type               TEXT,
    title              TEXT,
    director           TEXT,
    cast               TEXT,
    country            TEXT,
    date_added         TEXT,            -- ISO date as text in SQLite
    release_year       INTEGER,
    rating             TEXT,
    duration           TEXT,
    listed_in          TEXT,
    description        TEXT,
    year_added         INTEGER,
    month_added        INTEGER,
    day_added          INTEGER,
    month_name_added   TEXT,
    weekday_added      TEXT,
    duration_minutes   INTEGER,
    duration_seasons   INTEGER,
    duration_unit      TEXT,
    is_movie           INTEGER,
    is_tv_show         INTEGER,
    release_decade     TEXT,
    content_age        INTEGER,
    duration_bucket    TEXT,
    primary_country    TEXT,
    cast_count         INTEGER,
    genre_count        INTEGER,
    primary_genre      TEXT,
    audience_maturity  TEXT
);

DROP TABLE IF EXISTS netflix_genres;
CREATE TABLE netflix_genres (
    show_id       TEXT,
    type          TEXT,
    title         TEXT,
    release_year  INTEGER,
    listed_in     TEXT,
    genre         TEXT
);

DROP TABLE IF EXISTS netflix_countries;
CREATE TABLE netflix_countries (
    show_id       TEXT,
    type          TEXT,
    title         TEXT,
    release_year  INTEGER,
    country       TEXT,
    country_name  TEXT
);

DROP TABLE IF EXISTS netflix_cast;
CREATE TABLE netflix_cast (
    show_id       TEXT,
    type          TEXT,
    title         TEXT,
    release_year  INTEGER,
    cast          TEXT,
    actor         TEXT
);

-- ---------------------------------------------------------------------
-- B. Load helper (run from your shell, not inside SQL)
-- ---------------------------------------------------------------------
-- SQLite:
--   .mode csv
--   .import --skip 1 data/cleaned/cleaned_netflix_data.csv   netflix_titles
--   .import --skip 1 data/cleaned/netflix_genres_long.csv    netflix_genres
--   .import --skip 1 data/cleaned/netflix_countries_long.csv netflix_countries
--   .import --skip 1 data/cleaned/netflix_cast_long.csv      netflix_cast
--
-- MySQL:
--   LOAD DATA LOCAL INFILE 'data/cleaned/cleaned_netflix_data.csv'
--   INTO TABLE netflix_titles
--   FIELDS TERMINATED BY ',' ENCLOSED BY '"'
--   LINES TERMINATED BY '\n' IGNORE 1 LINES;

-- =====================================================================
-- C. HEADLINE KPIs
-- =====================================================================

-- C1. Total titles, movies and TV shows
SELECT
    COUNT(*)                                                    AS total_titles,
    SUM(CASE WHEN type = 'Movie'   THEN 1 ELSE 0 END)           AS total_movies,
    SUM(CASE WHEN type = 'Tv Show' THEN 1 ELSE 0 END)           AS total_tv_shows,
    ROUND(AVG(CASE WHEN type = 'Movie' THEN duration_minutes END), 1)
                                                                AS avg_movie_minutes,
    ROUND(AVG(CASE WHEN type = 'Tv Show' THEN duration_seasons END), 2)
                                                                AS avg_seasons_per_show
FROM netflix_titles;


-- =====================================================================
-- D. CONTENT MIX & YEAR-OVER-YEAR GROWTH
-- =====================================================================

-- D1. Titles added per year, split by type
SELECT
    year_added,
    type,
    COUNT(*) AS titles_added
FROM netflix_titles
WHERE year_added IS NOT NULL
GROUP BY year_added, type
ORDER BY year_added, type;

-- D2. YoY growth % of total catalog additions
WITH yearly AS (
    SELECT year_added, COUNT(*) AS titles
    FROM netflix_titles
    WHERE year_added IS NOT NULL
    GROUP BY year_added
)
SELECT
    year_added,
    titles,
    LAG(titles) OVER (ORDER BY year_added) AS prev_titles,
    ROUND( (titles - LAG(titles) OVER (ORDER BY year_added)) * 100.0
           / NULLIF(LAG(titles) OVER (ORDER BY year_added), 0), 2 ) AS yoy_growth_pct
FROM yearly
ORDER BY year_added;


-- =====================================================================
-- E. TOP GENRES
-- =====================================================================

-- E1. Top 10 genres overall
SELECT genre, COUNT(*) AS titles
FROM netflix_genres
GROUP BY genre
ORDER BY titles DESC
LIMIT 10;

-- E2. Top genres by content type
SELECT type, genre, COUNT(*) AS titles
FROM netflix_genres
GROUP BY type, genre
ORDER BY type, titles DESC;

-- E3. Most common genre *combinations* (multi-genre pairs)
WITH paired AS (
    SELECT g1.show_id, g1.genre AS genre_a, g2.genre AS genre_b
    FROM netflix_genres g1
    JOIN netflix_genres g2
      ON g1.show_id = g2.show_id
     AND g1.genre   < g2.genre   -- avoid (A,B) + (B,A) duplicates
)
SELECT genre_a, genre_b, COUNT(*) AS co_occurrences
FROM paired
GROUP BY genre_a, genre_b
ORDER BY co_occurrences DESC
LIMIT 15;


-- =====================================================================
-- F. COUNTRY ANALYSIS
-- =====================================================================

-- F1. Top 15 producing countries
SELECT country_name, COUNT(*) AS titles
FROM netflix_countries
WHERE country_name <> 'Unknown'
GROUP BY country_name
ORDER BY titles DESC
LIMIT 15;

-- F2. Country trend over time (titles added per year per country, top 10)
WITH top_countries AS (
    SELECT country_name
    FROM netflix_countries
    WHERE country_name <> 'Unknown'
    GROUP BY country_name
    ORDER BY COUNT(*) DESC
    LIMIT 10
)
SELECT t.year_added, c.country_name, COUNT(*) AS titles
FROM netflix_titles t
JOIN netflix_countries c ON c.show_id = t.show_id
WHERE c.country_name IN (SELECT country_name FROM top_countries)
  AND t.year_added IS NOT NULL
GROUP BY t.year_added, c.country_name
ORDER BY t.year_added, titles DESC;

-- F3. Movie-vs-TV-show split per country (top 10 by volume)
SELECT
    c.country_name,
    SUM(CASE WHEN t.type = 'Movie'   THEN 1 ELSE 0 END) AS movies,
    SUM(CASE WHEN t.type = 'Tv Show' THEN 1 ELSE 0 END) AS tv_shows,
    COUNT(*)                                              AS total
FROM netflix_titles t
JOIN netflix_countries c ON c.show_id = t.show_id
WHERE c.country_name <> 'Unknown'
GROUP BY c.country_name
ORDER BY total DESC
LIMIT 10;


-- =====================================================================
-- G. RATINGS & AUDIENCE INSIGHTS
-- =====================================================================

-- G1. Rating distribution
SELECT rating, COUNT(*) AS titles
FROM netflix_titles
GROUP BY rating
ORDER BY titles DESC;

-- G2. Audience-maturity mix per content type
SELECT
    audience_maturity,
    SUM(CASE WHEN type = 'Movie'   THEN 1 ELSE 0 END) AS movies,
    SUM(CASE WHEN type = 'Tv Show' THEN 1 ELSE 0 END) AS tv_shows,
    COUNT(*)                                            AS total
FROM netflix_titles
GROUP BY audience_maturity
ORDER BY total DESC;


-- =====================================================================
-- H. DIRECTORS
-- =====================================================================

-- H1. Top 10 directors by title count
SELECT director, COUNT(*) AS titles
FROM netflix_titles
WHERE director <> 'Unknown'
GROUP BY director
ORDER BY titles DESC
LIMIT 10;

-- H2. Directors with multiple genres (creative range)
SELECT t.director,
       COUNT(DISTINCT g.genre) AS distinct_genres,
       COUNT(*)                AS titles
FROM netflix_titles t
JOIN netflix_genres g ON g.show_id = t.show_id
WHERE t.director <> 'Unknown'
GROUP BY t.director
HAVING COUNT(DISTINCT g.genre) >= 3
ORDER BY distinct_genres DESC, titles DESC
LIMIT 15;


-- =====================================================================
-- I. ACTORS
-- =====================================================================

-- I1. Top 15 actors by appearance
SELECT actor, COUNT(*) AS appearances
FROM netflix_cast
GROUP BY actor
ORDER BY appearances DESC
LIMIT 15;


-- =====================================================================
-- J. DURATION ANALYSIS
-- =====================================================================

-- J1. Longest movies in the catalog
SELECT title, primary_country, release_year, duration_minutes
FROM netflix_titles
WHERE type = 'Movie' AND duration_minutes IS NOT NULL
ORDER BY duration_minutes DESC
LIMIT 10;

-- J2. Average movie duration per decade
SELECT release_decade,
       COUNT(*)                                   AS movies,
       ROUND(AVG(duration_minutes), 1)            AS avg_duration_min
FROM netflix_titles
WHERE type = 'Movie' AND duration_minutes IS NOT NULL
GROUP BY release_decade
ORDER BY release_decade;

-- J3. TV shows with the most seasons
SELECT title, primary_country, release_year, duration_seasons
FROM netflix_titles
WHERE type = 'Tv Show' AND duration_seasons IS NOT NULL
ORDER BY duration_seasons DESC
LIMIT 10;


-- =====================================================================
-- K. RELEASE PATTERNS
-- =====================================================================

-- K1. Best month for adding titles (volume)
SELECT month_name_added, COUNT(*) AS titles_added
FROM netflix_titles
WHERE month_name_added IS NOT NULL
GROUP BY month_name_added
ORDER BY titles_added DESC;

-- K2. Day-of-week drop pattern
SELECT weekday_added, COUNT(*) AS titles_added
FROM netflix_titles
WHERE weekday_added IS NOT NULL
GROUP BY weekday_added
ORDER BY titles_added DESC;


-- =====================================================================
-- L. DECADE ANALYSIS
-- =====================================================================

-- L1. Catalog composition by release decade
SELECT release_decade,
       COUNT(*)                                                  AS titles,
       SUM(CASE WHEN type = 'Movie'   THEN 1 ELSE 0 END)         AS movies,
       SUM(CASE WHEN type = 'Tv Show' THEN 1 ELSE 0 END)         AS tv_shows
FROM netflix_titles
WHERE release_decade IS NOT NULL
GROUP BY release_decade
ORDER BY release_decade;

-- L2. Top genre per decade (window function ranking)
WITH genre_decade AS (
    SELECT t.release_decade, g.genre, COUNT(*) AS titles
    FROM netflix_titles t
    JOIN netflix_genres g ON g.show_id = t.show_id
    WHERE t.release_decade IS NOT NULL
    GROUP BY t.release_decade, g.genre
),
ranked AS (
    SELECT release_decade, genre, titles,
           ROW_NUMBER() OVER (PARTITION BY release_decade ORDER BY titles DESC) AS rn
    FROM genre_decade
)
SELECT release_decade, genre, titles
FROM ranked
WHERE rn <= 3
ORDER BY release_decade, rn;
