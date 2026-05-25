"""One-shot orchestrator: build every artifact in the right order.

Equivalent to running these modules in sequence:

    1.  generate_sample_data   (only if data/raw/netflix_titles.csv is missing)
    2.  cleaning_pipeline      -> cleaned CSVs + long tables
    3.  build_star_schema      -> star-schema CSVs for Power BI
    4.  build_sqlite_db        -> data/cleaned/netflix.db
    5.  build_html_dashboard   -> dashboard/netflix_dashboard.html

Usage:
    python -m src.run_all
"""

from __future__ import annotations

import sys

from .helper_functions import RAW_DATA_DIR, setup_logger
from .generate_sample_data import write_sample_dataset
from .cleaning_pipeline import run_pipeline
from .build_star_schema import build_star_schema
from .build_sqlite_db import build_database
from .build_html_dashboard import build_dashboard


_LOGGER = setup_logger("netflix_analytics.run_all")


def main() -> int:
    raw_csv = RAW_DATA_DIR / "netflix_titles.csv"
    if not raw_csv.exists():
        _LOGGER.warning("Raw file not found at %s — generating synthetic sample.", raw_csv)
        write_sample_dataset()

    _LOGGER.info("[1/4] Cleaning pipeline...")
    run_pipeline()

    _LOGGER.info("[2/4] Star schema...")
    build_star_schema()

    _LOGGER.info("[3/4] SQLite database...")
    build_database()

    _LOGGER.info("[4/4] HTML dashboard...")
    out = build_dashboard()

    _LOGGER.info("Done.  Open  %s  in your browser.", out)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
