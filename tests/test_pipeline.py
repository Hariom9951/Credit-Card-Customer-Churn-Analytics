"""End-to-end tests for KPI calculation, reporting, and visualization outputs."""

from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import run_pipeline  # noqa: E402
from churn_analytics.analysis import (  # noqa: E402
    compute_kpis_and_segments,
    compute_statistical_summary,
    generate_eda_report,
)
from churn_analytics.cleaning import clean_dataset, enrich_for_powerbi  # noqa: E402
from churn_analytics.config import RAW_DATA_PATH  # noqa: E402
from churn_analytics.visualizations import generate_all_visualizations  # noqa: E402


def test_analysis_kpis_and_reports(tmp_path: Path) -> None:
    df_cleaned = clean_dataset(raw_path=RAW_DATA_PATH, cleaned_path=tmp_path / "cleaned.csv")
    df_enriched = enrich_for_powerbi(df_cleaned, output_path=tmp_path / "powerbi.csv")

    eda_path = tmp_path / "EDA_Report.txt"
    stats_path = tmp_path / "Stats.csv"
    kpi_path = tmp_path / "KPI.csv"
    seg_path = tmp_path / "Segments.csv"
    json_path = tmp_path / "insights.json"

    report_text = generate_eda_report(df_cleaned, output_path=eda_path)
    assert eda_path.exists() and len(report_text) > 500

    stats_df = compute_statistical_summary(df_cleaned, output_path=stats_path)
    assert stats_path.exists()
    assert len(stats_df) == 15

    insights = compute_kpis_and_segments(
        df_enriched,
        kpi_path=kpi_path,
        segment_path=seg_path,
        insights_path=json_path,
        powerbi_dir=tmp_path / "pbi",
    )
    kpis = insights["kpis"]
    assert kpis["total_customers"] == 10127
    assert kpis["active_customers"] == 8500
    assert kpis["churned_customers"] == 1627
    assert kpis["churn_rate_pct"] == 16.07
    assert kpis["retention_rate_pct"] == 83.93
    assert round(kpis["churn_rate_pct"] + kpis["retention_rate_pct"], 2) == 100.0
    assert kpi_path.exists() and seg_path.exists() and json_path.exists()


def test_visualization_generation(tmp_path: Path) -> None:
    df_cleaned = clean_dataset(raw_path=RAW_DATA_PATH, cleaned_path=tmp_path / "cleaned.csv")
    df_enriched = enrich_for_powerbi(df_cleaned, output_path=tmp_path / "powerbi.csv")
    viz_dir = tmp_path / "Visualizations"

    generated = generate_all_visualizations(df_enriched.sample(1500, random_state=42), output_dir=viz_dir)
    assert len(generated) == 14
    for img_path in generated:
        assert img_path.exists() and img_path.stat().st_size > 1000


def test_cli_entrypoint_skip_viz() -> None:
    exit_code = run_pipeline.main(["--skip-viz"])
    assert exit_code == 0
