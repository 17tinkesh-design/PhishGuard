import pandas as pd
from urllib.parse import urlsplit
import os

# File paths
input_path = "dataset/PhiUSIIL_Phishing_URL_Dataset.csv"
output_path = "dataset/cleaned_urls.csv"

print("========== DATA PREPROCESSING ==========")

# 1. Check dataset
if not os.path.exists(input_path):
    raise FileNotFoundError("Original dataset not found!")

# 2. Load only required columns
df = pd.read_csv(input_path, usecols=["URL", "label"])

print("\nOriginal Records:", len(df))
original_count = len(df)

# 3. Remove missing values
df = df.dropna(subset=["URL", "label"]).copy()

# 4. Clean URL whitespace
df["URL"] = df["URL"].astype(str).str.strip()

# 5. Remove empty URLs
df = df[df["URL"] != ""].copy()

# 6. Convert labels to numeric values
df["label"] = pd.to_numeric(df["label"], errors="coerce")
df = df.dropna(subset=["label"]).copy()

# 7. Keep only valid original labels
df = df[df["label"].isin([0, 1])].copy()
df["label"] = df["label"].astype(int)

# 8. Validate URL structure
def is_valid_url(url):
    try:
        parsed = urlsplit(url)

        return (
            parsed.scheme.lower() in ["http", "https"]
            and parsed.hostname is not None
            and not any(char.isspace() for char in url)
        )

    except ValueError:
        return False


df = df[df["URL"].apply(is_valid_url)].copy()

# 9. Remove URLs with conflicting labels
conflicting_urls = (
    df.groupby("URL")["label"].nunique()
)

conflicting_urls = conflicting_urls[
    conflicting_urls > 1
].index

df = df[~df["URL"].isin(conflicting_urls)].copy()

# 10. Remove duplicate URLs
df = df.drop_duplicates(subset=["URL"], keep="first")

# 11. Normalize labels
# Original: 0 = Phishing, 1 = Legitimate
# New:      0 = Legitimate, 1 = Phishing

df["label"] = df["label"].map({
    0: 1,
    1: 0
})

# 12. Reset index
df = df.reset_index(drop=True)

# 13. Save cleaned dataset
df.to_csv(output_path, index=False)

# 14. Display final results
print("\n========== CLEANING RESULTS ==========")

print("Final Records:", len(df))
print("Removed Records:", original_count - len(df))

print("\n========== FINAL LABEL DISTRIBUTION ==========")

print(
    df["label"].value_counts()
    .rename(index={
        0: "Legitimate",
        1: "Phishing"
    })
)

print("\n========== FINAL DATASET CHECK ==========")

print("Missing Values:")
print(df.isnull().sum())

print("\nDuplicate URLs:", df["URL"].duplicated().sum())

print("\nFinal Dataset Shape:", df.shape)

print("\nCleaned Dataset Saved Successfully!")
print("Location:", output_path)
