# Resume & Interview Preparation Guide

> All metrics, tools, and implementations referenced below are strictly verified against this repository's executed pipeline (`Reports/analysis_insights.json`), SQL suite (`MySQL/`), Power BI specifications (`Power BI/`), and automated test suite (`tests/`).

---

## 1. Resume Bullet Points — Data Analyst Role

- Engineered an end-to-end, cross-platform Python analytics pipeline (`pandas`, `numpy`, `matplotlib`, `seaborn`) processing **10,127** credit card customer records with automated schema/domain validation, generating **14** publication-grade visualizations and identifying a **16.07%** portfolio churn rate (**1,627** attrited customers).
- Performed multi-dimensional churn segmentation in Python and MySQL (CTEs, window functions, `JOIN`s, `CASE` bucketing, and subqueries), uncovering key risk drivers including **31.53%** churn among low-frequency transactors (`<=40` txns/yr vs. **0.18%** for `91+`), **22.26%** churn in the `0–20%` utilization band, and **27.84%** churn among 2-product customers.
- Automated reproducibility and data quality assurance with **11 `pytest` automated tests** and a dual-job GitHub Actions CI/CD workflow (including an isolated MySQL 8.0 integration service) while securing database connectivity via environment variables and `.env.example`.

---

## 2. Resume Bullet Points — Business Intelligence (BI) Analyst Role

- Authored a 5-page Power BI dashboard specification, custom JSON theme, and **24 DAX measures** tracking core banking KPIs (**10,127** customers, **83.93%** retention rate, **$8,631.95** average credit limit, **$4,404.09** average annual spend, and **27.49%** average utilization) backed by an enriched 30-column dataset (`BankChurners_PowerBI.csv`).
- Built **5 reusable MySQL reporting views** (`vw_kpi_summary`, `vw_churn_by_demographics`, `vw_churn_by_behavior`, `vw_customer_churn_summary`, `vw_high_risk_customers`) and SQLAlchemy ingestion scripts to feed self-service BI dashboards and retention priority queues.
- Translated behavioral telemetry into targeted retention rules, surfacing a **33.5%** transaction spend gap (`$3,095.03` churned vs. `$4,654.66` active), a **21.48%–29.89%** churn spike at `3–4` inactive months, and **100%** attrition at `6` service contacts.

---

## 3. Professional Project Description

**Credit Card Customer Churn Analytics (Python | MySQL | Power BI | GitHub Actions)**  
Developed an end-to-end retail banking analytics project analyzing customer attrition across 10,127 cardholders. Built a modular Python package (`src/churn_analytics`) with a unified CLI entry point (`run_pipeline.py`) that validates raw data, removes leaky classifier columns, enriches demographic/behavioral tiers, exports KPI and statistical reports, and produces 14 analytical charts. Integrated a MySQL 8.0 relational schema with indexed tables, analytical views, and advanced SQL queries (CTEs, window functions, `JOIN`s, and subqueries), alongside Power BI-ready datasets, a DAX measures library, automated `pytest` tests, and a dual-job GitHub Actions CI pipeline.

---

## 4. 60-Second Interview Explanation

> "I built an end-to-end Credit Card Customer Churn Analytics project analyzing 10,127 banking customers to understand why 16.07% of cardholders churn and how retention teams can intervene earlier.  
> On the engineering side, I structured a modular Python pipeline with schema and range validation, automated statistical and EDA reporting, and 14 visualizations, all tested via `pytest` and GitHub Actions. I also integrated MySQL using SQLAlchemy and PyMySQL with environment-based credentials, creating indexed tables, reusable BI views, and advanced analytical queries using CTEs, window functions, and joins. For BI, I prepared enriched datasets, a custom theme, and DAX measures for a multi-page Power BI dashboard.  
> Analytically, the biggest finding was that churn is heavily behavioral rather than purely demographic: customers making 40 or fewer transactions a year churn at 31.5% compared to just 0.18% for 91+ transactions, churned customers spend 33.5% less ($3,095 vs $4,655), and customers with 1–2 bank products churn at more than double the rate of those with 4–6 products. These insights directly informed early inactivity triggers at month 2, low-utilization activation offers, and priority service recovery after 3+ support contacts."

