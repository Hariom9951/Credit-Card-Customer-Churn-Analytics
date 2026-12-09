import os
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

# =====================================================
# DATABASE CONFIGURATION
# =====================================================

username = os.getenv("MYSQL_USER", "root")
password = os.getenv("MYSQL_PASSWORD", "your_mysql_password")  # Set MYSQL_PASSWORD env var or replace
host = os.getenv("MYSQL_HOST", "localhost")
port = int(os.getenv("MYSQL_PORT", "3306"))
database = os.getenv("MYSQL_DATABASE", "credit_card_churn")

# =====================================================
# CONNECT TO MYSQL
# =====================================================

engine = create_engine(
    f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}"
)

# =====================================================
# LOAD CSV FILE
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[1]
file_path = BASE_DIR / "Data" / "Cleaned Data" / "BankChurners_Cleaned.csv"

df = pd.read_csv(file_path)

print("CSV Loaded Successfully")
print(df.shape)

# =====================================================
# STORE DATA INTO MYSQL
# =====================================================

df.to_sql(
    name="bankchurners",
    con=engine,
    if_exists="append",      # Use "replace" if you want to recreate the table
    index=False
)

print("\nData Imported Successfully!")
print(f"Total Rows Imported: {len(df)}")



# python Load_CSV_To_MySQL.py