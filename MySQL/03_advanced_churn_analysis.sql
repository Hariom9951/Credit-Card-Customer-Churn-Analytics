-- =============================================================================
-- 03_advanced_churn_analysis.sql
-- Advanced SQL analytical suite demonstrating CTEs, Window Functions, JOINs,
-- CASE segmentation, Subqueries, and Group Aggregations.
-- =============================================================================

USE credit_card_churn;

-- 1. Executive KPI Summary & Active vs Churned Behavioral Comparison
SELECT
    Attrition_Flag,
    COUNT(*) AS Customer_Count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS Portfolio_Share_Pct,
    ROUND(AVG(Credit_Limit), 2) AS Avg_Credit_Limit,
    ROUND(AVG(Total_Revolving_Bal), 2) AS Avg_Revolving_Balance,
    ROUND(AVG(Total_Trans_Amt), 2) AS Avg_Transaction_Amt,
    ROUND(AVG(Total_Trans_Ct), 2) AS Avg_Transaction_Ct,
    ROUND(AVG(Avg_Utilization_Ratio) * 100.0, 2) AS Avg_Utilization_Pct,
    ROUND(AVG(Months_Inactive_12_mon), 2) AS Avg_Months_Inactive,
    ROUND(AVG(Contacts_Count_12_mon), 2) AS Avg_Contacts
FROM bankchurners
GROUP BY Attrition_Flag;

-- 2. Card Tier Performance vs Benchmark Targets (JOIN + Aggregates)
SELECT
    b.Card_Category,
    t.Tier_Rank,
    t.Annual_Fee_USD,
    COUNT(*) AS Total_Customers,
    SUM(CASE WHEN b.Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) AS Churned_Customers,
    ROUND(
        SUM(CASE WHEN b.Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS Churn_Rate_Pct,
    ROUND(AVG(b.Total_Trans_Amt), 2) AS Actual_Avg_Spend,
    t.Target_Annual_Spend_USD,
    ROUND(AVG(b.Total_Trans_Amt) - t.Target_Annual_Spend_USD, 2) AS Spend_Variance_vs_Target,
    ROUND(AVG(b.Avg_Utilization_Ratio), 4) AS Actual_Avg_Utilization,
    t.Target_Min_Utilization
FROM bankchurners b
INNER JOIN card_tier_benchmarks t
    ON b.Card_Category = t.Card_Category
GROUP BY
    b.Card_Category,
    t.Tier_Rank,
    t.Annual_Fee_USD,
    t.Target_Annual_Spend_USD,
    t.Target_Min_Utilization
ORDER BY t.Tier_Rank;

-- 3. Demographic Churn Ranking with CTE + Window Functions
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
        ROUND(
            SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
            2
        ) AS Churn_Rate_Pct
    FROM bankchurners
    GROUP BY Age_Group, Income_Category
    HAVING COUNT(*) >= 50
)
SELECT
    Age_Group,
    Income_Category,
    Total_Customers,
    Churned_Customers,
    Churn_Rate_Pct,
    ROUND(AVG(Churn_Rate_Pct) OVER (), 2) AS Avg_Segment_Churn_Pct,
    ROUND(Churn_Rate_Pct - AVG(Churn_Rate_Pct) OVER (), 2) AS Variance_From_Mean_Pct,
    DENSE_RANK() OVER (ORDER BY Churn_Rate_Pct DESC) AS Risk_Rank
FROM demographic_churn
ORDER BY Risk_Rank, Total_Customers DESC;

-- 4. Education Level & Card Category Churn Matrix with Cumulative Share (Window Functions)
WITH edu_stats AS (
    SELECT
        Education_Level,
        COUNT(*) AS Total_Customers,
        SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) AS Churned_Customers,
        ROUND(
            SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
            2
        ) AS Churn_Rate_Pct
    FROM bankchurners
    GROUP BY Education_Level
)
SELECT
    Education_Level,
    Total_Customers,
    Churned_Customers,
    Churn_Rate_Pct,
    ROUND(
        SUM(Churned_Customers) OVER (ORDER BY Churned_Customers DESC) * 100.0 /
        SUM(Churned_Customers) OVER (),
        2
    ) AS Cumulative_Churn_Share_Pct,
    RANK() OVER (ORDER BY Churn_Rate_Pct DESC) AS Churn_Rate_Rank
