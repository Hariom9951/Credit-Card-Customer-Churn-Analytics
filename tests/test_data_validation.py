"""Unit tests for raw and cleaned dataset schema & business validation."""

from pathlib import Path

import pandas as pd
import pytest

from churn_analytics.cleaning import clean_dataset, enrich_for_powerbi
from churn_analytics.config import NAIVE_BAYES_COLS, RAW_DATA_PATH
from churn_analytics.validation import (
    DataValidationError,
    validate_cleaned_dataframe,
    validate_raw_dataframe,
)


def test_raw_dataset_exists_and_valid() -> None:
    assert RAW_DATA_PATH.exists(), f"Missing raw dataset: {RAW_DATA_PATH}"
    df = pd.read_csv(RAW_DATA_PATH)
    validate_raw_dataframe(df)
    assert df.shape == (10127, 23)


def test_clean_and_enrich_pipeline(tmp_path: Path) -> None:
    cleaned_out = tmp_path / "BankChurners_Cleaned.csv"
    powerbi_out = tmp_path / "BankChurners_PowerBI.csv"

    df_cleaned = clean_dataset(raw_path=RAW_DATA_PATH, cleaned_path=cleaned_out)
    assert cleaned_out.exists()
    assert df_cleaned.shape == (10127, 21)
    for col in NAIVE_BAYES_COLS:
        assert col not in df_cleaned.columns

    df_enriched = enrich_for_powerbi(df_cleaned, output_path=powerbi_out)
    assert powerbi_out.exists()
    for expected_col in (
        "Is_Churned",
        "Customer_Status",
        "Age_Group",
        "Utilization_Band",
        "Trans_Frequency_Tier",
        "Inactivity_Tier",
        "Spend_Per_Transaction",
    ):
        assert expected_col in df_enriched.columns


def test_validation_rejects_nulls_and_invalid_flag() -> None:
    df = pd.read_csv(RAW_DATA_PATH).drop(columns=list(NAIVE_BAYES_COLS)).head(10).copy()
    validate_cleaned_dataframe(df)

    df_null = df.copy()
    df_null.loc[0, "Income_Category"] = None
    with pytest.raises(DataValidationError, match="null"):
        validate_cleaned_dataframe(df_null)

    df_bad_flag = df.copy()
    df_bad_flag.loc[0, "Attrition_Flag"] = "Unknown Status"
    with pytest.raises(DataValidationError, match="Attrition_Flag"):
        validate_cleaned_dataframe(df_bad_flag)

    df_bad_limit = df.copy()
    df_bad_limit.loc[0, "Credit_Limit"] = -100.0
    with pytest.raises(DataValidationError, match="Credit_Limit"):
        validate_cleaned_dataframe(df_bad_limit)
