"""End-to-end cleaning + feature-engineering pipeline for the Netflix dataset.

The pipeline is intentionally split into small, individually testable stages
so it can be reused from notebooks, called from a CLI, or wrapped in an
orchestrator (Airflow / Prefect / Dagster) without modification.

Stages
------
1. ``load``                  - safe CSV ingestion
2. ``standardize_schema``    - snake_case columns + dtype coercion
3. ``handle_missing``        - intelligent imputation per column
4. ``deduplicate``           - drop exact + key-based duplicates
5. ``clean_text``            - whitespace / casing normalization
6. ``parse_dates``           - date_added -> datetime + year/month/day
7. ``parse_duration``        - duration -> minutes / seasons
8. ``feature_engineering``   - business-ready derived columns
9. ``validate``              - data-quality assertions
10. ``export``               - cleaned CSV + dashboard-ready outputs

Usage
-----
>>> from src import run_pipeline
>>> df = run_pipeline()                       # uses default paths
>>> df = run_pipeline(input_path="custom.csv", output_path="out.csv")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from .helper_functions import (
    CLEANED_DATA_DIR,
    RAW_DATA_DIR,
    classify_decade,
    classify_duration_bucket,
    clean_text_series,
    explode_multivalue,
    parse_date_added,
    parse_duration,
    safe_read_csv,
    safe_to_csv,
    setup_logger,
    standardize_columns,
    summarize_nulls,
    validate_dataframe,
)


# ---------------------------------------------------------------------------
# Configuration object
# ---------------------------------------------------------------------------
@dataclass
class PipelineConfig:
    """Strongly-typed configuration for the cleaning pipeline."""

    input_path: Path = RAW_DATA_DIR / "netflix_titles.csv"
    output_path: Path = CLEANED_DATA_DIR / "cleaned_netflix_data.csv"
    export_long_tables: bool = True
    reference_year: int = 2024  # used for `content_age` engineering

    required_columns: tuple = field(
        default=(
            "show_id", "type", "title", "director", "cast", "country",
            "date_added", "release_year", "rating", "duration",
            "listed_in", "description",
        )
    )


# ---------------------------------------------------------------------------
# Pipeline implementation
# ---------------------------------------------------------------------------
class NetflixCleaningPipeline:
    """Orchestrates the Netflix data cleaning + feature engineering steps."""

    def __init__(self, config: Optional[PipelineConfig] = None) -> None:
        self.config = config or PipelineConfig()
        self.logger = setup_logger("netflix_analytics.pipeline")
        self.df: Optional[pd.DataFrame] = None

    # ---- Stage 1 ----------------------------------------------------------
    def load(self) -> pd.DataFrame:
        self.logger.info("Loading raw dataset from %s", self.config.input_path)
        df = safe_read_csv(self.config.input_path)
        self.logger.info("Loaded %d rows x %d cols", *df.shape)
        return df

    # ---- Stage 2 ----------------------------------------------------------
    def standardize_schema(self, df: pd.DataFrame) -> pd.DataFrame:
        df = standardize_columns(df)
        issues = validate_dataframe(df, self.config.required_columns)
        if issues:
            self.logger.warning("Schema issues detected: %s", issues)
        return df

    # ---- Stage 3 ----------------------------------------------------------
    def handle_missing(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply column-specific missing-value strategies.

        Strategy
        --------
        - ``director``, ``cast``           -> "Unknown" (high cardinality, no value in dropping)
        - ``country``                      -> "Unknown"
        - ``rating``                       -> "Not Rated"
        - ``date_added``                   -> kept as NaT (used as filter)
        - ``duration``                     -> kept as null, will be parsed downstream
        """
        df = df.copy()

        fill_unknown = ["director", "cast", "country"]
        for col in fill_unknown:
            if col in df.columns:
                df[col] = df[col].fillna("Unknown")

        if "rating" in df.columns:
            df["rating"] = df["rating"].fillna("Not Rated")

        if "description" in df.columns:
            df["description"] = df["description"].fillna("")

        nulls = summarize_nulls(df)
        residual = nulls[nulls["null_count"] > 0]
        if not residual.empty:
            self.logger.info("Residual nulls after imputation:\n%s", residual)
        return df

    # ---- Stage 4 ----------------------------------------------------------
    def deduplicate(self, df: pd.DataFrame) -> pd.DataFrame:
        before = len(df)
        df = df.drop_duplicates()
        if "show_id" in df.columns:
            df = df.drop_duplicates(subset=["show_id"], keep="first")
        removed = before - len(df)
        if removed:
            self.logger.info("Removed %d duplicate rows", removed)
        return df

    # ---- Stage 5 ----------------------------------------------------------
    def clean_text(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        text_cols = ["title", "director", "cast", "country",
                     "rating", "listed_in", "description", "type"]
        for col in text_cols:
            if col in df.columns:
                df[col] = clean_text_series(df[col])

        if "type" in df.columns:
            df["type"] = df["type"].str.title()

        if "country" in df.columns:
            df["country"] = df["country"].map(self._normalize_country_string)
        return df

    @staticmethod
    def _normalize_country_string(value: object) -> object:
        """Trim each country in a comma-separated list and dedupe order-preserving."""
        if pd.isna(value):
            return value
        parts = [p.strip() for p in str(value).split(",") if p.strip()]
        seen = set()
        unique = [p for p in parts if not (p in seen or seen.add(p))]
        return ", ".join(unique) if unique else pd.NA

    # ---- Stage 6 ----------------------------------------------------------
    def parse_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        if "date_added" in df.columns:
            df["date_added"] = parse_date_added(df["date_added"])
            df["year_added"] = df["date_added"].dt.year.astype("Int64")
            df["month_added"] = df["date_added"].dt.month.astype("Int64")
            df["day_added"] = df["date_added"].dt.day.astype("Int64")
            df["month_name_added"] = df["date_added"].dt.month_name()
            df["weekday_added"] = df["date_added"].dt.day_name()
        if "release_year" in df.columns:
            df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").astype("Int64")
        return df

    # ---- Stage 7 ----------------------------------------------------------
    def parse_duration_column(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        if "duration" in df.columns:
            duration_df = parse_duration(df["duration"])
            df = pd.concat([df, duration_df], axis=1)
        return df

    # ---- Stage 8 ----------------------------------------------------------
    def feature_engineering(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()

        if "type" in df.columns:
            df["is_movie"] = (df["type"] == "Movie").astype("Int8")
            df["is_tv_show"] = (df["type"] == "Tv Show").astype("Int8") | \
                               (df["type"] == "TV Show").astype("Int8")
            df["is_tv_show"] = df["is_tv_show"].astype("Int8")

        if "release_year" in df.columns:
            df["release_decade"] = df["release_year"].map(classify_decade)
            df["content_age"] = (self.config.reference_year -
                                  df["release_year"].astype("Float64")).astype("Int64")

        if "duration_minutes" in df.columns:
            df["duration_bucket"] = df["duration_minutes"].map(classify_duration_bucket)

        if "country" in df.columns:
            df["primary_country"] = (
                df["country"].fillna("Unknown")
                .astype(str)
                .str.split(",")
                .str[0]
                .str.strip()
                .replace("", "Unknown")
            )

        if "cast" in df.columns:
            df["cast_count"] = (
                df["cast"].fillna("")
                .astype(str)
                .apply(lambda x: 0 if x in ("", "Unknown") else len([c for c in x.split(",") if c.strip()]))
                .astype("Int64")
            )

        if "listed_in" in df.columns:
            df["genre_count"] = (
                df["listed_in"].fillna("")
                .astype(str)
                .apply(lambda x: 0 if not x else len([g for g in x.split(",") if g.strip()]))
                .astype("Int64")
            )
            df["primary_genre"] = (
                df["listed_in"].fillna("Unknown")
                .astype(str)
                .str.split(",")
                .str[0]
                .str.strip()
                .replace("", "Unknown")
            )

        if "rating" in df.columns:
            df["audience_maturity"] = df["rating"].map(self._map_audience_maturity)

        return df

    @staticmethod
    def _map_audience_maturity(rating: object) -> str:
        """Bucket the noisy `rating` field into 4 audience tiers."""
        if rating is None or pd.isna(rating):
            return "Unknown"
        rating = str(rating).strip().upper()
        kids = {"TV-Y", "TV-Y7", "TV-Y7-FV", "TV-G", "G"}
        family = {"PG", "TV-PG"}
        teen = {"PG-13", "TV-14"}
        adult = {"R", "TV-MA", "NC-17", "NR", "UR"}
        if rating in kids:
            return "Kids"
        if rating in family:
            return "Family"
        if rating in teen:
            return "Teen"
        if rating in adult:
            return "Adult"
        return "Other"

    # ---- Stage 9 ----------------------------------------------------------
    def validate(self, df: pd.DataFrame) -> pd.DataFrame:
        issues = validate_dataframe(
            df,
            required_columns=("show_id", "type", "title", "release_year"),
            unique_keys=("show_id",),
        )
        if issues:
            self.logger.warning("Validation issues: %s", issues)
        else:
            self.logger.info("Validation passed.")
        return df

    # ---- Stage 10 ---------------------------------------------------------
    def export(self, df: pd.DataFrame) -> Path:
        out_path = self.config.output_path
        safe_to_csv(df, out_path)
        self.logger.info("Wrote cleaned dataset to %s (%d rows)", out_path, len(df))

        if self.config.export_long_tables:
            self._export_long_tables(df)
        return out_path

    def _export_long_tables(self, df: pd.DataFrame) -> None:
        """Emit Power-BI-friendly long-format tables (genre/country/cast)."""
        if "listed_in" in df.columns:
            genres = explode_multivalue(
                df[["show_id", "type", "title", "release_year", "listed_in"]],
                column="listed_in", new_column="genre",
            )
            safe_to_csv(genres, CLEANED_DATA_DIR / "netflix_genres_long.csv")

        if "country" in df.columns:
            countries = explode_multivalue(
                df[["show_id", "type", "title", "release_year", "country"]],
                column="country", new_column="country_name",
            )
            safe_to_csv(countries, CLEANED_DATA_DIR / "netflix_countries_long.csv")

        if "cast" in df.columns:
            cast_df = df[df["cast"].fillna("Unknown") != "Unknown"][
                ["show_id", "type", "title", "release_year", "cast"]
            ]
            cast_long = explode_multivalue(cast_df, column="cast", new_column="actor")
            safe_to_csv(cast_long, CLEANED_DATA_DIR / "netflix_cast_long.csv")

        self.logger.info("Exported long-format dashboard tables to %s", CLEANED_DATA_DIR)

    # ---- Orchestration ----------------------------------------------------
    def run(self) -> pd.DataFrame:
        df = self.load()
        df = self.standardize_schema(df)
        df = self.handle_missing(df)
        df = self.deduplicate(df)
        df = self.clean_text(df)
        df = self.parse_dates(df)
        df = self.parse_duration_column(df)
        df = self.feature_engineering(df)
        df = self.validate(df)
        self.export(df)
        self.df = df
        return df


# ---------------------------------------------------------------------------
# Convenience entry point
# ---------------------------------------------------------------------------
def run_pipeline(input_path: Optional[str | Path] = None,
                 output_path: Optional[str | Path] = None,
                 *, export_long_tables: bool = True) -> pd.DataFrame:
    """Functional wrapper around :class:`NetflixCleaningPipeline`."""
    config = PipelineConfig(export_long_tables=export_long_tables)
    if input_path is not None:
        config.input_path = Path(input_path)
    if output_path is not None:
        config.output_path = Path(output_path)
    return NetflixCleaningPipeline(config).run()


if __name__ == "__main__":  # pragma: no cover
    run_pipeline()
