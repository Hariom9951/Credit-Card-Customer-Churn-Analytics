"""Data cleaning and Power BI feature enrichment pipeline."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from churn_analytics.config import (
    CLEANED_DATA_PATH,
    NAIVE_BAYES_COLS,
    POWERBI_DATA_PATH,
    RAW_DATA_PATH,
)
from churn_analytics.logging_utils import get_logger
from churn_analytics.validation import validate_cleaned_dataframe, validate_raw_dataframe

logger = get_logger(__name__)


def clean_dataset(
    raw_path: Path = RAW_DATA_PATH,
    cleaned_path: Path = CLEANED_DATA_PATH,
) -> pd.DataFrame:
    """Load raw dataset, validate, remove leaky Naive Bayes columns, and save cleaned CSV."""
    if not raw_path.exists():
        raise FileNotFoundError(f"Raw dataset not found at: {raw_path}")

    logger.info("Loading raw dataset from %s", raw_path)
    df = pd.read_csv(raw_path)
    validate_raw_dataframe(df)
    logger.info("Raw dataset validated: %d rows x %d columns", df.shape[0], df.shape[1])

    df_cleaned = df.drop(columns=list(NAIVE_BAYES_COLS)).copy()

    # Standardize string columns by stripping accidental surrounding whitespace.
    for col in df_cleaned.select_dtypes(include="object").columns:
        df_cleaned[col] = df_cleaned[col].astype(str).str.strip()

    validate_cleaned_dataframe(df_cleaned)

    cleaned_path.parent.mkdir(parents=True, exist_ok=True)
    df_cleaned.to_csv(cleaned_path, index=False)
    logger.info("Cleaned dataset saved to %s (%d rows x %d columns)", cleaned_path, *df_cleaned.shape)
    return df_cleaned


def enrich_for_powerbi(
    df_cleaned: pd.DataFrame,
    output_path: Path = POWERBI_DATA_PATH,
) -> pd.DataFrame:
    """Create analytical buckets and flags for Power BI consumption."""
    validate_cleaned_dataframe(df_cleaned)
    enriched = df_cleaned.copy()

    enriched["Is_Churned"] = (enriched["Attrition_Flag"] == "Attrited Customer").astype(int)
    enriched["Customer_Status"] = enriched["Attrition_Flag"].map(
        {"Existing Customer": "Active", "Attrited Customer": "Churned"}
    )

    enriched["Age_Group"] = pd.cut(
        enriched["Customer_Age"],
        bins=[0, 35, 45, 55, 120],
        labels=["<=35", "36-45", "46-55", "56+"],
        right=True,
    ).astype(str)

    enriched["Tenure_Band"] = pd.cut(
        enriched["Months_on_book"],
        bins=[0, 24, 36, 48, 120],
        labels=["<=24 mos", "25-36 mos", "37-48 mos", "49+ mos"],
        right=True,
    ).astype(str)

    enriched["Utilization_Band"] = pd.cut(
        enriched["Avg_Utilization_Ratio"],
        bins=[-0.001, 0.20, 0.40, 0.60, 0.80, 1.0],
        labels=["0-20%", "21-40%", "41-60%", "61-80%", "81-100%"],
        right=True,
    ).astype(str)

    enriched["Trans_Frequency_Tier"] = pd.cut(
        enriched["Total_Trans_Ct"],
        bins=[0, 40, 65, 90, 500],
        labels=["Low (<=40)", "Moderate (41-65)", "High (66-90)", "Very High (91+)"],
        right=True,
    ).astype(str)

    enriched["Inactivity_Tier"] = pd.cut(
        enriched["Months_Inactive_12_mon"],
        bins=[-1, 1, 2, 3, 12],
        labels=["0-1 mos", "2 mos", "3 mos", "4+ mos"],
        right=True,
    ).astype(str)

    enriched["Spend_Per_Transaction"] = (
        enriched["Total_Trans_Amt"] / enriched["Total_Trans_Ct"].replace(0, pd.NA)
    ).round(2)
    enriched["Credit_Utilization_Pct"] = (enriched["Avg_Utilization_Ratio"] * 100).round(2)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    enriched.to_csv(output_path, index=False)
    logger.info("Power BI enriched dataset saved to %s (%d rows x %d columns)", output_path, *enriched.shape)
    return enriched
