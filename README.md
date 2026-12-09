# 💳 Credit Card Customer Churn Analytics

[![Python Pipeline & Tests](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)](run_pipeline.py)
[![MySQL Analytics](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)](MySQL/03_advanced_churn_analysis.sql)
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard%20%26%20DAX-F2C811?logo=powerbi&logoColor=black)](Power%20BI/Dashboard_Specifications.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An end-to-end **Data Analytics & Business Intelligence** solution analyzing credit card customer attrition across **10,127 retail banking customers** using **Python, MySQL, Automated Testing (Pytest + GitHub Actions), and Power BI**.

---

## 📌 Project Overview & Business Problem

### Business Problem
Acquiring a new credit card customer is significantly more expensive than retaining an existing cardholder, and silent attrition erodes interchange fees, revolving interest revenue, and cross-sell lifetime value. Without early behavioral indicators, retention teams react only after accounts close.

### Project Objectives
- Build a reproducible, validated Python analytics pipeline to clean, enrich, and profile customer records
- Quantify portfolio-level churn, retention, credit exposure, and engagement KPIs
- Identify high-risk demographic and behavioral segments using Python and advanced MySQL (`CTEs`, `Window Functions`, `JOINs`, `Subqueries`)
- Generate publication-quality visualizations and Power BI-ready datasets, DAX measures, and dashboard specifications
- Enforce engineering reliability through automated data validation, `pytest` tests, and GitHub Actions CI/CD

---

## 📊 Dataset Description

| Attribute | Details |
|---|---|
| Dataset | BankChurners — Credit Card Customers (Kaggle) |
| Source | [Kaggle Credit Card Customers Dataset](https://www.kaggle.com/datasets/sakshigoyal7/credit-card-customers) |
| Raw Records | 10,127 customers (`23` columns) |
| Cleaned Records | 10,127 customers (`21` columns after dropping 2 leaky pre-computed Naive Bayes classifier columns; `0` missing values, `0` duplicates) |
| Enriched Power BI Dataset | 10,127 customers (`30` columns including `Age_Group`, `Utilization_Band`, `Trans_Frequency_Tier`, `Inactivity_Tier`, `Spend_Per_Transaction`) |
| Target Variable | `Attrition_Flag` (`Existing Customer` vs `Attrited Customer`) |

---

## 🛠️ Technology Stack

- **Python (`3.12`)**: `pandas`, `numpy`, `matplotlib`, `seaborn`, `python-dotenv`, `pytest`
- **Database (`MySQL 8.0`)**: `SQLAlchemy`, `PyMySQL`, DDL schemas, analytical views, CTEs, window functions
- **BI & Reporting**: Microsoft Power BI Desktop (`.pbix`, custom JSON theme, DAX measures library, 5-page spec)
- **CI/CD & Tooling**: Git, GitHub Actions (automated pipeline tests + isolated MySQL 8.0 integration service)

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    RAW["Raw CSV (10,127 x 23)"] --> VAL["Validation & Cleaning (cleaning.py)"]
    VAL --> CLEAN["Cleaned CSV (10,127 x 21)"]
    VAL --> PBI_DATA["Enriched Power BI CSV (10,127 x 30)"]
    CLEAN --> ANALYSIS["KPI, EDA & Stats Engine (analysis.py)"]
    PBI_DATA --> ANALYSIS
    ANALYSIS --> REPORTS["Reports (CSV, TXT, JSON)"]
    PBI_DATA --> VIZ["14 Charts @ 300 DPI (visualizations.py)"]
    CLEAN --> MYSQL_LOAD["Env-Configured Loader (db_loader.py)"]
    MYSQL_LOAD --> MYSQL_DB["MySQL credit_card_churn (Tables & Views)"]
    PBI_DATA --> POWERBI["Power BI Desktop (DAX & Theme)"]
```

---

## ✅ Verified Portfolio KPIs

All metrics below are computed directly from the 10,127-customer portfolio (`Reports/analysis_insights.json` and `Reports/KPI_Summary.csv`):

| KPI | Verified Value |
|---|---|
| **Total Customers** | **10,127** |
| **Active Customers (`Existing Customer`)** | **8,500** |
| **Churned Customers (`Attrited Customer`)** | **1,627** |
| **Customer Churn Rate** | **16.07%** |
| **Customer Retention Rate** | **83.93%** |
| **Average Credit Limit** | **$8,631.95** |
| **Average 12-Month Transaction Amount** | **$4,404.09** |
| **Average 12-Month Transaction Count** | **64.86** |
| **Average Credit Utilization Ratio** | **27.49%** |
| **Average Revolving Balance** | **$1,162.81** |

### Active vs. Churned Customer Comparison

| Metric | Existing Customers (n = 8,500) | Attrited Customers (n = 1,627) |
|---|---|---|
| **Avg 12-Month Transaction Amount** | **$4,654.66** | **$3,095.03** (-33.5%) |
| **Avg 12-Month Transaction Count** | **68.67** | **44.93** (-34.6%) |
| **Avg Revolving Balance** | **$1,256.60** | **$672.82** (-46.5%) |
| **Avg Utilization Ratio** | **30.0%** | **16.0%** |
| **Avg Months Inactive (12m)** | **2.27** | **2.69** |
| **Avg Service Contacts (12m)** | **2.36** | **2.97** |

---

## 🔍 Key Analytical Findings

1. **Transaction Frequency Is the Strongest Engagement Separator:** Customers with `<= 40` annual transactions churn at **31.53%** and `41–65` transactions churn at **30.05%**, whereas customers with `66–90` transactions churn at only **3.82%** and `91+` transactions churn at **0.18%** (`2` churned out of `1,116`).
2. **U-Shaped Credit Utilization Risk:** Low-utilization cardholders (`0–20%`, representing `52.79%` of the portfolio) exhibit the highest churn rate (**22.26%**, `1,190` churned accounts), mid-utilization segments (`41–80%`) stabilize at **6.44%–6.93%**, and maxed-out cardholders (`81–100%`) spike back to **20.34%**.
3. **Service Contact Escalation & Inactivity Windows:** Customers inactive for **3 months** (`21.48%` churn) or **4 months** (`29.89%` churn) exceed the `16.07%` baseline. Similarly, churn escalates sharply with support contacts—rising from **1.75%** (`0` contacts) to **22.63%** (`4` contacts), **33.52%** (`5` contacts), and **100.0%** (`54` of `54` customers at `6` contacts).
4. **Multi-Product Stickiness Cuts Attrition by >50%:** Customers holding only `1–2` bank products churn at **25.60%–27.84%**, compared to **10.50%–12.00%** among customers with `4–6` products (`Total_Relationship_Count`).
5. **Demographic & Card Tier Variance:** Female cardholders churn at **17.36%** vs **14.62%** for male cardholders; `Doctorate` (**21.06%**) and `Post-Graduate` (**17.83%**) segments churn above average; `Blue` cards drive **93.36%** of total churn volume (`1,519` of `1,627`), while small premium tiers (`Gold` **18.10%**, `Platinum` **25.00%**) show elevated rate sensitivity.

---

## 💡 Customer Retention Recommendations

1. **Automated 2-Month Inactivity Triggers:** Launch automated re-engagement nudges (bonus reward points, merchant offers, or fee waivers) as soon as an account reaches 2 consecutive inactive months—before churn jumps to `21.48%` at month 3 and `29.89%` at month 4.
2. **Low-Utilization Activation Campaigns:** Target the `0–20%` utilization segment (`5,346` customers, `$13,119.53` avg limit) with recurring bill-pay incentives and milestone spend bonuses to transition cardholders past the `65+` annual transaction threshold.
3. **High-Contact Service Recovery Protocol:** Route any customer reaching `3+` service contacts within 12 months into a priority retention queue with proactive issue resolution before escalation reaches the `5–6` contact cliff.
4. **Cross-Sell Product Bundling:** Incentivize single- and two-product cardholders (`25.6%–27.8%` churn) to adopt checking, savings, or loan products, anchoring them in the `4+` product retention band (`10.5%–12.0%` churn).

---

## 📈 Visualization Previews

Generated at 300 DPI by `src/churn_analytics/visualizations.py` into `Visualizations/`:

| Demographic & Segment Churn Rates | Inactivity & Service Contact Signals |
|---|---|
| ![Churn Rate by Segments](Visualizations/churn_rate_by_segments.png) | ![Inactivity and Contacts](Visualizations/churn_by_inactivity_and_contacts.png) |

| Transaction Volume vs Spend & Tier Churn | Utilization Band Volume & Churn Curve |
|---|---|
| ![Transaction Behavior](Visualizations/churn_by_transaction_behavior.png) | ![Utilization Band](Visualizations/churn_by_utilization_band.png) |

All 14 charts (including `churn_distribution.png`, `age_distribution.png`, `income_category.png`, `card_category.png`, `credit_limit_distribution.png`, `transaction_amount_distribution.png`, `correlation_heatmap.png`, `boxplot_credit_limit.png`, `gender_distribution.png`, and `churn_by_gender.png`) are saved in `Visualizations/`.

---

## 📊 Power BI Dashboards & BI Specifications

Existing `.pbix` report previews (`Power BI/Dashboards/`):

| Executive Dashboard | Customer Insights | Business Insights |
|---|---|---|
| ![Executive Dashboard](Power%20BI/Dashboards/Executive%20Dashboard.png) | ![Customer Insights](Power%20BI/Dashboards/Customer%20Insights.png) | ![Business Insights](Power%20BI/Dashboards/Business%20Insights.png) |

> **Power BI Assets:** Ready-to-use datasets (`Data/PowerBI/`), **24 DAX measures** ([DAX_Measures.dax](Power%20BI/DAX_Measures.dax)), custom JSON theme ([Banking_Analytics_Theme.json](Power%20BI/Banking_Analytics_Theme.json)), and a 5-page layout specification ([Dashboard_Specifications.md](Power%20BI/Dashboard_Specifications.md)) are included for Microsoft Power BI Desktop.

---

## 💻 SQL Analysis Examples

All SQL assets live in `MySQL/`:
- `MySQL/01_schema_setup.sql`: Creates `credit_card_churn`, typed `bankchurners` table with indexes, and `card_tier_benchmarks` lookup table.
- `MySQL/02_kpi_and_views.sql`: Creates 5 analytical views (`vw_kpi_summary`, `vw_customer_churn_summary`, `vw_churn_by_demographics`, `vw_churn_by_behavior`, `vw_high_risk_customers`).
- `MySQL/03_advanced_churn_analysis.sql`: Uses CTEs, window functions (`DENSE_RANK`, `RANK`, `SUM() OVER()`, `AVG() OVER()`, `ROW_NUMBER()`), `JOIN`s, `CASE` bucketing, and subqueries.

Example (Card Tier Performance vs Benchmark Targets + Window Ranking from `MySQL/03_advanced_churn_analysis.sql`):
```sql
WITH demographic_churn AS (
    SELECT
        CASE
            WHEN Customer_Age <= 35 THEN '<=35'
            WHEN Customer_Age BETWEEN 36 AND 45 THEN '36-45'
            WHEN Customer_Age BETWEEN 46 AND 55 THEN '46-55'
            ELSE '56+'
        END AS Age_Group,
        Income_Category,
        COUNT(*) AS Total_Customers,
        SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) AS Churned_Customers,
        ROUND(SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS Churn_Rate_Pct
    FROM bankchurners
    GROUP BY Age_Group, Income_Category
    HAVING COUNT(*) >= 50
)
SELECT
    Age_Group,
    Income_Category,
    Total_Customers,
    Churn_Rate_Pct,
    ROUND(Churn_Rate_Pct - AVG(Churn_Rate_Pct) OVER (), 2) AS Variance_From_Mean_Pct,
    DENSE_RANK() OVER (ORDER BY Churn_Rate_Pct DESC) AS Risk_Rank
FROM demographic_churn;
```

---

## 📁 Project Directory Structure

```text
Credit-Card-Customer-Churn-Analytics/
├── .env.example
├── .github/
│   └── workflows/
│       └── ci.yml
├── .gitignore
├── LICENSE
├── README.md
├── RESUME_AND_INTERVIEW.md
├── requirements.txt
├── run_pipeline.py
├── Data/
│   ├── Raw Data/
│   │   └── BankChurners.csv
│   ├── Cleaned Data/
│   │   └── BankChurners_Cleaned.csv
│   └── PowerBI/
│       ├── BankChurners_PowerBI.csv
│       ├── KPI_Summary_PowerBI.csv
│       └── Segment_Churn_PowerBI.csv
├── MySQL/
│   ├── 01_schema_setup.sql
│   ├── 02_kpi_and_views.sql
│   ├── 03_advanced_churn_analysis.sql
│   └── Load_CSV_To_MySQL.py
├── Power BI/
│   ├── Banking_Analytics_Theme.json
│   ├── Credit Card Customer Churn Analysis (Banking).pbix
│   ├── DAX_Measures.dax
│   ├── Dashboard_Specifications.md
│   └── Dashboards/
│       ├── Business Insights.png
│       ├── Customer Insights.png
│       └── Executive Dashboard.png
├── Reports/
│   ├── EDA_Report.txt
│   ├── KPI_Summary.csv
│   ├── Segmented_Churn_Analysis.csv
│   ├── Statistical_Analysis_Report.csv
│   └── analysis_insights.json
├── Scripts/
│   ├── Data_Cleaning_Python_Code/
│   │   └── BankChurners.py
│   └── Exploratory_Data_Analysis/
│       ├── EDA.PY
│       ├── EDA_Visualizations.py
│       └── Statistical_Analysis.py
├── src/
│   └── churn_analytics/
│       ├── __init__.py
│       ├── analysis.py
│       ├── cleaning.py
│       ├── config.py
│       ├── db_loader.py
│       ├── logging_utils.py
│       ├── validation.py
│       └── visualizations.py
├── tests/
│   ├── conftest.py
│   ├── test_data_validation.py
│   ├── test_pipeline.py
│   └── test_sql_and_security.py
└── Visualizations/
    └── *.png (14 high-resolution analytical charts)
```

---

## 🚀 Installation & Execution

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/Hariom9951/Credit-Card-Customer-Churn-Analytics.git
cd Credit-Card-Customer-Churn-Analytics
pip install -r requirements.txt
```

### 2. Run the Complete Python Pipeline
```bash
python run_pipeline.py
```
This validates the raw dataset, generates cleaned & Power BI-enriched CSVs, produces all reports in `Reports/`, and saves 14 charts in `Visualizations/`.

### 3. Run Automated Tests
```bash
python -m pytest -v
```

### 4. Run MySQL Integration (Optional)
Copy `.env.example` to `.env`, set `MYSQL_PASSWORD`, and run:
```powershell
# Windows PowerShell
Copy-Item .env.example .env
# Edit .env with your MySQL credentials, then:
python run_pipeline.py --with-db
```
```bash
# Linux / macOS
cp .env.example .env
python run_pipeline.py --with-db
```

---

## ⚠️ Limitations & Future Improvements

- **Static Historical Snapshot:** The dataset represents a 12-month historical snapshot without timestamped monthly cohorts, preventing time-series survival analysis.
- **No Predictive Deployment Yet:** Current deliverables focus on descriptive & diagnostic BI analytics; adding a calibrated churn-scoring model (e.g., Logistic Regression / Gradient Boosting with SHAP explainability) is a natural next step.
- **Power BI Desktop Verification:** The upgraded 5-page dashboard layout and DAX library are specified for Power BI Desktop and require opening in Power BI Desktop on Windows to apply to `.pbix` and re-export updated screenshots.

---

## 📄 License & Attribution

- **Code & Documentation License:** Distributed under the [MIT License](LICENSE).
- **Dataset Attribution:** Uses the publicly available *Credit Card Customers (`BankChurners.csv`)* dataset published on Kaggle ([sakshigoyal7/credit-card-customers](https://www.kaggle.com/datasets/sakshigoyal7/credit-card-customers)).

---

## 👨‍💻 Author

**Hariom Yadav**  
GitHub: [@Hariom9951](https://github.com/Hariom9951)
