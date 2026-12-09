# 💳 Credit Card Customer Churn Analytics

An end-to-end **Data Analytics** project investigating credit card customer attrition in retail banking using **Python, MySQL, and Power BI**.

The project uncovers key behavioral, demographic, and financial drivers behind customer churn across **10,127 bank customers**, combining data cleaning, exploratory data analysis (EDA), descriptive statistics, SQL querying & views, and interactive Power BI dashboards to support customer retention decisions.

---

## 📌 Project Overview

Customer attrition directly increases acquisition costs and reduces recurring revenue in credit card portfolios. This project implements a complete analytics workflow to quantify churn, profile high-risk segments, and translate findings into actionable retention strategies.

### 🎯 Objectives
- Clean and validate raw banking customer records for reliable downstream analysis
- Perform Exploratory Data Analysis (EDA) and generate distribution/correlation visuals
- Compute descriptive statistics and detect outliers across numerical attributes
- Model analytical queries and reusable SQL views in MySQL
- Build a multi-page interactive Power BI dashboard for executive and operational insights
- Formulate targeted business recommendations to reduce customer churn

---

## 📊 Dataset Information

| Attribute | Details |
|---|---|
| Dataset | BankChurners (Credit Card Customers) |
| Source | Kaggle |
| Records | 10,127 |
| Features | 23 raw columns (21 cleaned columns after dropping pre-computed classifier columns) |
| Target Variable | `Attrition_Flag` (`Existing Customer` vs `Attrited Customer`) |

---

## 🛠️ Tools & Technologies

- **Python**: Pandas, NumPy, Matplotlib, Seaborn, SQLAlchemy, PyMySQL
- **Database**: MySQL (schema setup, analytical queries, and reporting views)
- **BI & Visualization**: Microsoft Power BI (`Power BI/Credit Card Customer Churn Analysis (Banking).pbix`)
- **Version Control**: Git & GitHub

---

## 🔄 Analytics Workflow

```text
Raw Dataset (Data/Raw Data/BankChurners.csv)
     │
     ▼
Data Cleaning in Python (Scripts/Data_Cleaning_Python_Code/BankChurners.py)
     │
     ▼
Cleaned Dataset (Data/Cleaned Data/BankChurners_Cleaned.csv)
     │
     ├──► Exploratory Data Analysis & Charts (EDA.PY, EDA_Visualizations.py)
     ├──► Statistical Analysis & Outlier Detection (Statistical_Analysis.py)
     ├──► MySQL Ingestion, Queries & Views (MySQL/)
     └──► Interactive Power BI Dashboards (Power BI/)
```

---

## 🧪 Analysis Components

### 1. Data Cleaning (`Scripts/Data_Cleaning_Python_Code/BankChurners.py`)
- Checked missing values and duplicate rows across all 10,127 records
- Removed the two leaky Naive Bayes classifier columns from the raw dataset
- Exported the clean 21-column dataset to `Data/Cleaned Data/BankChurners_Cleaned.csv`

### 2. Exploratory Data Analysis (`Scripts/Exploratory_Data_Analysis/`)
- `EDA.PY`: Generates a full summary report (`Reports/EDA_Report.txt`) covering dataset shape, data types, distributions, categorical breakdowns, correlation matrix, and churn split
- `EDA_Visualizations.py`: Produces 10 charts in `Visualizations/` covering churn distribution, gender, age, income category, card category, credit limit, transaction amount, credit limit boxplot, churn by gender, and correlation heatmap
- `Statistical_Analysis.py`: Computes mean, median, mode, min, max, variance, standard deviation, skewness, kurtosis, IQR, and IQR-based outlier counts into `Reports/Statistical_Analysis_Report.csv`

### 3. MySQL Analytics (`MySQL/`)
- `create db.sql`: Initializes the `credit_card_churn` database and validates table schema
- `Load_CSV_To_MySQL.py`: Loads the cleaned CSV into MySQL using SQLAlchemy and PyMySQL
- `SQL_Data_Analysis.sql`: 19 analytical queries covering churn rate, demographics, card categories, utilization, inactivity, and top customers
- `important SQL Views.sql`: 10 reusable SQL views (`vw_customer_churn_summary`, `vw_kpi_summary`, `vw_income_analysis`, etc.)

---

## 📊 Power BI Dashboards

The Power BI workbook includes **three interactive dashboard pages**:

### 1️⃣ Executive Dashboard
![Executive Dashboard](Power%20BI/Dashboards/Executive%20Dashboard.png)

- KPI cards: **10.127K** Total Customers, **8.50K** Existing Customers, **1.627K** Attrited Customers, **16.07%** Churn Rate, **4.40K** Avg Transaction Amount, **8.63K** Avg Credit Limit
- Overall churn distribution donut chart
- Churn breakdown by Gender, Card Category, and Income Category with interactive slicers