---

## 5. 20 Project-Specific Interview Questions & Answers

1. **What business problem does this project solve?**  
   It identifies which credit card customers are churning (`1,627` of `10,127`, or `16.07%`) and quantifies the behavioral and demographic signals that precede attrition so retention teams can intervene proactively.

2. **Why did you drop the two `Naive_Bayes_Classifier_*` columns during cleaning?**  
   Those columns in the raw Kaggle `BankChurners.csv` file are pre-computed model probability outputs derived from the target variable. Keeping them causes target leakage in any analytical or predictive workflow, so `cleaning.py` drops them to produce a clean 21-column dataset.

3. **How did you ensure data quality before running analysis?**  
   I implemented `validation.py` (`validate_raw_dataframe`, `validate_cleaned_dataframe`) checking required schemas, zero nulls, unique `CLIENTNUM` primary keys, valid categorical domains (`Attrition_Flag`, `Gender`, `Card_Category`), positive `Credit_Limit`, age bounds `[18, 100]`, and utilization bounds `[0, 1]`.

4. **What are the top behavioral differences between active and churned customers?**  
   Churned customers average **44.93** transactions and **$3,095.03** annual spend vs. **68.67** transactions and **$4,654.66** for active customers; they also carry half the revolving balance (**$672.82** vs. **$1,256.60**) and lower utilization (**16.0%** vs. **30.0%**).

5. **How does transaction frequency impact churn?**  
   There is a sharp engagement cliff: customers with `<=40` transactions churn at **31.53%** and `41–65` churn at **30.05%**, whereas `66–90` drops to **3.82%** and `91+` drops to **0.18%**.

6. **Explain the U-shaped pattern in credit utilization churn.**  
   Customers in the `0–20%` utilization band churn at **22.26%** (likely disengaged or dormant cards), `41–80%` drops to **6.44%–6.93%** (healthy regular usage), and `81–100%` rises back to **20.34%** (credit-stressed cardholders).

7. **What early warning signals did you uncover from inactivity and support contacts?**  
   Churn jumps from **4.48%** at `1` inactive month and **15.39%** at `2` months to **21.48%** at `3` months and **29.89%** at `4` months. For support contacts, churn climbs steadily from **1.75%** (`0` contacts) to **22.63%** (`4`), **33.52%** (`5`), and **100.0%** (`6` contacts, all 54 customers).

8. **Does multi-product banking relationship depth affect retention?**  
   Yes. Customers with `1–2` products churn at **25.60%–27.84%**, while customers with `4–6` products churn at **10.50%–12.00%**, confirming strong cross-product stickiness.

9. **Which card tier accounts for most churn volume vs. highest churn rate?**  
   `Blue` cards represent `93.18%` of customers (`9,436`) and `93.36%` of all churned accounts (`1,519` of `1,627`, **16.10%** rate). `Platinum` (`25.00%`, `n=20`) and `Gold` (`18.10%`, `n=116`) have higher percentage rates on much smaller bases.

10. **How did you fix visualization issues in the original charts?**  
    I disabled matplotlib's `$` math-mode parser (`text.parse_math = False`) so labels like `$40K - $60K` stopped rendering as italicized math text, standardized a banking color palette, added data/percentage labels, exported at 300 DPI, and added 4 new churn-rate and segmentation charts.

11. **How is the Python codebase structured for maintainability?**  
    Core logic lives in `src/churn_analytics/` separated by responsibility (`config.py`, `logging_utils.py`, `validation.py`, `cleaning.py`, `analysis.py`, `visualizations.py`, `db_loader.py`), orchestrated by a single CLI entry point `run_pipeline.py`.

12. **How did you handle cross-platform compatibility across Windows and Linux?**  
    Replaced all hardcoded Windows `C:\Users\...` paths with `pathlib.Path` relative to `BASE_DIR`, used UTF-8 file encoding explicitly, and configured matplotlib with the headless `Agg` backend so charts render identically in Linux CI containers.

