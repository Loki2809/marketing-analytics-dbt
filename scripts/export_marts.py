"""
Export the reporting tables (marts) from Snowflake to CSV files for Power BI.

Why: the Power BI report imports these files instead of connecting to Snowflake directly,
so it keeps working after the Snowflake trial ends. In production, Power BI would connect
to Snowflake itself (Import or DirectQuery, with single sign-on).

Uses the same login as dbt: the environment variables SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER
and SNOWFLAKE_PRIVATE_KEY_PATH, with the TRANSFORMER role.

Run from the project root, with .venv activated (after `dbt build`):
    python scripts/export_marts.py
Output: data/marts/<table>.csv  (data/ is git-ignored)
"""

import csv
import os
import sys
from pathlib import Path

import snowflake.connector

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "marts"

DATABASE = "MARKETING_DB"
SCHEMA = "DBT_DEV"          # the dev marts built by `dbt build`
ROLE = "TRANSFORMER"
WAREHOUSE = "TRANSFORM_WH"

# The star schema for Power BI: dimensions + facts + the KPI mart.
TABLES = [
    "dim_date",
    "dim_customers",
    "dim_campaigns",
    "fct_sessions",
    "fct_orders",
    "fct_ad_spend_daily",
    "fct_attribution",
    "mart_marketing_kpis",
]

REQUIRED_ENV_VARS = ["SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PRIVATE_KEY_PATH"]


def main() -> None:
    missing = [name for name in REQUIRED_ENV_VARS if not os.environ.get(name)]
    if missing:
        sys.exit(f"Missing environment variables: {', '.join(missing)}.")

    conn = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        authenticator="SNOWFLAKE_JWT",
        private_key_file=os.environ["SNOWFLAKE_PRIVATE_KEY_PATH"],
        role=ROLE,
        warehouse=WAREHOUSE,
        database=DATABASE,
        schema=SCHEMA,
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Exporting {DATABASE}.{SCHEMA} to data/marts/:")

    try:
        cur = conn.cursor()
        for table in TABLES:
            cur.execute(f"select * from {table}")
            columns = [col[0].lower() for col in cur.description]   # lowercase headers for Power BI
            path = OUTPUT_DIR / f"{table}.csv"
            n_rows = 0
            # utf-8-sig adds a small marker so Excel/Power BI read special characters correctly.
            with path.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                for row in cur:            # stream rows; no need to hold the whole table in memory
                    writer.writerow(row)
                    n_rows += 1
            print(f"  {table:<22} {n_rows:>8,} rows -> data/marts/{table}.csv")
        cur.close()
    finally:
        conn.close()

    print("Done. In Power BI: Get data -> Text/CSV (or Folder) -> data/marts/")


if __name__ == "__main__":
    main()
