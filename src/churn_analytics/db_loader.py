"""MySQL database schema initialization, data loading, query verification, and KPI parity checks."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from churn_analytics.config import CLEANED_DATA_PATH, INSIGHTS_JSON_PATH, MYSQL_DIR, DatabaseConfig
from churn_analytics.logging_utils import get_logger
from churn_analytics.validation import validate_cleaned_dataframe

logger = get_logger(__name__)

EXPECTED_VIEWS: tuple[str, ...] = (
    "vw_kpi_summary",
    "vw_customer_churn_summary",
    "vw_churn_by_demographics",
    "vw_churn_by_behavior",
    "vw_high_risk_customers",
)


def _build_engine(cfg: DatabaseConfig, include_db: bool = True) -> Engine:
    if cfg.password is None or cfg.password == "your_mysql_password_here":
        raise RuntimeError(
            "MYSQL_PASSWORD is not configured. Copy .env.example to .env or export MYSQL_PASSWORD."
        )
    pwd_encoded = quote_plus(cfg.password)
    user_encoded = quote_plus(cfg.user)
    db_part = f"/{cfg.database}" if include_db else ""
    url = f"mysql+pymysql://{user_encoded}:{pwd_encoded}@{cfg.host}:{cfg.port}{db_part}?charset=utf8mb4"
    return create_engine(url, pool_pre_ping=True)


def _split_sql_statements(sql_path: Path) -> list[str]:
    raw_sql = sql_path.read_text(encoding="utf-8")
    lines = [line for line in raw_sql.splitlines() if not line.lstrip().startswith("--")]
    cleaned_sql = "\n".join(lines)
    return [stmt.strip() for stmt in cleaned_sql.split(";") if stmt.strip()]


def _execute_sql_file(engine: Engine, sql_path: Path) -> None:
    """Execute semicolon-delimited DDL/DML statements from a file."""
    statements = _split_sql_statements(sql_path)
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))
    logger.info("Executed SQL script: %s (%d statements)", sql_path.name, len(statements))


def _verify_views_and_queries(engine: Engine, mysql_dir: Path) -> dict[str, Any]:
    """Execute all reporting views and advanced analytical queries and verify non-empty results."""
    view_counts: dict[str, int] = {}
    with engine.connect() as conn:
        for view_name in EXPECTED_VIEWS:
            cnt = int(conn.execute(text(f"SELECT COUNT(*) FROM `{view_name}`")).scalar_one())
            if cnt <= 0:
                raise RuntimeError(f"View `{view_name}` returned 0 rows.")
            view_counts[view_name] = cnt
    logger.info("Verified %d reporting views: %s", len(view_counts), view_counts)

    analysis_sql = mysql_dir / "03_advanced_churn_analysis.sql"
    query_row_counts: list[int] = []
    if analysis_sql.exists():
        statements = [
            s for s in _split_sql_statements(analysis_sql) if not s.upper().startswith("USE ")
        ]
        with engine.connect() as conn:
            for idx, stmt in enumerate(statements, start=1):
                rows = conn.execute(text(stmt)).fetchall()
                if not rows:
                    raise RuntimeError(f"Analytical query #{idx} returned 0 rows.")
                query_row_counts.append(len(rows))
        logger.info(
            "Executed %d analytical SQL queries from %s (row counts: %s)",
            len(query_row_counts),
            analysis_sql.name,
            query_row_counts,
        )

    return {"view_counts": view_counts, "analytical_query_row_counts": query_row_counts}


def _compare_mysql_vs_python_kpis(
    mysql_kpi: dict[str, Any],
    insights_path: Path = INSIGHTS_JSON_PATH,
) -> dict[str, dict[str, float | int | bool]]:
    """Compare MySQL vw_kpi_summary values against Python-generated KPIs."""
    if not insights_path.exists():
        logger.warning("Python insights file not found at %s; skipping parity check.", insights_path)
        return {}

    py_kpis = json.loads(insights_path.read_text(encoding="utf-8"))["kpis"]
    mapping = [
        ("Total_Customers", "total_customers", 0.0),
        ("Active_Customers", "active_customers", 0.0),
        ("Churned_Customers", "churned_customers", 0.0),
        ("Churn_Rate_Pct", "churn_rate_pct", 0.02),
        ("Retention_Rate_Pct", "retention_rate_pct", 0.02),
        ("Avg_Credit_Limit", "avg_credit_limit", 0.05),
        ("Avg_Transaction_Amount", "avg_transaction_amount", 0.05),
        ("Avg_Transaction_Count", "avg_transaction_count", 0.05),
        ("Avg_Utilization_Pct", "avg_utilization_pct", 0.05),
    ]

    comparison: dict[str, dict[str, float | int | bool]] = {}
    for sql_key, py_key, tol in mapping:
        sql_val = float(mysql_kpi[sql_key])
        py_val = float(py_kpis[py_key])
        matched = abs(sql_val - py_val) <= tol
        comparison[sql_key] = {"mysql": sql_val, "python": py_val, "matched": matched}
        if not matched:
            raise RuntimeError(
                f"KPI mismatch for {sql_key}: MySQL={sql_val} vs Python={py_val} (tol={tol})"
            )

    logger.info("MySQL vs Python KPI parity check passed for all %d metrics.", len(comparison))
    return comparison


def load_to_mysql(
    cleaned_csv: Path = CLEANED_DATA_PATH,
    mysql_dir: Path = MYSQL_DIR,
    cfg: DatabaseConfig | None = None,
    insights_path: Path = INSIGHTS_JSON_PATH,
) -> dict[str, Any]:
    """Initialize MySQL schema, load cleaned dataset, create/verify views, and check KPI parity."""
    cfg = cfg or DatabaseConfig.from_env()
    if not cleaned_csv.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at: {cleaned_csv}")

    df = pd.read_csv(cleaned_csv)
    validate_cleaned_dataframe(df)

    # 1. Ensure database exists
    server_engine = _build_engine(cfg, include_db=False)
    with server_engine.begin() as conn:
        conn.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{cfg.database}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        )
    server_engine.dispose()
    logger.info("Verified MySQL database `%s` exists", cfg.database)

    # 2. Initialize schema tables
    db_engine = _build_engine(cfg, include_db=True)
    schema_sql = mysql_dir / "01_schema_setup.sql"
    if schema_sql.exists():
        _execute_sql_file(db_engine, schema_sql)

    # 3. Reload bankchurners idempotently
    with db_engine.begin() as conn:
        conn.execute(text("DELETE FROM bankchurners"))

    df.to_sql(
        name="bankchurners",
        con=db_engine,
        if_exists="append",
        index=False,
        chunksize=1000,
        method="multi",
    )
    logger.info("Loaded %d rows into MySQL table `%s.bankchurners`", len(df), cfg.database)

    # 4. Create analytical views
    views_sql = mysql_dir / "02_kpi_and_views.sql"
    if views_sql.exists():
        _execute_sql_file(db_engine, views_sql)

    # 5. Verify row counts, views, analytical queries & KPI parity
    with db_engine.connect() as conn:
        row_count = int(conn.execute(text("SELECT COUNT(*) FROM bankchurners")).scalar_one())
        null_flags = int(
            conn.execute(
                text("SELECT COUNT(*) FROM bankchurners WHERE Attrition_Flag IS NULL")
            ).scalar_one()
        )
        kpi_row = dict(conn.execute(text("SELECT * FROM vw_kpi_summary")).mappings().one())

    if row_count != len(df):
        db_engine.dispose()
        raise RuntimeError(f"Row count mismatch after MySQL load: expected {len(df)}, got {row_count}")
    if null_flags != 0:
        db_engine.dispose()
        raise RuntimeError(f"Found {null_flags} NULL Attrition_Flag rows in MySQL")

    query_verification = _verify_views_and_queries(db_engine, mysql_dir)
    kpi_parity = _compare_mysql_vs_python_kpis(kpi_row, insights_path=insights_path)
    db_engine.dispose()

    summary = {
        "mysql_rows": row_count,
        "kpi_summary": {k: float(v) for k, v in kpi_row.items()},
        "views_verified": query_verification["view_counts"],
        "analytical_queries_verified": len(query_verification["analytical_query_row_counts"]),
        "kpi_parity_all_matched": all(item["matched"] for item in kpi_parity.values()) if kpi_parity else None,
    }
    logger.info("MySQL verification passed: %s", summary)
    return summary
