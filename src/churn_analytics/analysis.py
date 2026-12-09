"""Exploratory, statistical, and KPI churn analysis module."""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any

import pandas as pd

from churn_analytics.config import (
    EDA_REPORT_PATH,
    INSIGHTS_JSON_PATH,
    KPI_REPORT_PATH,
    POWERBI_DATA_DIR,
    SEGMENT_REPORT_PATH,
    STATS_REPORT_PATH,
)
from churn_analytics.logging_utils import get_logger

logger = get_logger(__name__)

SEGMENT_DIMENSIONS: tuple[str, ...] = (
    "Age_Group",
    "Income_Category",
    "Education_Level",
    "Card_Category",
    "Gender",
    "Marital_Status",
    "Trans_Frequency_Tier",
    "Inactivity_Tier",
    "Months_Inactive_12_mon",
    "Contacts_Count_12_mon",
    "Utilization_Band",
    "Total_Relationship_Count",
)


def compute_statistical_summary(
    df: pd.DataFrame,
    output_path: Path = STATS_REPORT_PATH,
) -> pd.DataFrame:
    """Compute descriptive statistics and IQR outlier counts for numeric features."""
    numeric_cols = df.select_dtypes(include=["int64", "float64", "int32", "float32"]).columns
    rows: list[list[Any]] = []

    for col in numeric_cols:
        series = df[col]
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = int(((series < lower) | (series > upper)).sum())
        mode_series = series.mode()
        mode_val = mode_series.iloc[0] if not mode_series.empty else None

        rows.append([
            col,
            round(float(series.mean()), 2),
            round(float(series.median()), 2),
            mode_val,
            series.min(),
            series.max(),
            round(float(series.var()), 2),
            round(float(series.std()), 2),
            round(float(series.skew()), 2),
            round(float(series.kurt()), 2),
            round(iqr, 2),
            outliers,
        ])

    stats_df = pd.DataFrame(
        rows,
        columns=[
            "Column",
            "Mean",
            "Median",
            "Mode",
            "Minimum",
            "Maximum",
            "Variance",
            "Std_Deviation",
            "Skewness",
            "Kurtosis",
            "IQR",
            "Outlier_Count",
        ],
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    stats_df.to_csv(output_path, index=False)
    logger.info("Statistical analysis saved to %s (%d numeric columns)", output_path, len(stats_df))
    return stats_df


def generate_eda_report(
    df: pd.DataFrame,
    output_path: Path = EDA_REPORT_PATH,
) -> str:
    """Generate a structured text EDA report from the cleaned dataset."""
    buf = io.StringIO()
    buf.write("=" * 80 + "\n")
    buf.write(" CREDIT CARD CUSTOMER CHURN ANALYSIS - EDA REPORT\n")
    buf.write("=" * 80 + "\n\n")
    buf.write(f"1. DATASET SHAPE: {df.shape}\n\n")
    buf.write("2. DATA TYPES:\n")
    buf.write(df.dtypes.to_string() + "\n\n")
    buf.write("3. MISSING VALUES:\n")
    buf.write(df.isnull().sum().to_string() + "\n\n")
    buf.write(f"4. DUPLICATE RECORDS: {int(df.duplicated().sum())}\n\n")
    buf.write("5. DESCRIPTIVE STATISTICS:\n")
    buf.write(df.describe().T.round(2).to_string() + "\n\n")

    buf.write("6. CATEGORICAL DISTRIBUTIONS:\n")
    for col in df.select_dtypes(include="object").columns:
        buf.write(f"\n--- {col} ---\n")
        counts = df[col].value_counts()
        pcts = (df[col].value_counts(normalize=True) * 100).round(2)
        summary = pd.DataFrame({"Count": counts, "Percentage": pcts})
        buf.write(summary.to_string() + "\n")

    buf.write("\n7. CORRELATION MATRIX (NUMERIC):\n")
    numeric_df = df.select_dtypes(include=["int64", "float64", "int32", "float32"])
    buf.write(numeric_df.corr().round(3).to_string() + "\n")
    buf.write("\n" + "=" * 80 + "\n")

    report_text = buf.getvalue()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report_text, encoding="utf-8")
    logger.info("EDA report saved to %s", output_path)
    return report_text


