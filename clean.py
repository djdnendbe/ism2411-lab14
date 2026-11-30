clean.py
# Self-assessment 1: Flagging dates that become NaT is the most ambiguous choice because some are valid dates in alternate formats while others are invalid text. I would want the source-system rules and a way to verify the original dates before deciding which records to repair or drop.
# Self-assessment 2: The comments explain why rows without order IDs or original dates are dropped, why missing quantities are filled, and why date values that fail parsing are kept flagged for review. They also explain why exact duplicates and the known 9,999 placeholder quantities are removed while negative revenues are kept as returns.
# Self-assessment 3: I did not expect three quantity values of 9,999 to push maximum revenue to $59,994 and the mean far above the median. The negative revenue values appear to represent returns, so they should remain in the data rather than be treated as errors.

import pandas as pd


# Exercise 1:
print("Exercise 1: Inspect the raw data")
df = pd.read_csv("data/messy_sales.csv")
df.info()
print("\nMissing values by column:")
print(df.isnull().sum())

# Initial data-quality findings from the 4,800-row file:
# - Order ID is missing in 31 rows (0.65%) and Order Date in 25 (0.52%).
#   These fields identify and date a transaction, so rows missing either are dropped below.
# - Region is missing in 111 rows (2.31%) and Customer ID in 362 (7.54%).
#   These fields are useful but cannot be safely guessed, so their missing values stay blank.
# - Quantity Sold is missing in 94 rows (1.96%), making the column float64 on import.
#   Unit Price is text because it includes currency symbols and commas.
# - Order Date is text with mixed formats and invalid entries; the parser will flag these.
# - The raw file contains 48 exact duplicate rows that could otherwise double-count sales.


# Exercise 2:
print("\nExercise 2: Standardize column names")
df.columns = df.columns.str.lower().str.replace(" ", "_")
print(df.columns.tolist())


# Exercise 3:
print("\nExercise 3: Handle missing values")
shape_before_missing = df.shape
# Without an order ID or original order date, a transaction cannot be reliably identified
# or placed in time, so drop rows that are missing either essential field.
df = df.dropna(subset=["order_id", "order_date"]).copy()
print("Shape before dropping essential fields:", shape_before_missing)
print("Shape after dropping essential fields:", df.shape)

# Quantity Sold is the only numeric column with missing values. Filling with its mean
# keeps those transactions, but assumes their quantities are similar to observed orders.
for column in df.select_dtypes(include="number").columns:
    if df[column].isnull().any():
        mean_value = df[column].mean()
        missing_count = df[column].isnull().sum()
        df[column] = df[column].fillna(mean_value)
        print(f"Filled {missing_count} missing values in {column} with its mean ({mean_value:.2f}).")

print("\nMissing values in targeted fields after cleaning:")
print(df[["order_id", "order_date", "quantity_sold"]].isnull().sum())


# Exercise 4:
print("\nExercise 4: Fix data types")
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
nat_date_count = df["order_date"].isna().sum()
print("Dates that became NaT:", nat_date_count)
# Keep these rows flagged rather than dropping them silently: some source values are
# valid dates in alternate formats, while others are junk. They need source verification.

# Remove currency symbols and thousands separators before converting prices to numbers.
# The minus sign is preserved because negative prices represent customer returns.
df["unit_price"] = (
    df["unit_price"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)
df["quantity_sold"] = df["quantity_sold"].astype(int)
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print("\nData types after conversion:")
print(df.dtypes)


# Exercise 5:
print("\nExercise 5: Check duplicates")
shape_before_duplicates = df.shape
duplicate_count = df.duplicated().sum()
print("Duplicate rows:", duplicate_count)
df = df.drop_duplicates().copy()
print("Shape before removing duplicates:", shape_before_duplicates)
print("Shape after removing duplicates:", df.shape)


# Exercise 6:
print("\nExercise 6: Describe the cleaned data")
print(df.describe())
# The maximum quantity of 9,999 creates a maximum revenue of $59,994; the data notes
# identify 9,999 as a placeholder, so these three rows are clearly not real orders.
# Negative revenue (minimum -$3,268) can represent returns, so keep those rows.
# Mean revenue ($440.97) is much higher than median revenue ($145.49), likely because
# expensive or bulk orders make the distribution right-skewed; investigate, do not drop.
placeholder_count = (df["quantity_sold"] == 9999).sum()
shape_before_placeholder = df.shape
df = df[df["quantity_sold"] != 9999].copy()
print(f"Removed {placeholder_count} rows with the known 9,999 placeholder quantity.")
print("Shape before removing placeholder rows:", shape_before_placeholder)
print("Shape after removing placeholder rows:", df.shape)


# Exercise 7:
print("\nExercise 7: Save and reload the cleaned data")
df.to_csv("data/clean_sales.csv", index=False)
print("Saved data/clean_sales.csv")

print("\nReload without parse_dates:")
reloaded_text_dates = pd.read_csv("data/clean_sales.csv")
reloaded_text_dates.info()

print("\nReload with parse_dates:")
reloaded_dates = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
reloaded_dates.info()