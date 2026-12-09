-- =============================================================================
-- 01_schema_setup.sql
-- Initializes the credit_card_churn database, typed customer table, indexes,
-- and card tier reference table for Credit Card Customer Churn Analytics.
-- =============================================================================

CREATE DATABASE IF NOT EXISTS credit_card_churn
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE credit_card_churn;

CREATE TABLE IF NOT EXISTS bankchurners (
    CLIENTNUM BIGINT NOT NULL,
    Attrition_Flag VARCHAR(32) NOT NULL,
    Customer_Age INT NOT NULL,
    Gender CHAR(1) NOT NULL,
    Dependent_count INT NOT NULL,
    Education_Level VARCHAR(32) NOT NULL,
    Marital_Status VARCHAR(32) NOT NULL,
    Income_Category VARCHAR(32) NOT NULL,
    Card_Category VARCHAR(16) NOT NULL,
    Months_on_book INT NOT NULL,
    Total_Relationship_Count INT NOT NULL,
    Months_Inactive_12_mon INT NOT NULL,
    Contacts_Count_12_mon INT NOT NULL,
    Credit_Limit DECIMAL(12, 2) NOT NULL,
    Total_Revolving_Bal INT NOT NULL,
    Avg_Open_To_Buy DECIMAL(12, 2) NOT NULL,
    Total_Amt_Chng_Q4_Q1 DECIMAL(8, 4) NOT NULL,
    Total_Trans_Amt INT NOT NULL,
    Total_Trans_Ct INT NOT NULL,
    Total_Ct_Chng_Q4_Q1 DECIMAL(8, 4) NOT NULL,
    Avg_Utilization_Ratio DECIMAL(6, 4) NOT NULL,
    PRIMARY KEY (CLIENTNUM),
    INDEX idx_attrition_flag (Attrition_Flag),
    INDEX idx_card_category (Card_Category),
    INDEX idx_income_category (Income_Category),
    INDEX idx_customer_age (Customer_Age)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS card_tier_benchmarks (
    Card_Category VARCHAR(16) NOT NULL,
    Tier_Rank INT NOT NULL,
    Annual_Fee_USD DECIMAL(8, 2) NOT NULL,
    Target_Min_Utilization DECIMAL(5, 2) NOT NULL,
    Target_Annual_Spend_USD DECIMAL(10, 2) NOT NULL,
    PRIMARY KEY (Card_Category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO card_tier_benchmarks (
    Card_Category, Tier_Rank, Annual_Fee_USD, Target_Min_Utilization, Target_Annual_Spend_USD
) VALUES
    ('Blue', 1, 0.00, 0.25, 4000.00),
    ('Silver', 2, 95.00, 0.20, 6000.00),
    ('Gold', 3, 250.00, 0.15, 7500.00),
    ('Platinum', 4, 550.00, 0.15, 9000.00)
ON DUPLICATE KEY UPDATE
    Tier_Rank = VALUES(Tier_Rank),
    Annual_Fee_USD = VALUES(Annual_Fee_USD),
    Target_Min_Utilization = VALUES(Target_Min_Utilization),
    Target_Annual_Spend_USD = VALUES(Target_Annual_Spend_USD);