def compute_kpis_and_segments(
    enriched_df: pd.DataFrame,
    kpi_path: Path = KPI_REPORT_PATH,
    segment_path: Path = SEGMENT_REPORT_PATH,
    insights_path: Path = INSIGHTS_JSON_PATH,
    powerbi_dir: Path = POWERBI_DATA_DIR,
) -> dict[str, Any]:
    """Calculate overall portfolio KPIs, active vs churned benchmarks, and segment churn rates."""
    total_customers = int(len(enriched_df))
    churned_customers = int(enriched_df["Is_Churned"].sum())
    active_customers = total_customers - churned_customers
    churn_rate_pct = round((churned_customers / total_customers) * 100, 2)
    retention_rate_pct = round((active_customers / total_customers) * 100, 2)

    avg_credit_limit = round(float(enriched_df["Credit_Limit"].mean()), 2)
    avg_trans_amt = round(float(enriched_df["Total_Trans_Amt"].mean()), 2)
    avg_trans_ct = round(float(enriched_df["Total_Trans_Ct"].mean()), 2)
    avg_utilization_ratio = round(float(enriched_df["Avg_Utilization_Ratio"].mean()), 4)
    avg_utilization_pct = round(avg_utilization_ratio * 100, 2)
    avg_revolving_bal = round(float(enriched_df["Total_Revolving_Bal"].mean()), 2)

    kpis = {
        "total_customers": total_customers,
        "active_customers": active_customers,
        "churned_customers": churned_customers,
        "churn_rate_pct": churn_rate_pct,
        "retention_rate_pct": retention_rate_pct,
        "avg_credit_limit": avg_credit_limit,
        "avg_transaction_amount": avg_trans_amt,
        "avg_transaction_count": avg_trans_ct,
        "avg_utilization_ratio": avg_utilization_ratio,
        "avg_utilization_pct": avg_utilization_pct,
        "avg_revolving_balance": avg_revolving_bal,
    }

    kpi_rows = [
        ("Total Customers", total_customers, "count"),
        ("Active Customers", active_customers, "count"),
        ("Churned Customers", churned_customers, "count"),
        ("Customer Churn Rate", churn_rate_pct, "%"),
        ("Customer Retention Rate", retention_rate_pct, "%"),
        ("Average Credit Limit", avg_credit_limit, "USD"),
        ("Average Transaction Amount", avg_trans_amt, "USD"),
        ("Average Transaction Count", avg_trans_ct, "count"),
        ("Average Utilization Ratio", avg_utilization_pct, "%"),
        ("Average Revolving Balance", avg_revolving_bal, "USD"),
    ]
    kpi_df = pd.DataFrame(kpi_rows, columns=["KPI", "Value", "Unit"])
    kpi_path.parent.mkdir(parents=True, exist_ok=True)
    kpi_df.to_csv(kpi_path, index=False)

    # Active vs Churned behavioral comparison
    comparison = (
        enriched_df.groupby("Attrition_Flag")
        .agg(
            customers=("CLIENTNUM", "count"),
            avg_age=("Customer_Age", "mean"),
            avg_credit_limit=("Credit_Limit", "mean"),
            avg_revolving_bal=("Total_Revolving_Bal", "mean"),
            avg_trans_amt=("Total_Trans_Amt", "mean"),
            avg_trans_ct=("Total_Trans_Ct", "mean"),
            avg_utilization_ratio=("Avg_Utilization_Ratio", "mean"),
            avg_months_inactive=("Months_Inactive_12_mon", "mean"),
            avg_contacts=("Contacts_Count_12_mon", "mean"),
            avg_amt_chng_q4_q1=("Total_Amt_Chng_Q4_Q1", "mean"),
            avg_ct_chng_q4_q1=("Total_Ct_Chng_Q4_Q1", "mean"),
        )
        .round(2)
        .to_dict(orient="index")
    )

    # Segmented churn analysis across all dimensions
    segment_frames: list[pd.DataFrame] = []
    segment_summary: dict[str, list[dict[str, Any]]] = {}

    for dim in SEGMENT_DIMENSIONS:
        grouped = (
            enriched_df.groupby(dim, observed=False)
            .agg(
                Total_Customers=("CLIENTNUM", "count"),
                Churned_Customers=("Is_Churned", "sum"),
                Avg_Credit_Limit=("Credit_Limit", "mean"),
                Avg_Trans_Amt=("Total_Trans_Amt", "mean"),
                Avg_Trans_Ct=("Total_Trans_Ct", "mean"),
                Avg_Utilization_Ratio=("Avg_Utilization_Ratio", "mean"),
            )
            .reset_index()
        )
        grouped["Active_Customers"] = grouped["Total_Customers"] - grouped["Churned_Customers"]
        grouped["Churn_Rate_Pct"] = (grouped["Churned_Customers"] / grouped["Total_Customers"] * 100).round(2)
        grouped["Retention_Rate_Pct"] = (100 - grouped["Churn_Rate_Pct"]).round(2)
        grouped["Customer_Share_Pct"] = (grouped["Total_Customers"] / total_customers * 100).round(2)
        grouped["Avg_Credit_Limit"] = grouped["Avg_Credit_Limit"].round(2)
        grouped["Avg_Trans_Amt"] = grouped["Avg_Trans_Amt"].round(2)
        grouped["Avg_Trans_Ct"] = grouped["Avg_Trans_Ct"].round(2)
        grouped["Avg_Utilization_Pct"] = (grouped["Avg_Utilization_Ratio"] * 100).round(2)
        grouped.insert(0, "Dimension", dim)
        grouped.rename(columns={dim: "Segment"}, inplace=True)
        grouped["Segment"] = grouped["Segment"].astype(str)

        ordered_cols = [
            "Dimension",
            "Segment",
            "Total_Customers",
            "Active_Customers",
            "Churned_Customers",
            "Churn_Rate_Pct",
            "Retention_Rate_Pct",
            "Customer_Share_Pct",
            "Avg_Credit_Limit",
            "Avg_Trans_Amt",
            "Avg_Trans_Ct",
            "Avg_Utilization_Pct",
        ]
        grouped = grouped[ordered_cols].sort_values("Churn_Rate_Pct", ascending=False)
        segment_frames.append(grouped)
        segment_summary[dim] = grouped.to_dict(orient="records")

    segments_df = pd.concat(segment_frames, ignore_index=True)
    segments_df.to_csv(segment_path, index=False)

    # Also store Power BI-ready summary tables
    powerbi_dir.mkdir(parents=True, exist_ok=True)
    kpi_df.to_csv(powerbi_dir / "KPI_Summary_PowerBI.csv", index=False)
    segments_df.to_csv(powerbi_dir / "Segment_Churn_PowerBI.csv", index=False)

    insights = {
        "kpis": kpis,
        "attrition_comparison": comparison,
        "segments": segment_summary,
    }
    insights_path.write_text(json.dumps(insights, indent=2), encoding="utf-8")

    logger.info(
        "KPIs computed: total=%d, active=%d, churned=%d, churn_rate=%.2f%%, retention=%.2f%%",
        total_customers,
        active_customers,
        churned_customers,
        churn_rate_pct,
        retention_rate_pct,
    )
    return insights
