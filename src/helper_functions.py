"""Reusable helper utilities for the Netflix Analytics project.

This module centralizes path management, IO helpers, text/date parsing
utilities and lightweight validators so that the same logic can be reused
from the cleaning pipeline, the notebooks and any downstream BI prep.

All functions are pure (no side effects on global state) unless explicitly
documented otherwise, and follow PEP-8 conventions.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Iterable, List, Optional, Sequence

import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Project paths (relative, no hardcoded absolute paths anywhere)
# ---------------------------------------------------------------------------
PROJECT_ROOT: Path = Path(__file__).resolve().parents[1]
DATA_DIR: Path = PROJECT_ROOT / "data"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
CLEANED_DATA_DIR: Path = DATA_DIR / "cleaned"
VISUALS_DIR: Path = PROJECT_ROOT / "visuals"
SQL_DIR: Path = PROJECT_ROOT / "sql"
REPORTS_DIR: Path = PROJECT_ROOT / "reports"


def get_project_path(*parts: str) -> Path:
    """Return an absolute path under the project root.

    Parameters
    ----------
    *parts : str
        Path components, e.g. ``get_project_path("data", "raw", "netflix.csv")``.

    Returns
    -------
    pathlib.Path
        Absolute, OS-independent path object.
    """
    path = PROJECT_ROOT.joinpath(*parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
def setup_logger(name: str = "netflix_analytics",
                 level: int = logging.INFO) -> logging.Logger:
    """Create (or fetch) a project-wide logger with a consistent format."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        logger.addHandler(handler)
        logger.setLevel(level)
        logger.propagate = False
    return logger


# ---------------------------------------------------------------------------
# IO helpers
# ---------------------------------------------------------------------------
def safe_read_csv(path: Path | str, **kwargs) -> pd.DataFrame:
    """Load a CSV defensively with sensible defaults.

    Handles encoding fallbacks (``utf-8`` -> ``latin-1``) and raises a clean,
    actionable error if the file is missing.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {path}\n"
            f"Place the Kaggle file 'netflix_titles.csv' under data/raw/."
        )

    read_kwargs = {"low_memory": False}
    read_kwargs.update(kwargs)

    try:
        return pd.read_csv(path, encoding="utf-8", **read_kwargs)
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="latin-1", **read_kwargs)


def safe_to_csv(df: pd.DataFrame, path: Path | str, **kwargs) -> Path:
    """Save a DataFrame to CSV, creating parent dirs and using utf-8."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8", **kwargs)
    return path


# ---------------------------------------------------------------------------
# Column / text cleaning
# ---------------------------------------------------------------------------
def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``df`` with snake_case, lower-cased column names."""
    df = df.copy()
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"[^\w]+", "_", regex=True)
        .str.strip("_")
    )
    return df


_WHITESPACE_RE = re.compile(r"\s+")


def clean_text_series(series: pd.Series, *, title_case: bool = False) -> pd.Series:
    """Trim, collapse whitespace and (optionally) title-case a text column."""
    cleaned = (
        series.astype("string")
        .str.replace(_WHITESPACE_RE, " ", regex=True)
        .str.strip()
    )
    cleaned = cleaned.replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    if title_case:
        cleaned = cleaned.str.title()
    return cleaned


def parse_date_added(series: pd.Series) -> pd.Series:
    """Convert the ``date_added`` column into proper ``datetime64[ns]``.

    Netflix's raw column commonly contains values like ``"September 25, 2021"``
    with leading/trailing spaces; some rows are missing. Returns ``NaT`` on
    failure so downstream filters keep working.
    """
    cleaned = clean_text_series(series)
    return pd.to_datetime(cleaned, errors="coerce", format="mixed")


def parse_duration(series: pd.Series) -> pd.DataFrame:
    """Split the raw ``duration`` column into structured numeric fields.

    Returns
    -------
    pandas.DataFrame
        Columns: ``duration_minutes`` (Int64, for movies),
        ``duration_seasons`` (Int64, for TV shows), ``duration_unit`` (str).
    """
    cleaned = clean_text_series(series)

    minutes = cleaned.str.extract(r"(?P<n>\d+)\s*min", expand=False)
    seasons = cleaned.str.extract(r"(?P<n>\d+)\s*[Ss]eason", expand=False)

    result = pd.DataFrame(index=series.index)
    result["duration_minutes"] = pd.to_numeric(minutes, errors="coerce").astype("Int64")
    result["duration_seasons"] = pd.to_numeric(seasons, errors="coerce").astype("Int64")
    result["duration_unit"] = np.where(
        result["duration_minutes"].notna(), "minutes",
        np.where(result["duration_seasons"].notna(), "seasons", "unknown"),
    )
    return result


def explode_multivalue(df: pd.DataFrame, column: str,
                       sep: str = ",", new_column: Optional[str] = None
                       ) -> pd.DataFrame:
    """Explode a comma-separated column (genre, country, cast) into long form.

    Useful for building per-genre / per-country aggregates and dashboards.
    """
    new_column = new_column or column.rstrip("s")
    series = df[column].fillna("").astype(str).str.split(sep)
    exploded = (
        df.assign(**{new_column: series})
        .explode(new_column)
    )
    exploded[new_column] = clean_text_series(exploded[new_column])
    return exploded[exploded[new_column].notna() & (exploded[new_column] != "")]


# ---------------------------------------------------------------------------
# Feature engineering helpers
# ---------------------------------------------------------------------------
def classify_decade(year: Optional[int]) -> Optional[str]:
    """Map a year (e.g. 1997) to a decade label (e.g. ``"1990s"``)."""
    if year is None or pd.isna(year):
        return None
    year = int(year)
    return f"{(year // 10) * 10}s"


def classify_duration_bucket(minutes: Optional[float]) -> Optional[str]:
    """Categorize movie length into business-friendly buckets."""
    if minutes is None or pd.isna(minutes):
        return None
    minutes = float(minutes)
    if minutes < 60:
        return "Short (<60m)"
    if minutes < 90:
        return "Standard (60-89m)"
    if minutes < 120:
        return "Feature (90-119m)"
    if minutes < 150:
        return "Long (120-149m)"
    return "Epic (150m+)"


# ---------------------------------------------------------------------------
# Diagnostics / validation
# ---------------------------------------------------------------------------
def summarize_nulls(df: pd.DataFrame) -> pd.DataFrame:
    """Return per-column null counts and percentages, sorted desc."""
    total = len(df)
    nulls = df.isna().sum()
    pct = (nulls / total * 100).round(2) if total else nulls * 0.0
    summary = pd.DataFrame({"null_count": nulls, "null_pct": pct})
    return summary.sort_values("null_count", ascending=False)


def validate_dataframe(df: pd.DataFrame,
                       required_columns: Sequence[str],
                       *, allow_empty: bool = False,
                       unique_keys: Iterable[str] | None = None
                       ) -> List[str]:
    """Run lightweight data-quality assertions.

    Returns a list of human-readable issues (empty list = clean).
    """
    issues: List[str] = []

    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        issues.append(f"Missing required columns: {missing}")

    if not allow_empty and df.empty:
        issues.append("DataFrame is empty.")

    if unique_keys:
        for key in unique_keys:
            if key in df.columns and df[key].duplicated().any():
                dup_count = int(df[key].duplicated().sum())
                issues.append(f"Column '{key}' contains {dup_count} duplicate values.")

    return issues
