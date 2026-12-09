"""Single entry-point script to run the Credit Card Customer Churn Analytics pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# Ensure src/ is importable regardless of current working directory.
PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from churn_analytics.analysis import (  # noqa: E402
    compute_kpis_and_segments,
    compute_statistical_summary,
    generate_eda_report,
)
from churn_analytics.cleaning import clean_dataset, enrich_for_powerbi  # noqa: E402
from churn_analytics.config import REPORTS_DIR, DatabaseConfig  # noqa: E402
from churn_analytics.db_loader import load_to_mysql  # noqa: E402
from churn_analytics.logging_utils import get_logger  # noqa: E402
from churn_analytics.visualizations import generate_all_visualizations  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the end-to-end Credit Card Customer Churn Analytics pipeline."
    )
    parser.add_argument(
        "--with-db",
        action="store_true",
        help="Load cleaned data into MySQL and verify SQL views using env credentials.",
    )
    parser.add_argument(
        "--skip-viz",
        action="store_true",
        help="Skip generating PNG visualizations.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    logger = get_logger("churn_pipeline", log_file=REPORTS_DIR / "pipeline.log")
    logger.info("Starting Credit Card Customer Churn Analytics pipeline")

    try:
        df_cleaned = clean_dataset()
        df_enriched = enrich_for_powerbi(df_cleaned)

        generate_eda_report(df_cleaned)
        compute_statistical_summary(df_cleaned)
        insights = compute_kpis_and_segments(df_enriched)

        if not args.skip_viz:
            generate_all_visualizations(df_enriched)

        if args.with_db:
            cfg = DatabaseConfig.from_env()
            if not cfg.has_credentials():
                logger.error("MySQL credentials missing. Set MYSQL_PASSWORD in .env or environment.")
                return 1
            load_to_mysql(cfg=cfg)

        kpis = insights["kpis"]
        logger.info(
            "Pipeline completed successfully | Customers=%s | Active=%s | Churned=%s | ChurnRate=%.2f%%",
            f"{kpis['total_customers']:,}",
            f"{kpis['active_customers']:,}",
            f"{kpis['churned_customers']:,}",
            kpis["churn_rate_pct"],
        )
        return 0
    except Exception:
        logger.exception("Pipeline execution failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
