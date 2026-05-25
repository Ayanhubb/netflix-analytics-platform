"""Internal smoke test: execute every SELECT in `sql/netflix_queries.sql`.

Not part of the public API — used during development to make sure every
query in the analytics pack actually runs and returns rows on the cleaned
SQLite database.
"""

from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

from .helper_functions import CLEANED_DATA_DIR, SQL_DIR, setup_logger

_LOGGER = setup_logger("netflix_analytics.sql_smoke")


def _split_statements(sql: str) -> list[str]:
    # Strip line-level SQL comments, then split on ';'
    cleaned = "\n".join(
        re.sub(r"--.*$", "", line) for line in sql.splitlines()
    )
    return [s.strip() for s in cleaned.split(";") if s.strip()]


def main() -> int:
    db = CLEANED_DATA_DIR / "netflix.db"
    sql_file = SQL_DIR / "netflix_queries.sql"
    statements = _split_statements(sql_file.read_text(encoding="utf-8"))

    selects = [s for s in statements if s.lstrip().upper().startswith(("SELECT", "WITH"))]
    _LOGGER.info("Running %d SELECT statements against %s", len(selects), db)

    failed: list[tuple[int, str, str]] = []
    with sqlite3.connect(db) as conn:
        for i, stmt in enumerate(selects, 1):
            try:
                rows = conn.execute(stmt).fetchall()
                _LOGGER.info("Q%02d OK — %d rows", i, len(rows))
            except sqlite3.Error as exc:
                _LOGGER.error("Q%02d FAILED — %s", i, exc)
                failed.append((i, str(exc), stmt[:120]))

    if failed:
        for i, err, snippet in failed:
            print(f"\nQ{i:02d} :: {err}\n  >> {snippet}…")
        return 1
    _LOGGER.info("All %d queries passed.", len(selects))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