### 2️⃣ Customer Insights
![Customer Insights](Power%20BI/Dashboards/Customer%20Insights.png)

- Customer age distribution and education level churn breakdown
- Average credit limit and average transaction amount across card tiers (Platinum, Gold, Silver, Blue)
- Customer profile summary table by income category (Credit Limit, Transaction Amount, Transaction Count)

### 3️⃣ Business Insights
![Business Insights](Power%20BI/Dashboards/Business%20Insights.png)

- Churn distribution by Marital Status and customer contact/inactivity metrics
- Average transaction count by card category (**87** for Platinum down to **64** for Blue)
- Customer churn segmented by credit utilization ratio bands (`0-20%` through `81-100%`)

---

## 🔍 Key Findings

- **16.07% Overall Churn Rate**: Out of **10,127** customers, **1,627** attrited while **8,500** remained active.
- **Engagement & Transaction Behavior**: Customers with lower transaction counts and lower credit utilization (`0–20%` utilization group) represent the largest share of churned accounts.
- **Card Tier Differences**: Blue cardholders form the largest customer base and highest churn volume, whereas Platinum cardholders average the highest transaction counts (**87**) and credit limits (**~30K**).
- **Contact & Inactivity Signals**: Churned customers cluster around **2–4** months of inactivity / elevated support contacts (`Contacts_Count_12_mon`), providing an early warning window.

---

## 💡 Business Recommendations

1. **Early Inactivity Intervention**: Trigger automated retention offers (fee waivers, bonus points, or personalized outreach) as soon as a customer hits 2 consecutive inactive months.
2. **Low-Utilization Activation**: Target the `0–20%` utilization segment with category-specific cashback and recurring bill-pay incentives to build card stickiness.
3. **Blue-Tier Retention Programs**: Focus retention campaigns on Blue cardholders and `< $40K` income segments where churn volume is highest.
4. **Proactive Service Follow-up**: Flag accounts with 3+ service contacts over 12 months for priority issue resolution before attrition occurs.

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/Hariom9951/Credit-Card-Customer-Churn-Analytics.git
cd Credit-Card-Customer-Churn-Analytics
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Python Pipeline
```bash
python Scripts/Data_Cleaning_Python_Code/BankChurners.py
python Scripts/Exploratory_Data_Analysis/EDA.PY
python Scripts/Exploratory_Data_Analysis/Statistical_Analysis.py
python Scripts/Exploratory_Data_Analysis/EDA_Visualizations.py
```

### 4. Load Data into MySQL (Optional)
Set your database credentials via environment variables and run the loader:
```bash
# PowerShell
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="your_password"
python MySQL/Load_CSV_To_MySQL.py
```
Then execute `MySQL/SQL_Data_Analysis.sql` and `MySQL/important SQL Views.sql` in MySQL.

### 5. Explore Power BI Report
Open `Power BI/Credit Card Customer Churn Analysis (Banking).pbix` in **Microsoft Power BI Desktop**.

---

## 📁 Project Structure

```text
Credit-Card-Customer-Churn-Analytics/
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── Data/
│   ├── Cleaned Data/
│   │   └── BankChurners_Cleaned.csv
│   └── Raw Data/
│       └── BankChurners.csv
├── MySQL/
│   ├── Load_CSV_To_MySQL.py
│   ├── SQL_Data_Analysis.sql
│   ├── create db.sql
│   └── important SQL Views.sql
├── Power BI/
│   ├── Credit Card Customer Churn Analysis (Banking).pbix
│   └── Dashboards/
│       ├── Business Insights.png
│       ├── Customer Insights.png
│       └── Executive Dashboard.png
├── Reports/
│   ├── EDA_Report.txt
│   └── Statistical_Analysis_Report.csv
├── Scripts/
│   ├── Data_Cleaning_Python_Code/
│   │   └── BankChurners.py
│   └── Exploratory_Data_Analysis/
│       ├── EDA.PY
│       ├── EDA_Visualizations.py
│       └── Statistical_Analysis.py
└── Visualizations/
    ├── age_distribution.png
    ├── boxplot_credit_limit.png
    ├── card_category.png
    ├── churn_by_gender.png
    ├── churn_distribution.png
    ├── correlation_heatmap.png
    ├── credit_limit_distribution.png
    ├── gender_distribution.png
    ├── income_category.png
    └── transaction_amount_distribution.png
```

---

## 👨‍💻 Author

**Hariom Yadav**  
GitHub: [@Hariom9951](https://github.com/Hariom9951)

---

⭐ *If you found this analytics project helpful, feel free to star the repository!*