FROM edu_stats
ORDER BY Churn_Rate_Pct DESC;

-- 5. Transaction Frequency & Inactivity Risk Segmentation (CTE + CASE + Window)
WITH behavioral_tiers AS (
    SELECT
        CLIENTNUM,
        Attrition_Flag,
        CASE
            WHEN Total_Trans_Ct <= 40 THEN 'Low (<=40)'
            WHEN Total_Trans_Ct <= 65 THEN 'Moderate (41-65)'
            WHEN Total_Trans_Ct <= 90 THEN 'High (66-90)'
            ELSE 'Very High (91+)'
        END AS Trans_Frequency_Tier,
        CASE
            WHEN Months_Inactive_12_mon <= 1 THEN '0-1 mos'
            WHEN Months_Inactive_12_mon = 2 THEN '2 mos'
            WHEN Months_Inactive_12_mon = 3 THEN '3 mos'
            ELSE '4+ mos'
        END AS Inactivity_Tier,
        Total_Trans_Amt,
        Avg_Utilization_Ratio
    FROM bankchurners
)
SELECT
    Trans_Frequency_Tier,
    Inactivity_Tier,
    COUNT(*) AS Total_Customers,
    SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) AS Churned_Customers,
    ROUND(
        SUM(CASE WHEN Attrition_Flag = 'Attrited Customer' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS Churn_Rate_Pct,
    ROUND(AVG(Total_Trans_Amt), 2) AS Avg_Spend_USD
FROM behavioral_tiers
GROUP BY Trans_Frequency_Tier, Inactivity_Tier
ORDER BY Churn_Rate_Pct DESC, Total_Customers DESC;

-- 6. Subquery: High-Credit-Limit Customers Transacting Below Their Card Tier Average
SELECT
    b.CLIENTNUM,
    b.Card_Category,
    b.Income_Category,
    b.Credit_Limit,
    b.Total_Trans_Amt,
    b.Total_Trans_Ct,
    b.Months_Inactive_12_mon,
    b.Attrition_Flag
FROM bankchurners b
WHERE b.Credit_Limit >= 10000
  AND b.Total_Trans_Amt < (
      SELECT AVG(b2.Total_Trans_Amt)
      FROM bankchurners b2
      WHERE b2.Card_Category = b.Card_Category
  )
ORDER BY b.Credit_Limit DESC, b.Total_Trans_Amt ASC
LIMIT 25;

-- 7. Top High-Value Active Customers Showing Early Attrition Signals (Retention Priority)
WITH prioritized_retention AS (
    SELECT
        b.CLIENTNUM,
        b.Card_Category,
        b.Income_Category,
        b.Credit_Limit,
        b.Total_Trans_Amt,
        b.Total_Trans_Ct,
        b.Months_Inactive_12_mon,
        b.Contacts_Count_12_mon,
        b.Avg_Utilization_Ratio,
        ROW_NUMBER() OVER (
            PARTITION BY b.Card_Category
            ORDER BY b.Credit_Limit DESC, b.Months_Inactive_12_mon DESC
        ) AS Tier_Priority_Rank
    FROM bankchurners b
    WHERE b.Attrition_Flag = 'Existing Customer'
      AND (b.Months_Inactive_12_mon >= 3 OR b.Contacts_Count_12_mon >= 4)
      AND b.Total_Trans_Ct <= 50
)
SELECT
    p.CLIENTNUM,
    p.Card_Category,
    t.Annual_Fee_USD,
    p.Income_Category,
    p.Credit_Limit,
    p.Total_Trans_Amt,
    p.Total_Trans_Ct,
    p.Months_Inactive_12_mon,
    p.Contacts_Count_12_mon,
    p.Tier_Priority_Rank
FROM prioritized_retention p
INNER JOIN card_tier_benchmarks t
    ON p.Card_Category = t.Card_Category
WHERE p.Tier_Priority_Rank <= 5
ORDER BY t.Tier_Rank DESC, p.Tier_Priority_Rank ASC;
