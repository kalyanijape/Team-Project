
import os
import re
from datetime import datetime, timezone

import duckdb
import pandas as pd


def load_monthly_complaints(
    csv_path="KJSL_complaints_2025_11.csv",
    db_path="complaints.duckdb",
    target_table="complaints",
    run_log_table="run_log",
):
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    started_at = datetime.now(timezone.utc).isoformat()
    source_file = os.path.basename(csv_path)

    match = re.search(r"(\d{4})[-_](\d{2})", source_file)
    month_key = (
        f"{match.group(1)}-{match.group(2)}"
        if match else "unknown"
    )

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path)

    # Handle empty CSV files before opening the database
    if df.empty:
        return {
            "run_id": run_id,
            "source_file": source_file,
            "month_key": month_key,
            "rows_read": 0,
            "rows_loaded": 0,
            "rows_set_aside": 0,
            "status": "EMPTY_FILE",
        }

    rows_read = len(df)

    id_candidates = [
        c for c in df.columns
        if "id" in c.lower() or "complaint" in c.lower()
    ]

    if id_candidates:
        key_col = id_candidates[0]
        invalid_mask = (
            df.isna().all(axis=1)
            | df[key_col].isna()
            | (df[key_col].astype(str).str.strip() == "")
        )
    else:
        invalid_mask = df.isna().all(axis=1)

    set_aside_df = df[invalid_mask].copy()
    valid_df = df[~invalid_mask].copy()
    rows_set_aside = len(set_aside_df)

    con = duckdb.connect(db_path)

    try:
        con.execute(f"""
            CREATE TABLE IF NOT EXISTS {run_log_table} (
                run_id VARCHAR,
                started_at VARCHAR,
                source_file VARCHAR,
                month_key VARCHAR,
                rows_read INTEGER,
                rows_loaded INTEGER,
                rows_set_aside INTEGER,
                status VARCHAR
            )
        """)

        already_loaded = con.execute(
            f"""
            SELECT COUNT(*)
            FROM {run_log_table}
            WHERE source_file = ?
            AND status = 'SUCCESS'
            """,
            [source_file],
        ).fetchall()[0][0]

        if already_loaded:
            con.execute(
                f"""
                INSERT INTO {run_log_table}
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    run_id, started_at, source_file, month_key,
                    rows_read, 0, rows_set_aside,
                    "SKIPPED_ALREADY_LOADED",
                ],
            )

            return {
                "run_id": run_id,
                "month_key": month_key,
                "rows_read": rows_read,
                "rows_loaded": 0,
                "rows_set_aside": rows_set_aside,
                "status": "SKIPPED_ALREADY_LOADED",
            }

        if not valid_df.empty:
            con.register("valid_df_view", valid_df)

            con.execute(f"""
                CREATE TABLE IF NOT EXISTS {target_table} AS
                SELECT * FROM valid_df_view WHERE 1=0
            """)

            con.execute(f"""
                INSERT INTO {target_table}
                SELECT * FROM valid_df_view
            """)

            con.unregister("valid_df_view")

        if not set_aside_df.empty:
            set_aside_table = f"{target_table}_set_aside"
            con.register("set_aside_view", set_aside_df)

            con.execute(f"""
                CREATE TABLE IF NOT EXISTS {set_aside_table} AS
                SELECT * FROM set_aside_view WHERE 1=0
            """)

            con.execute(f"""
                INSERT INTO {set_aside_table}
                SELECT * FROM set_aside_view
            """)

            con.unregister("set_aside_view")

        rows_loaded = len(valid_df)
        status = (
            "SUCCESS"
            if rows_loaded == rows_read - rows_set_aside
            else "PARTIAL"
        )

        con.execute(
            f"""
            INSERT INTO {run_log_table}
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                run_id, started_at, source_file, month_key,
                rows_read, rows_loaded, rows_set_aside, status,
            ],
        )

        return {
            "run_id": run_id,
            "month_key": month_key,
            "rows_read": rows_read,
            "rows_loaded": rows_loaded,
            "rows_set_aside": rows_set_aside,
            "status": status,
        }

    finally:
        con.close()
