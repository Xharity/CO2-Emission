"""Build the CO2 Emissions database in DuckDB: stage the raw file, load the model, create the analysis views
and run the data quality checks. The build stops if a blocking check fails."""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "visualizing_global_co2_data.csv"
DB = ROOT / "data" / "co2.duckdb"
SQL = ROOT / "sql"

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("build")


def main() -> int:
    DB.unlink(missing_ok=True)
    con = duckdb.connect(str(DB))
    con.execute((SQL / "01_create_schema.sql").read_text())
    con.execute("CREATE OR REPLACE TABLE stg_emissions AS SELECT * FROM read_csv_auto(?, header = true)", [str(RAW)])
    log.info("staged %s rows", con.execute("SELECT COUNT(*) FROM stg_emissions").fetchone()[0])
    for name in ("02_load_from_staging.sql", "03_analysis_views.sql"):
        con.execute((SQL / name).read_text())
    failed = 0
    for level, check, issues in con.execute((SQL / "04_data_quality_checks.sql").read_text()).fetchall():
        log.info("%-8s %-78s %s", level, check, issues)
        failed += level == "Blocking" and bool(issues)
    con.close()
    if failed:
        log.error("%s blocking check(s) failed", failed)
        return 1
    log.info("database written to %s", DB.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
