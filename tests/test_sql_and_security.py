"""Tests for SQL analytics structure, security hygiene, and configuration files."""

from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_sql_scripts_contain_advanced_constructs() -> None:
    schema_sql = (PROJECT_ROOT / "MySQL" / "01_schema_setup.sql").read_text(encoding="utf-8")
    views_sql = (PROJECT_ROOT / "MySQL" / "02_kpi_and_views.sql").read_text(encoding="utf-8")
    analysis_sql = (PROJECT_ROOT / "MySQL" / "03_advanced_churn_analysis.sql").read_text(encoding="utf-8")

    assert "CREATE DATABASE IF NOT EXISTS credit_card_churn" in schema_sql
    assert "CREATE TABLE IF NOT EXISTS bankchurners" in schema_sql
    assert "CREATE OR REPLACE VIEW vw_kpi_summary" in views_sql

    upper_sql = analysis_sql.upper()
    assert "WITH " in upper_sql, "Expected CTEs in 03_advanced_churn_analysis.sql"
    assert "OVER (" in upper_sql or "OVER(" in upper_sql, "Expected window functions"
    assert " JOIN " in upper_sql, "Expected JOIN clauses"
    assert "CASE" in upper_sql, "Expected CASE segmentation"
    assert "GROUP BY" in upper_sql, "Expected GROUP BY aggregations"
    assert "SELECT AVG(" in upper_sql, "Expected subquery comparison"


def test_no_hardcoded_secrets_or_personal_paths() -> None:
    code_dirs = [PROJECT_ROOT / "src", PROJECT_ROOT / "MySQL", PROJECT_ROOT / "Scripts"]
    files = [PROJECT_ROOT / "run_pipeline.py"]
    for directory in code_dirs:
        files.extend(directory.rglob("*.py"))
        files.extend(directory.rglob("*.sql"))

    for path in files:
        content = path.read_text(encoding="utf-8")
        assert not re.search(r"C:\\Users\\", content, re.IGNORECASE), f"Hardcoded Windows path in {path}"
        assert "Sunil" not in content, f"Unexpected hardcoded name in {path}"
        assert not re.search(r'password\s*=\s*["\'](?!your_mysql_password_here)[^"\']+["\']', content, re.IGNORECASE), (
            f"Potential hardcoded password in {path}"
        )


def test_env_example_and_gitignore() -> None:
    env_example = PROJECT_ROOT / ".env.example"
    gitignore = PROJECT_ROOT / ".gitignore"
    assert env_example.exists()
    assert "MYSQL_PASSWORD=" in env_example.read_text(encoding="utf-8")
    assert ".env" in gitignore.read_text(encoding="utf-8")


def test_github_actions_workflow_valid_yaml() -> None:
    import yaml

    workflow_path = PROJECT_ROOT / ".github" / "workflows" / "ci.yml"
    assert workflow_path.exists()
    parsed = yaml.safe_load(workflow_path.read_text(encoding="utf-8"))
    assert "jobs" in parsed
    assert "pipeline-and-tests" in parsed["jobs"]
    assert "mysql-integration" in parsed["jobs"]


def test_mysql_vs_python_kpi_parity_helper() -> None:
    import json
    import sys

    sys.path.insert(0, str(PROJECT_ROOT / "src"))
    from churn_analytics.db_loader import _compare_mysql_vs_python_kpis

    insights_path = PROJECT_ROOT / "Reports" / "analysis_insights.json"
    py_kpis = json.loads(insights_path.read_text(encoding="utf-8"))["kpis"]
    mock_mysql = {
        "Total_Customers": py_kpis["total_customers"],
        "Active_Customers": py_kpis["active_customers"],
        "Churned_Customers": py_kpis["churned_customers"],
        "Churn_Rate_Pct": py_kpis["churn_rate_pct"],
        "Retention_Rate_Pct": py_kpis["retention_rate_pct"],
        "Avg_Credit_Limit": py_kpis["avg_credit_limit"],
        "Avg_Transaction_Amount": py_kpis["avg_transaction_amount"],
        "Avg_Transaction_Count": py_kpis["avg_transaction_count"],
        "Avg_Utilization_Pct": py_kpis["avg_utilization_pct"],
    }
    result = _compare_mysql_vs_python_kpis(mock_mysql, insights_path=insights_path)
    assert len(result) == 9
    assert all(entry["matched"] for entry in result.values())

