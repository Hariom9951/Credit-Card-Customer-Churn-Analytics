-- =============================================================================
-- 02_kpi_and_views.sql
-- Reusable analytical views for BI tools (Power BI) and ad-hoc reporting.
-- =============================================================================

USE credit_card_churn;

CREATE OR REPLACE VIEW vw_kpi_summary AS
SELECT
    COUNT(*) AS Total_Customers,
    SUM(CASE WHEN Attrition_Flag = 'Existing Customer' THEN 1 ELSE 0 END) AS Active_Customers,
    SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) AS Churned_Customers,
    ROUND(
        SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS Churn_Rate_Pct,
    ROUND(
        SUM(CASE WHEN Attrition_Flag = 'Existing Customer' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS Retention_Rate_Pct,
    ROUND(AVG(Credit_Limit), 2) AS Avg_Credit_Limit,
    ROUND(AVG(Total_Trans_Amt), 2) AS Avg_Transaction_Amount,
    ROUND(AVG(Total_Trans_Ct), 2) AS Avg_Transaction_Count,
    ROUND(AVG(Avg_Utilization_Ratio) * 100.0, 2) AS Avg_Utilization_Pct
FROM bankchurners;

CREATE OR REPLACE VIEW vw_customer_churn_summary AS
SELECT
    Attrition_Flag,
    COUNT(*) AS Customer_Count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM bankchurners), 2) AS Share_Pct,
    ROUND(AVG(Credit_Limit), 2) AS Avg_Credit_Limit,
    ROUND(AVG(Total_Trans_Amt), 2) AS Avg_Transaction_Amount,
    ROUND(AVG(Total_Trans_Ct), 2) AS Avg_Transaction_Count,
    ROUND(AVG(Avg_Utilization_Ratio) * 100.0, 2) AS Avg_Utilization_Pct
FROM bankchurners
GROUP BY Attrition_Flag;

CREATE OR REPLACE VIEW vw_churn_by_demographics AS
SELECT
    CASE
        WHEN Customer_Age <= 35 THEN '<=35'
        WHEN Customer_Age BETWEEN 36 AND 45 THEN '36-45'
        WHEN Customer_Age BETWEEN 46 AND 55 THEN '46-55'
        ELSE '56+'
    END AS Age_Group,
    Gender,
    Income_Category,
    Education_Level,
    COUNT(*) AS Total_Customers,
    SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) AS Churned_Customers,
    ROUND(
        SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS Churn_Rate_Pct
FROM bankchurners
GROUP BY Age_Group, Gender, Income_Category, Education_Level;

CREATE OR REPLACE VIEW vw_churn_by_behavior AS
SELECT
    CASE
        WHEN Avg_Utilization_Ratio <= 0.20 THEN '0-20%'
        WHEN Avg_Utilization_Ratio <= 0.40 THEN '21-40%'
        WHEN Avg_Utilization_Ratio <= 0.60 THEN '41-60%'
        WHEN Avg_Utilization_Ratio <= 0.80 THEN '61-80%'
        ELSE '81-100%'
    END AS Utilization_Band,
    CASE
        WHEN Total_Trans_Ct <= 40 THEN 'Low (<=40)'
        WHEN Total_Trans_Ct <= 65 THEN 'Moderate (41-65)'
        WHEN Total_Trans_Ct <= 90 THEN 'High (66-90)'
        ELSE 'Very High (91+)'
    END AS Trans_Frequency_Tier,
    Months_Inactive_12_mon,
    COUNT(*) AS Total_Customers,
    SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) AS Churned_Customers,
    ROUND(
        SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS Churn_Rate_Pct
FROM bankchurners
GROUP BY Utilization_Band, Trans_Frequency_Tier, Months_Inactive_12_mon;

CREATE OR REPLACE VIEW vw_high_risk_customers AS
SELECT
    b.CLIENTNUM,
    b.Card_Category,
    b.Income_Category,
    b.Customer_Age,
    b.Months_Inactive_12_mon,
    b.Contacts_Count_12_mon,
    b.Total_Trans_Ct,
    b.Total_Trans_Amt,
    b.Avg_Utilization_Ratio,
    b.Attrition_Flag
FROM bankchurners b
WHERE b.Attrition_Flag = 'Existing Customer'
  AND (
      b.Months_Inactive_12_mon >= 3
      OR b.Contacts_Count_12_mon >= 4
      OR (b.Total_Trans_Ct <= 40 AND b.Avg_Utilization_Ratio <= 0.20)
  );
