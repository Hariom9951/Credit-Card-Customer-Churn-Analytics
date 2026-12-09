# Power BI Dashboard Specifications & Setup Guide

> **Verification Note:** Microsoft Power BI Desktop is not installed in this local environment. The existing workbook (`Power BI/Credit Card Customer Churn Analysis (Banking).pbix`) was inspected read-only (3 pages: `Executive Dashboard`, `Customer Insights `, `Business Insights`) and was **not** modified or re-rendered in Power BI Desktop. All Power BI-ready datasets, DAX measures, theme configuration, and 5-page specifications below are prepared for direct import and verification in Power BI Desktop.

---

## 1. Power BI-Ready Datasets

Generated automatically by `python run_pipeline.py`:

| File | Purpose | Rows |
|---|---|---|
| `Data/PowerBI/BankChurners_PowerBI.csv` | Primary fact table with pre-built buckets (`Age_Group`, `Tenure_Band`, `Utilization_Band`, `Trans_Frequency_Tier`, `Inactivity_Tier`, `Is_Churned`, `Spend_Per_Transaction`) | 10,127 |
| `Data/PowerBI/KPI_Summary_PowerBI.csv` | Pre-aggregated portfolio KPI reference table | 10 |
| `Data/PowerBI/Segment_Churn_PowerBI.csv` | Pre-aggregated churn metrics across 12 demographic & behavioral dimensions | 60+ |

### Recommended Fixes When Opening the Existing `.pbix`
1. Replace the `₹` currency formatting on `Avg Credit Limit` and `Avg Transaction Amount` cards with USD (`$`), matching the dataset's `$40K - $60K` income tiers.
2. On the `Business Insights` page, update the `Inactive Months vs Churn` chart axis from `Contacts_Count_12_mon` to `Months_Inactive_12_mon` (and add a separate chart for `Contacts_Count_12_mon`).
3. Format `Total Customers` card to integer/2-decimal display (`10,127` or `10.13K`) instead of `10.1270K`.
4. Import `Power BI/Banking_Analytics_Theme.json` via **View → Themes → Browse for themes**.

---

## 2. Theme & Color Palette (`Banking_Analytics_Theme.json`)

| Role | Hex Code | Usage |
|---|---|---|
| Primary / Active Customers | `#1E5AA8` | Retained/existing customer series & primary bars |
| Alert / Churned Customers | `#D94848` | Attrited customers & segments above 16.07% churn |
| Retention / Positive | `#2E8B57` | Retention KPIs & high-engagement tiers |
| Accent / Neutral | `#D97706` | Warning thresholds & benchmark overlays |
| Canvas Background | `#F8FAFC` | Light slate report background with `#FFFFFF` cards |

---

## 3. Global Slicers (Sync Across All 5 Pages)

Add a clean right-hand or top filter bar synced across pages:
- `Card_Category` (`Blue`, `Silver`, `Gold`, `Platinum`)
- `Income_Category` (`Less than $40K` .. `$120K +`, `Unknown`)
- `Gender` (`F`, `M`)
- `Education_Level`
- `Age_Group` (`<=35`, `36-45`, `46-55`, `56+`)

---

## 4. Five-Page Dashboard Layout Specification

### Page 1: Executive Overview
- **Top KPI Card Row (6 Cards):** `[Total Customers]`, `[Active Customers]`, `[Churned Customers]`, `[Churn Rate %]`, `[Retention Rate %]`, `[Average Credit Limit]`
- **Left Visual:** Donut Chart — `Customer_Status` (`[Total Customers]`)
- **Center Visual:** Clustered Bar Chart — `Card_Category` vs `[Churn Rate %]` with `[Portfolio Churn Rate Benchmark]` constant line (`16.07%`) and `[High-Risk Churn Color]` conditional formatting
- **Right Visual:** Clustered Column Chart — `Age_Group` vs `[Total Customers]` split by `Customer_Status`

### Page 2: Customer Demographics
- **Top KPI Row (4 Cards):** `[Average Credit Limit]`, `[Average Transaction Amount]`, `[Average Utilization Ratio]`, `[Average Transaction Count]`
- **Top Left:** Clustered Bar Chart — `Income_Category` vs `[Churn Rate %]` & `[Total Customers]`
- **Top Right:** Clustered Bar Chart — `Education_Level` vs `[Churn Rate %]`
- **Bottom Left:** Stacked Column Chart — `Gender` & `Marital_Status` vs `[Total Customers]` (legend: `Customer_Status`)
- **Bottom Right:** Matrix — `Income_Category` rows × `[Total Customers]`, `[Churn Rate %]`, `[Average Credit Limit]`, `[Average Transaction Amount]`

### Page 3: Customer Churn Analysis
- **Top Left:** Clustered Column Chart — `Months_Inactive_12_mon` vs `[Churn Rate %]`
- **Top Right:** Clustered Column Chart — `Contacts_Count_12_mon` vs `[Churn Rate %]`
- **Bottom Left:** Clustered Bar Chart — `Total_Relationship_Count` (number of bank products) vs `[Churn Rate %]`
- **Bottom Right:** Ribbon / Stacked Bar Chart — `Tenure_Band` vs `[Churn Rate %]`

### Page 4: Transaction & Financial Behavior
- **Top KPI Row:** `[Active Avg Transaction Amount]`, `[Churned Avg Transaction Amount]`, `[Transaction Spend Gap]`, `[Average Spend Per Transaction]`, `[Average Revolving Balance]`
- **Left Visual:** Scatter Plot — `Total_Trans_Ct` (X) vs `Total_Trans_Amt` (Y), Legend = `Customer_Status`
- **Top Right:** Line & Clustered Column Chart — `Utilization_Band` (`0-20%`..`81-100%`) with Volume bars and `[Churn Rate %]` line
- **Bottom Right:** Clustered Column Chart — `Trans_Frequency_Tier` vs `[Churn Rate %]`

### Page 5: Customer Retention Insights
- **Top KPI Cards:** `[At-Risk Active Customers]`, `[At-Risk Share of Active %]`, `[Average Inactive Months]`, `[Average Service Contacts]`
- **Main Table (Actionable Retention Queue):** Filter to `Customer_Status = "Active"` and `Months_Inactive_12_mon >= 3` OR `Contacts_Count_12_mon >= 4` OR (`Total_Trans_Ct <= 40` AND `Avg_Utilization_Ratio <= 0.20`), showing `CLIENTNUM`, `Card_Category`, `Income_Category`, `Credit_Limit`, `Total_Trans_Amt`, `Total_Trans_Ct`, `Months_Inactive_12_mon`, `Contacts_Count_12_mon`.
- **Side Callout Card / Text Panel:** Prioritized retention playbook mapped to low-utilization activation, 2-month inactivity triggers, and high-contact service recovery.

---

## 5. Step-by-Step Power BI Desktop Setup

1. Open **Microsoft Power BI Desktop**.
2. Click **Get data → Text/CSV** and load `Data/PowerBI/BankChurners_PowerBI.csv`.
3. Verify data types in Power Query (`CLIENTNUM` as Whole Number, `Credit_Limit` / `Avg_Open_To_Buy` as Decimal/Currency `$`, `Avg_Utilization_Ratio` as Decimal/Percentage).
4. Apply the visual theme: **View → Themes → Browse for themes → `Power BI/Banking_Analytics_Theme.json`**.
5. Create a dedicated `_Measures` table or add measures from `Power BI/DAX_Measures.dax`.
6. Build Pages 1–5 per Section 4 above and configure cross-page synced slicers.
