"""Build a local SQLite database from the cleaned CSVs.

This is a convenience script so reviewers / recruiters can run the SQL pack
in `sql/netflix_queries.sql` against a real database without installing
MySQL. The resulting DB file is written to `data/cleaned/netflix.db` and
ignored by git.

Usage
-----
    python -m src.build_sqlite_db
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from .helper_functions import CLEANED_DATA_DIR, setup_logger

_LOGGER = setup_logger("netflix_analytics.sqlite")

_TABLE_MAP = {
    "netflix_titles":     "cleaned_netflix_data.csv",
    "netflix_genres":     "netflix_genres_long.csv",
    "netflix_countries":  "netflix_countries_long.csv",
    "netflix_cast":       "netflix_cast_long.csv",
}


def build_database(db_path: Path | None = None) -> Path:
    """Materialize all cleaned tables into a single SQLite database."""
    db_path = Path(db_path or (CLEANED_DATA_DIR / "netflix.db"))
    if db_path.exists():
        db_path.unlink()

    with sqlite3.connect(db_path) as conn:
        for table, filename in _TABLE_MAP.items():
            csv_path = CLEANED_DATA_DIR / filename
            if not csv_path.exists():
                _LOGGER.warning("Skipping %s — %s not found", table, csv_path)
                continue
            df = pd.read_csv(csv_path)
            df.to_sql(table, conn, if_exists="replace", index=False)
            _LOGGER.info("Loaded %d rows into table %s", len(df), table)

        conn.execute("CREATE INDEX IF NOT EXISTS idx_titles_year     ON netflix_titles(year_added)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_titles_type     ON netflix_titles(type)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_genres_show     ON netflix_genres(show_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_countries_show  ON netflix_countries(show_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_cast_show       ON netflix_cast(show_id)")

    _LOGGER.info("SQLite database ready at %s", db_path)
    return db_path


if __name__ == "__main__":  # pragma: no cover
    build_database()
