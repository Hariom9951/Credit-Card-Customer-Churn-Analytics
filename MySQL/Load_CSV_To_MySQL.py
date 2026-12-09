"""Load BankChurners cleaned dataset into MySQL using environment variables."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from churn_analytics.db_loader import load_to_mysql  # noqa: E402

if __name__ == "__main__":
    summary = load_to_mysql()
    print("MySQL load & verification summary:", summary)
