"""Central configuration and cross-platform project paths."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR: Path = Path(__file__).resolve().parents[2]

# Load environment variables from .env if present (never commits secrets).
load_dotenv(BASE_DIR / ".env")

DATA_DIR: Path = BASE_DIR / "Data"
RAW_DATA_PATH: Path = DATA_DIR / "Raw Data" / "BankChurners.csv"
CLEANED_DATA_PATH: Path = DATA_DIR / "Cleaned Data" / "BankChurners_Cleaned.csv"
POWERBI_DATA_DIR: Path = DATA_DIR / "PowerBI"
POWERBI_DATA_PATH: Path = POWERBI_DATA_DIR / "BankChurners_PowerBI.csv"

REPORTS_DIR: Path = BASE_DIR / "Reports"
EDA_REPORT_PATH: Path = REPORTS_DIR / "EDA_Report.txt"
STATS_REPORT_PATH: Path = REPORTS_DIR / "Statistical_Analysis_Report.csv"
KPI_REPORT_PATH: Path = REPORTS_DIR / "KPI_Summary.csv"
SEGMENT_REPORT_PATH: Path = REPORTS_DIR / "Segmented_Churn_Analysis.csv"
INSIGHTS_JSON_PATH: Path = REPORTS_DIR / "analysis_insights.json"

VISUALIZATIONS_DIR: Path = BASE_DIR / "Visualizations"
MYSQL_DIR: Path = BASE_DIR / "MySQL"

NAIVE_BAYES_COLS: tuple[str, ...] = (
    "Naive_Bayes_Classifier_Attrition_Flag_Card_Category_Contacts_Count_12_mon_Dependent_count_Education_Level_Months_Inactive_12_mon_1",
    "Naive_Bayes_Classifier_Attrition_Flag_Card_Category_Contacts_Count_12_mon_Dependent_count_Education_Level_Months_Inactive_12_mon_2",
)


@dataclass(frozen=True)
class DatabaseConfig:
    """MySQL connection configuration sourced strictly from environment variables."""

    host: str
    port: int
    user: str
    password: str | None
    database: str

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        """Build database config from environment variables."""
        port_raw = os.getenv("MYSQL_PORT", "3306")
        return cls(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(port_raw),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD"),
            database=os.getenv("MYSQL_DATABASE", "credit_card_churn"),
        )

    def has_credentials(self) -> bool:
        """Return True when a password has been configured (empty string allowed in CI)."""
        return self.password is not None and self.password != "your_mysql_password_here"
