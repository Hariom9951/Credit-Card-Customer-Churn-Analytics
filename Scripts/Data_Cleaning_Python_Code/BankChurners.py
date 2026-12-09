from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]

# Load Dataset
file_path = BASE_DIR / "Data" / "Raw Data" / "BankChurners.csv"
df = pd.read_csv(file_path)

print("=" * 60)
print("DATA CLEANING REPORT")
print("=" * 60)

# Original Shape
print("\nOriginal Shape:", df.shape)

# Missing Values
print("\nMissing Values:")
print(df.isnull().sum())

# Duplicate Rows
duplicates = df.duplicated().sum()
print("\nDuplicate Rows:", duplicates)

# Drop unnecessary Naive Bayes columns
drop_cols = [
    "Naive_Bayes_Classifier_Attrition_Flag_Card_Category_Contacts_Count_12_mon_Dependent_count_Education_Level_Months_Inactive_12_mon_1",
    "Naive_Bayes_Classifier_Attrition_Flag_Card_Category_Contacts_Count_12_mon_Dependent_count_Education_Level_Months_Inactive_12_mon_2"
]

df.drop(columns=drop_cols, inplace=True)

print("\nNew Shape:", df.shape)

# Save Cleaned Dataset
output_path = BASE_DIR / "Data" / "Cleaned Data" / "BankChurners_Cleaned.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output_path, index=False)

print("\n Cleaned dataset saved successfully!")
print(output_path)

# py BankChurners.py
