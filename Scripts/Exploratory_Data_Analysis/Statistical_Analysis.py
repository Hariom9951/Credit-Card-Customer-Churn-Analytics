"""Wrapper script for statistical summary (delegates to churn_analytics.analysis)."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd  # noqa: E402
from churn_analytics.analysis import compute_statistical_summary  # noqa: E402
from churn_analytics.config import CLEANED_DATA_PATH  # noqa: E402

if __name__ == "__main__":
    df_cleaned = pd.read_csv(CLEANED_DATA_PATH)
    compute_statistical_summary(df_cleaned)
