"""Build a Power-BI-ready star schema from the cleaned Netflix dataset.

The cleaning pipeline emits a wide, denormalized table. Power BI / Tableau
work best on a **star schema**: one fact table joined to several
dimension tables by surrogate keys.

This script generates that schema into ``data/cleaned/star_schema/`` as
CSV files that can be imported directly into Power BI Desktop:

    star_schema/
    ├── fact_netflix_content.csv      (one row per show)
    ├── dim_date.csv                  (full calendar 2008-01-01 .. today)
    ├── dim_type.csv                  (Movie / TV Show)
    ├── dim_rating.csv                (TV-MA, PG-13, ... + audience tier)
    ├── dim_genre.csv                 (unique genres, surrogate keys)
    ├── dim_country.csv               (unique countries, surrogate keys)
    ├── bridge_show_genre.csv         (many-to-many bridge)
    └── bridge_show_country.csv       (many-to-many bridge)

Run:
    python -m src.build_star_schema
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from .helper_functions import (
    CLEANED_DATA_DIR,
    explode_multivalue,
    safe_read_csv,
    safe_to_csv,
    setup_logger,
)


_LOGGER = setup_logger("netflix_analytics.star_schema")

STAR_DIR: Path = CLEANED_DATA_DIR / "star_schema"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _surrogate_key(values: pd.Series, prefix: str) -> pd.DataFrame:
    """Return a (value, surrogate_key) lookup DataFrame, alphabetically stable."""
    unique = sorted(v for v in values.dropna().unique() if str(v).strip())
    return pd.DataFrame({
        f"{prefix}_key": range(1, len(unique) + 1),
        f"{prefix}_name": unique,
    })


# ---------------------------------------------------------------------------
# Calendar dimension
# ---------------------------------------------------------------------------
def build_dim_date(start: date = date(2008, 1, 1),
                   end: date | None = None) -> pd.DataFrame:
    """Generate a full calendar table with the columns Power BI expects."""
    end = end or date.today()
    rng = pd.date_range(start=start, end=end, freq="D")
    df = pd.DataFrame({"date": rng})

    df["date_key"]      = df["date"].dt.strftime("%Y%m%d").astype(int)
    df["year"]          = df["date"].dt.year
    df["quarter"]       = df["date"].dt.quarter
    df["quarter_name"]  = "Q" + df["quarter"].astype(str)
    df["month"]         = df["date"].dt.month
    df["month_name"]    = df["date"].dt.month_name()
    df["month_short"]   = df["date"].dt.strftime("%b")
    df["day"]           = df["date"].dt.day
    df["day_of_week"]   = df["date"].dt.dayofweek + 1
    df["weekday_name"]  = df["date"].dt.day_name()
    df["is_weekend"]    = df["day_of_week"].isin([6, 7]).astype(int)
    df["year_month"]    = df["date"].dt.strftime("%Y-%m")
    df["year_quarter"]  = df["year"].astype(str) + "-Q" + df["quarter"].astype(str)
    df["decade"]        = (df["year"] // 10 * 10).astype(str) + "s"

    cols = [
        "date_key", "date", "year", "quarter", "quarter_name", "month",
        "month_name", "month_short", "day", "day_of_week", "weekday_name",
        "is_weekend", "year_month", "year_quarter", "decade",
    ]
    return df[cols]


# ---------------------------------------------------------------------------
# Dimension builders
# ---------------------------------------------------------------------------
def build_dim_type(fact: pd.DataFrame) -> pd.DataFrame:
    types = sorted(fact["type"].dropna().unique())
    return pd.DataFrame({
        "type_key":  range(1, len(types) + 1),
        "type_name": types,
        "is_movie":  [int(t == "Movie")   for t in types],
        "is_tv":     [int(t == "Tv Show") for t in types],
    })


def build_dim_rating(fact: pd.DataFrame) -> pd.DataFrame:
    df = (
        fact[["rating", "audience_maturity"]]
        .dropna(subset=["rating"])
        .drop_duplicates()
        .sort_values(["audience_maturity", "rating"])
        .reset_index(drop=True)
    )
    df.insert(0, "rating_key", range(1, len(df) + 1))
    df = df.rename(columns={"rating": "rating_name",
                            "audience_maturity": "audience_tier"})

    tier_sort = {"Kids": 1, "Family": 2, "Teen": 3, "Adult": 4,
                 "Other": 5, "Unknown": 6}
    df["audience_tier_sort"] = df["audience_tier"].map(tier_sort).fillna(99).astype(int)
    return df


def build_dim_genre(fact: pd.DataFrame) -> pd.DataFrame:
    genres = explode_multivalue(fact, "listed_in", new_column="genre")
    return _surrogate_key(genres["genre"], prefix="genre")


def build_dim_country(fact: pd.DataFrame) -> pd.DataFrame:
    countries = explode_multivalue(fact, "country", new_column="country_name")
    countries = countries[countries["country_name"] != "Unknown"]
    dim = _surrogate_key(countries["country_name"], prefix="country")

    region_map = _country_region_map()
    dim["region"] = dim["country_name"].map(region_map).fillna("Other")
    return dim


# ---------------------------------------------------------------------------
# Bridge tables (many-to-many)
# ---------------------------------------------------------------------------
def build_bridge_show_genre(fact: pd.DataFrame, dim_genre: pd.DataFrame) -> pd.DataFrame:
    genres = explode_multivalue(fact[["show_id", "listed_in"]], "listed_in",
                                new_column="genre_name")
    bridge = genres.merge(dim_genre, on="genre_name", how="left")
    return bridge[["show_id", "genre_key"]].drop_duplicates().reset_index(drop=True)


def build_bridge_show_country(fact: pd.DataFrame, dim_country: pd.DataFrame) -> pd.DataFrame:
    countries = explode_multivalue(fact[["show_id", "country"]], "country",
                                   new_column="country_name")
    countries = countries[countries["country_name"] != "Unknown"]
    bridge = countries.merge(dim_country, on="country_name", how="left")
    bridge = bridge.dropna(subset=["country_key"])
    bridge["country_key"] = bridge["country_key"].astype(int)
    return bridge[["show_id", "country_key"]].drop_duplicates().reset_index(drop=True)


# ---------------------------------------------------------------------------
# Fact table
# ---------------------------------------------------------------------------
def build_fact(fact: pd.DataFrame,
               dim_type: pd.DataFrame,
               dim_rating: pd.DataFrame,
               dim_country: pd.DataFrame) -> pd.DataFrame:
    """Foreign-key the fact table to its dimensions."""
    type_lookup    = dim_type.set_index("type_name")["type_key"]
    rating_lookup  = dim_rating.set_index("rating_name")["rating_key"]
    country_lookup = dim_country.set_index("country_name")["country_key"]

    f = fact.copy()
    f["type_key"]            = f["type"].map(type_lookup).astype("Int64")
    f["rating_key"]          = f["rating"].map(rating_lookup).astype("Int64")
    f["primary_country_key"] = f["primary_country"].map(country_lookup).astype("Int64")
    f["date_added_key"] = (
        pd.to_datetime(f["date_added"], errors="coerce")
          .dt.strftime("%Y%m%d")
    )
    f["date_added_key"] = pd.to_numeric(f["date_added_key"], errors="coerce").astype("Int64")

    keep = [
        "show_id", "title", "type_key", "rating_key", "primary_country_key",
        "date_added_key", "release_year", "release_decade", "content_age",
        "duration_minutes", "duration_seasons", "duration_bucket",
        "cast_count", "genre_count", "is_movie", "is_tv_show",
    ]
    return f[keep]


# ---------------------------------------------------------------------------
# Country -> region (minimal hand-curated map for common cases)
# ---------------------------------------------------------------------------
def _country_region_map() -> dict[str, str]:
    return {
        # Americas
        "United States": "North America", "Canada": "North America",
        "Mexico": "Latin America", "Brazil": "Latin America",
        "Argentina": "Latin America", "Colombia": "Latin America",
        "Chile": "Latin America", "Peru": "Latin America",
        # Europe
        "United Kingdom": "Europe", "France": "Europe", "Germany": "Europe",
        "Spain": "Europe", "Italy": "Europe", "Netherlands": "Europe",
        "Sweden": "Europe", "Norway": "Europe", "Denmark": "Europe",
        "Poland": "Europe", "Belgium": "Europe", "Russia": "Europe",
        "Ireland": "Europe", "Switzerland": "Europe",
        # Asia
        "India": "Asia", "Japan": "Asia", "South Korea": "Asia",
        "China": "Asia", "Hong Kong": "Asia", "Taiwan": "Asia",
        "Thailand": "Asia", "Indonesia": "Asia", "Philippines": "Asia",
        "Vietnam": "Asia", "Singapore": "Asia", "Malaysia": "Asia",
        # MENA
        "Turkey": "MENA", "Egypt": "MENA", "Saudi Arabia": "MENA",
        "United Arab Emirates": "MENA", "Lebanon": "MENA", "Israel": "MENA",
        # Africa
        "Nigeria": "Africa", "South Africa": "Africa", "Kenya": "Africa",
        "Ghana": "Africa",
        # Oceania
        "Australia": "Oceania", "New Zealand": "Oceania",
    }


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------
def build_star_schema() -> Path:
    src = CLEANED_DATA_DIR / "cleaned_netflix_data.csv"
    if not src.exists():
        raise FileNotFoundError(
            "Run `python -m src.cleaning_pipeline` first to produce the "
            "cleaned dataset that feeds the star schema."
        )
    STAR_DIR.mkdir(parents=True, exist_ok=True)

    fact_raw = safe_read_csv(src)
    fact_raw["date_added"] = pd.to_datetime(fact_raw["date_added"], errors="coerce")

    _LOGGER.info("Building dimensions...")
    dim_date    = build_dim_date()
    dim_type    = build_dim_type(fact_raw)
    dim_rating  = build_dim_rating(fact_raw)
    dim_genre   = build_dim_genre(fact_raw)
    dim_country = build_dim_country(fact_raw)

    _LOGGER.info("Building bridges...")
    bridge_genre   = build_bridge_show_genre(fact_raw, dim_genre)
    bridge_country = build_bridge_show_country(fact_raw, dim_country)

    _LOGGER.info("Building fact table...")
    fact = build_fact(fact_raw, dim_type, dim_rating, dim_country)

    tables = {
        "fact_netflix_content":   fact,
        "dim_date":               dim_date,
        "dim_type":               dim_type,
        "dim_rating":             dim_rating,
        "dim_genre":              dim_genre,
        "dim_country":            dim_country,
        "bridge_show_genre":      bridge_genre,
        "bridge_show_country":    bridge_country,
    }
    for name, df in tables.items():
        path = STAR_DIR / f"{name}.csv"
        safe_to_csv(df, path)
        _LOGGER.info("  %-25s %6d rows", name, len(df))

    _LOGGER.info("Star schema written to %s", STAR_DIR)
    return STAR_DIR


if __name__ == "__main__":  # pragma: no cover
    build_star_schema()
