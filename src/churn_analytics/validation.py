"""Data quality and schema validation rules for BankChurners datasets."""

from __future__ import annotations

import pandas as pd

from churn_analytics.config import NAIVE_BAYES_COLS

CLEANED_REQUIRED_COLUMNS: tuple[str, ...] = (
    "CLIENTNUM",
    "Attrition_Flag",
    "Customer_Age",
    "Gender",
    "Dependent_count",
    "Education_Level",
    "Marital_Status",
    "Income_Category",
    "Card_Category",
    "Months_on_book",
    "Total_Relationship_Count",
    "Months_Inactive_12_mon",
    "Contacts_Count_12_mon",
    "Credit_Limit",
    "Total_Revolving_Bal",
    "Avg_Open_To_Buy",
    "Total_Amt_Chng_Q4_Q1",
    "Total_Trans_Amt",
    "Total_Trans_Ct",
    "Total_Ct_Chng_Q4_Q1",
    "Avg_Utilization_Ratio",
)

RAW_REQUIRED_COLUMNS: tuple[str, ...] = CLEANED_REQUIRED_COLUMNS + NAIVE_BAYES_COLS

VALID_ATTRITION_FLAGS: set[str] = {"Existing Customer", "Attrited Customer"}
VALID_GENDERS: set[str] = {"F", "M"}
VALID_CARD_CATEGORIES: set[str] = {"Blue", "Silver", "Gold", "Platinum"}


class DataValidationError(ValueError):
    """Raised when dataset schema or quality assertions fail."""


def _assert_columns(df: pd.DataFrame, required: tuple[str, ...], stage: str) -> None:
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise DataValidationError(f"[{stage}] Missing required columns: {missing}")


def validate_raw_dataframe(df: pd.DataFrame) -> None:
    """Validate raw BankChurners dataframe prior to cleaning."""
    if df.empty:
        raise DataValidationError("[raw] Dataset is empty.")
    _assert_columns(df, RAW_REQUIRED_COLUMNS, "raw")
    if df["CLIENTNUM"].duplicated().any():
        dup_count = int(df["CLIENTNUM"].duplicated().sum())
        raise DataValidationError(f"[raw] Found {dup_count} duplicate CLIENTNUM values.")


def validate_cleaned_dataframe(df: pd.DataFrame) -> None:
    """Validate cleaned BankChurners dataframe schema, domains, and numerical bounds."""
    if df.empty:
        raise DataValidationError("[cleaned] Dataset is empty.")
    _assert_columns(df, CLEANED_REQUIRED_COLUMNS, "cleaned")

    leaked_cols = [col for col in NAIVE_BAYES_COLS if col in df.columns]
    if leaked_cols:
        raise DataValidationError(f"[cleaned] Leaky classifier columns still present: {leaked_cols}")

    null_counts = df.isnull().sum()
    cols_with_nulls = null_counts[null_counts > 0].to_dict()
    if cols_with_nulls:
        raise DataValidationError(f"[cleaned] Unexpected null values: {cols_with_nulls}")

    if df["CLIENTNUM"].duplicated().any():
        raise DataValidationError("[cleaned] Duplicate CLIENTNUM entries detected.")

    invalid_flags = set(df["Attrition_Flag"].unique()) - VALID_ATTRITION_FLAGS
    if invalid_flags:
        raise DataValidationError(f"[cleaned] Invalid Attrition_Flag values: {invalid_flags}")

    invalid_genders = set(df["Gender"].unique()) - VALID_GENDERS
    if invalid_genders:
        raise DataValidationError(f"[cleaned] Invalid Gender values: {invalid_genders}")

    invalid_cards = set(df["Card_Category"].unique()) - VALID_CARD_CATEGORIES
    if invalid_cards:
        raise DataValidationError(f"[cleaned] Invalid Card_Category values: {invalid_cards}")

    if not df["Customer_Age"].between(18, 100).all():
        raise DataValidationError("[cleaned] Customer_Age outside valid range [18, 100].")

    if (df["Credit_Limit"] <= 0).any():
        raise DataValidationError("[cleaned] Credit_Limit must be strictly positive.")

    if not df["Avg_Utilization_Ratio"].between(0.0, 1.0).all():
        raise DataValidationError("[cleaned] Avg_Utilization_Ratio outside [0, 1].")

    if (df["Total_Trans_Amt"] < 0).any() or (df["Total_Trans_Ct"] < 0).any():
        raise DataValidationError("[cleaned] Transaction metrics cannot be negative.")
