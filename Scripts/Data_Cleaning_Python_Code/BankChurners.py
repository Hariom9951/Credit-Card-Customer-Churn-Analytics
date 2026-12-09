"""Wrapper script for data cleaning step (delegates to churn_analytics.cleaning)."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from churn_analytics.cleaning import clean_dataset, enrich_for_powerbi  # noqa: E402

if __name__ == "__main__":
    df_cleaned = clean_dataset()
    enrich_for_powerbi(df_cleaned)
