"""Netflix Analytics — source package.

Exposes the cleaning pipeline and a set of reusable helper utilities used
across notebooks, the SQL layer and the dashboard-prep stage.
"""

from .helper_functions import (
    PROJECT_ROOT,
    RAW_DATA_DIR,
    CLEANED_DATA_DIR,
    VISUALS_DIR,
    SQL_DIR,
    get_project_path,
    safe_read_csv,
    safe_to_csv,
    standardize_columns,
    clean_text_series,
    parse_date_added,
    parse_duration,
    explode_multivalue,
    summarize_nulls,
    validate_dataframe,
    classify_decade,
    classify_duration_bucket,
    setup_logger,
)

from .cleaning_pipeline import (
    NetflixCleaningPipeline,
    run_pipeline,
)

from .build_star_schema import build_star_schema, STAR_DIR
from .build_sqlite_db import build_database
from .build_html_dashboard import build_dashboard

__all__ = [
    "PROJECT_ROOT",
    "RAW_DATA_DIR",
    "CLEANED_DATA_DIR",
    "VISUALS_DIR",
    "SQL_DIR",
    "get_project_path",
    "safe_read_csv",
    "safe_to_csv",
    "standardize_columns",
    "clean_text_series",
    "parse_date_added",
    "parse_duration",
    "explode_multivalue",
    "summarize_nulls",
    "validate_dataframe",
    "classify_decade",
    "classify_duration_bucket",
    "setup_logger",
    "NetflixCleaningPipeline",
    "run_pipeline",
    "build_star_schema",
    "STAR_DIR",
    "build_database",
    "build_dashboard",
]
