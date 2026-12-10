import pandas as pd
import os

# Dataset path
dataset_path = "dataset/PhiUSIIL_Phishing_URL_Dataset.csv"

# Check whether dataset exists
if not os.path.exists(dataset_path):
    print("Dataset file not found!")
    exit()

# Load dataset
df = pd.read_csv(dataset_path)

# Basic information
print("\n========== DATASET INFORMATION ==========")

print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

# Display column names
print("\n========== COLUMN NAMES ==========")
print(df.columns.tolist())

# Check required columns
required_columns = ["URL", "label"]

for column in required_columns:
    if column in df.columns:
        print(f"{column}: Available")
    else:
        print(f"{column}: Missing")

# Display class distribution
print("\n========== LABEL DISTRIBUTION ==========")
print(df["label"].value_counts().sort_index())

# Display class percentages
print("\n========== LABEL PERCENTAGES ==========")
print(df["label"].value_counts(normalize=True) * 100)

# Check missing values
print("\n========== MISSING VALUES ==========")
print(df[["URL", "label"]].isnull().sum())

# Check duplicate URLs
print("\n========== DUPLICATE URLS ==========")
print("Duplicate URLs:", df["URL"].duplicated().sum())

# Display sample records
print("\n========== SAMPLE URLS ==========")
print(df[["URL", "label"]].head(5).to_string(index=False))

print("\nDataset inspection completed!")