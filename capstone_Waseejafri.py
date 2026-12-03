
# ISM 2411 Accounting Capstone
# Author: Wasee Jafri
# Date: 12/3/26

# Import required libraries
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------------------------
# 1. SET UP PROJECT FOLDERS
# --------------------------------------------------

# Find the folder containing this Python file
BASE_DIR = Path(__file__).resolve().parent

# Set the locations of the raw dataset and output folders
DATA_FILE = BASE_DIR / "data" / "capstone_accounting.csv"
CHARTS_DIR = BASE_DIR / "charts"

# Create the charts folder if it does not already exist
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. LOAD THE RAW DATA
# --------------------------------------------------

# Read the original accounting dataset
df = pd.read_csv(DATA_FILE)

print("\nRAW DATA")
print("\nStarting rows and columns:", df.shape)
print(df.head())

print("\nMissing values before cleaning:")
print(df.isnull().sum())

# --------------------------------------------------
# 3. CLEAN THE DATA
# --------------------------------------------------

# Make a copy so the original DataFrame remains unchanged
df = df.copy()

# Convert column names to lowercase and replace spaces
# This makes the column names easier to use in Python
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

# Remove exact duplicate rows
starting_rows = len(df)
df = df.drop_duplicates()
duplicates_removed = starting_rows - len(df)

# Convert invoice dates into datetime format
# Invalid dates become missing values
df["invoice_date"] = pd.to_datetime(
    df["invoice_date"],
    errors="coerce"
)

# Remove dollar signs and commas from the Amount column
# Then convert the amounts into numeric values
df["amount"] = (
    df["amount"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)

df["amount"] = pd.to_numeric(
    df["amount"],
    errors="coerce"
)

# Convert Days To Pay into numeric values
df["days_to_pay"] = pd.to_numeric(
    df["days_to_pay"],
    errors="coerce"
)

# Remove invoices with missing or invalid dates or amounts
rows_before_filter = len(df)

df = df.dropna(
    subset=["invoice_date", "amount"]
)

invalid_rows_removed = rows_before_filter - len(df)

# Replace missing department names with Unknown
missing_departments = df["department"].isna().sum()

df["department"] = df["department"].fillna("Unknown")

# Exclude impossible payment-time placeholders from payment analysis
# Keep the invoice records, but treat invalid payment times as missing
df.loc[
    df["days_to_pay"] > 365,
    "days_to_pay"
] = float("nan")

# --------------------------------------------------
# 4. CLEANING SUMMARY
# --------------------------------------------------

print("\nCLEANING SUMMARY")

print("Exact duplicate rows removed:", duplicates_removed)
print(
    "Rows removed for missing/invalid dates or amounts:",
    invalid_rows_removed
)
print("Rows remaining after cleaning:", len(df))
print("Missing department names labeled Unknown:", missing_departments)

# Save the cleaned dataset
CLEAN_FILE = BASE_DIR / "data" / "clean_data.csv"
df.to_csv(CLEAN_FILE, index=False)

# --------------------------------------------------
# 5. OVERALL SUMMARY
# --------------------------------------------------

total_spending = df["amount"].sum()

cleaned_invoices = len(df)

credit_rows = (df["amount"] < 0).sum()

print("\nOVERALL SUMMARY")

print(f"Total net spending: ${total_spending:,.2f}")
print(f"Number of cleaned invoices: {cleaned_invoices:,}")
print(f"Credit/adjustment rows (negative amounts): {credit_rows:,}")

# --------------------------------------------------
# QUESTION 1: SPENDING BY EXPENSE CATEGORY
# --------------------------------------------------

category_spending = (
    df.groupby("expense_category")["amount"]
    .sum()
    .sort_values(ascending=False)
)

category_percentage = (
    category_spending / total_spending
) * 100

print("\nQUESTION 1: SPENDING BY EXPENSE CATEGORY")
print(category_spending)

largest_category = category_spending.idxmax()
largest_category_amount = category_spending.max()
largest_category_percentage = category_percentage.max()

print(
    f"\nFinding: {largest_category} was the largest category "
    f"at ${largest_category_amount:,.2f}, "
    f"or {largest_category_percentage:.2f}% of net spending."
)

# Create the expense category chart
plt.figure(figsize=(10, 6))

category_spending.sort_values().plot(
    kind="barh"
)

plt.title("Net Spending by Expense Category")
plt.xlabel("Net Spending ($)")
plt.ylabel("Expense Category")
plt.tight_layout()

plt.savefig(
    CHARTS_DIR / "q1_spending_by_category.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# --------------------------------------------------
# QUESTION 2: SPENDING BY DEPARTMENT
# --------------------------------------------------

department_spending = (
    df.groupby("department")["amount"]
    .sum()
    .sort_values(ascending=False)
)

department_percentage = (
    department_spending / total_spending
) * 100

print("\nQUESTION 2: SPENDING BY DEPARTMENT")
print(department_spending)

largest_department = department_spending.idxmax()
largest_department_amount = department_spending.max()
largest_department_percentage = (
    department_percentage.loc[largest_department]
)

print(
    f"\nFinding: {largest_department} had the highest net spending "
    f"at ${largest_department_amount:,.2f}, "
    f"or {largest_department_percentage:.2f}% of net spending."
)

# Create the department spending chart
plt.figure(figsize=(10, 6))

department_spending.sort_values().plot(
    kind="barh"
)

plt.title("Net Spending by Department")
plt.xlabel("Net Spending ($)")
plt.ylabel("Department")
plt.tight_layout()

plt.savefig(
    CHARTS_DIR / "q2_spending_by_department.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# --------------------------------------------------
# QUESTION 3: VENDOR SPENDING CONCENTRATION
# --------------------------------------------------

vendor_spending = (
    df.groupby("vendor")["amount"]
    .sum()
    .sort_values(ascending=False)
)

# Identify the five vendors with the highest spending
top_five_vendors = vendor_spending.head(5)

# Combine all remaining vendors into one group
other_vendors = vendor_spending.iloc[5:].sum()

# Create a new series containing the top five and Others
vendor_chart_data = top_five_vendors.copy()

vendor_chart_data["Other (11 vendors)"] = other_vendors

# Calculate spending percentages
top_five_total = top_five_vendors.sum()

top_five_percentage = (
    top_five_total / total_spending
) * 100

other_percentage = (
    other_vendors / total_spending
) * 100

print("\nQUESTION 3: VENDOR SPENDING CONCENTRATION")
print(vendor_chart_data)

print(
    f"\nFinding: The five largest vendors accounted for "
    f"${top_five_total:,.2f}, or {top_five_percentage:.2f}% "
    f"of net spending."
)

print(
    f"The remaining vendors accounted for "
    f"${other_vendors:,.2f}, or {other_percentage:.2f}% "
    f"of net spending."
)

# Create the vendor spending chart
plt.figure(figsize=(11, 6))

vendor_chart_data.sort_values().plot(
    kind="barh"
)

plt.title("Vendor Spending Concentration")
plt.xlabel("Net Spending ($)")
plt.ylabel("Vendor")
plt.tight_layout()

plt.savefig(
    CHARTS_DIR / "q3_spending_by_vendor.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# --------------------------------------------------
# 6. FINAL OUTPUT
# --------------------------------------------------

print("\nFILES CREATED")

print(f"Cleaned dataset: {CLEAN_FILE}")
print(f"Charts folder: {CHARTS_DIR}")

print("\nCharts saved:")
print("- q1_spending_by_category.png")
print("- q2_spending_by_department.png")
print("- q3_spending_by_vendor.png")
print("\nCapstone complete. Clean data saved to data/clean_data.csv")