13. **How did you secure MySQL credentials?**  
    Removed hardcoded passwords and moved all database settings (`MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`) into environment variables loaded via `python-dotenv`, documented in `.env.example`, with `.env` excluded in `.gitignore`.

14. **How is the MySQL schema designed and loaded idempotently?**  
    `01_schema_setup.sql` defines `bankchurners` with `CLIENTNUM` as `BIGINT PRIMARY KEY`, typed `DECIMAL`/`INT`/`VARCHAR` columns, secondary indexes on high-cardinality filter columns, and a `card_tier_benchmarks` lookup table. `db_loader.py` clears and reloads `bankchurners` in chunked transactions and verifies exact row counts (`10,127`).

15. **Give an example of window functions used in your SQL analysis.**  
    In `03_advanced_churn_analysis.sql`, I used `AVG(Churn_Rate_Pct) OVER ()` to compute portfolio variance per demographic cohort, `DENSE_RANK() OVER (ORDER BY Churn_Rate_Pct DESC)` to rank risky segments, `SUM(Churned_Customers) OVER (...)` for cumulative churn share, and `ROW_NUMBER() OVER (PARTITION BY Card_Category ...)` for top at-risk accounts per tier.

16. **How did you use JOINs and subqueries in MySQL?**  
    I joined `bankchurners` with `card_tier_benchmarks` on `Card_Category` to compare actual spend/utilization against tier targets, and used a correlated subquery (`WHERE b.Total_Trans_Amt < (SELECT AVG(b2.Total_Trans_Amt) ... WHERE b2.Card_Category = b.Card_Category)`) to flag high-limit customers under-spending relative to their tier.

17. **What DAX measures did you design for Power BI?**  
    In `Power BI/DAX_Measures.dax`, I defined `Churn Rate %`, `Retention Rate %`, `Portfolio Churn Rate Benchmark` (using `ALL`), `Churn Rate Variance vs Portfolio`, `Transaction Spend Gap` (Active vs Churned spend delta), `At-Risk Active Customers`, and dynamic conditional color formatting (`High-Risk Churn Color`).

18. **What gaps did you identify when reviewing the existing `.pbix` file?**  
    Inspecting the `.pbix` layout and screenshots revealed `₹` currency symbols on USD metrics, an `Inactive Months vs Churn` chart mapped to `Contacts_Count_12_mon`, and a 4-decimal `10.1270K` customer card. Since Power BI Desktop isn't installed locally, I documented those exact fixes and provided Power BI-ready CSVs, DAX, JSON theme, and a 5-page spec.

19. **How does your GitHub Actions CI/CD workflow validate the project?**  
    `ci.yml` runs two jobs on push/PR: `pipeline-and-tests` executes `run_pipeline.py`, verifies all report and chart artifacts, and runs `pytest -v`; `mysql-integration` spins up an isolated `mysql:8.0` service container, loads the dataset via `--with-db`, and executes `03_advanced_churn_analysis.sql`.

20. **What are the main limitations and next steps for this project?**  
    Because the dataset is a static 12-month snapshot without monthly timestamps, survival/time-to-churn modeling isn't possible. The next phase would be adding a calibrated churn prediction model (e.g., Logistic Regression / XGBoost with SHAP feature importance) and applying the 5-page layout inside Power BI Desktop.

---

## 6. Technical & Business Skills Demonstrated

- **Technical Skills:** Python (`pandas`, `numpy`, `matplotlib`, `seaborn`, `SQLAlchemy`, `PyMySQL`, `python-dotenv`), SQL / MySQL 8.0 (DDL, Views, CTEs, Window Functions, Subqueries, Indexing), Power BI (DAX measures, Data Modeling specs, JSON Themes), Software Engineering (Modular Packaging, Data Validation, `pytest`, Git, GitHub Actions CI/CD, Secret Hygiene).
- **Business & Analytics Skills:** Banking KPI Design, Customer Attrition & Retention Analysis, Behavioral & Demographic Segmentation, Root-Cause Telemetry Analysis, Actionable Retention Playbook Formulation, Stakeholder Storytelling.
