import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "raw"
subscribers = pd.read_csv(DATA_PATH / "subscribers.csv")

print(subscribers)
print(subscribers.shape)

import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "raw"

# Load subscribers data
subscribers = pd.read_csv(DATA_PATH / "subscribers.csv")

# Display table shape
print("Subscribers table shape:")
print(subscribers.shape)

# Display number of rows
print("Total rows:", subscribers.shape[0])

# Display number of columns
print("Total columns:", subscribers.shape[1])

# Display data types of all columns
print("\nSubscribers column data types:")
print(subscribers.dtypes)

# Check missing values in each column

print("\nMissing values in subscribers table:")

print(subscribers.isnull().sum())

# Calculate missing value percentage

missing_count = subscribers.isnull().sum()

missing_percentage = (
    missing_count / len(subscribers)
) * 100

print("\nMissing value percentage:")

print(missing_percentage.round(2))

# Create missing value report

missing_report = pd.DataFrame({
    "Missing Count": missing_count,
    "Missing Percentage": missing_percentage.round(2)
})

print("\nComplete Missing Value Report:")
print(missing_report)

# Check exact duplicate rows

duplicate_count = subscribers.duplicated().sum()

print("\nExact duplicate rows in subscribers:")
print(duplicate_count)
# Count distinct subscriber IDs

unique_subscribers = subscribers["subscriber_id"].nunique()

print("\nDistinct subscriber IDs:")
print(unique_subscribers)
# Check age values outside 10 to 100

invalid_age = subscribers[
    (subscribers["age"] < 10) |
    (subscribers["age"] > 100)
]

print("\nAge values outside 10-100:")
print(len(invalid_age))

# Count blank payment modes

blank_payment = subscribers["payment_mode"].isnull().sum()

print("\nBlank payment modes:")
print(blank_payment)

# Count distinct raw auto_renew spellings

unique_auto_renew = subscribers["auto_renew"].nunique()

print("\nDistinct raw auto_renew spellings:")
print(unique_auto_renew)

# Count blank next cycle recharge values

blank_next_cycle = subscribers["next_cycle_recharge_inr"].isnull().sum()

print("\nBlank next cycle recharge values:")
print(blank_next_cycle)
# Count distinct raw city spellings

unique_cities = subscribers["city"].nunique()

print("\nDistinct raw city spellings:")
print(unique_cities)
subscribers = pd.read_csv(DATA_PATH / "subscribers.csv")
# Load recharges data

recharges = pd.read_csv(DATA_PATH / "recharges.csv")
# Display recharge table shape

print("\nRECHARGES TABLE SHAPE:")
print(recharges.shape)

print("Total rows:", recharges.shape[0])
print("Total columns:", recharges.shape[1])
# Display recharge column data types

print("\nRECHARGES DATA TYPES:")
print(recharges.dtypes)
# Missing value count

recharge_missing_count = recharges.isnull().sum()

print("\nRECHARGES MISSING VALUES:")
print(recharge_missing_count)


# Missing value percentage

recharge_missing_percentage = (
    recharge_missing_count / len(recharges)
) * 100

print("\nRECHARGES MISSING VALUE PERCENTAGE:")
print(recharge_missing_percentage.round(2))


# Combined report

recharge_missing_report = pd.DataFrame({
    "Missing Count": recharge_missing_count,
    "Missing Percentage": recharge_missing_percentage.round(2)
})

print("\nCOMPLETE RECHARGES MISSING VALUE REPORT:")
print(recharge_missing_report)
# Check exact duplicate rows in recharges

recharge_duplicates = recharges.duplicated().sum()

print("\nExact duplicate rows in recharges:")
print(recharge_duplicates)
# Count distinct recharge IDs

unique_recharges = recharges["recharge_id"].nunique()

print("\nDistinct recharge IDs:")
print(unique_recharges)
# Identify amount values that are not plain numbers

amount_text = recharges["amount_inr"].astype(str).str.strip()

plain_number = amount_text.str.fullmatch(
    r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)"
)

invalid_amounts = (~plain_number).sum()

print("\nAmount values that are not plain numbers:")
print(invalid_amounts)
# Count distinct raw status spellings

unique_status = recharges["status"].nunique()

print("\nDistinct raw status spellings:")
print(unique_status)
# Find subscriber IDs that do not exist in subscribers

subscriber_ids = set(subscribers["subscriber_id"])

recharge_subscriber_ids = recharges["subscriber_id"]

unmatched = ~recharge_subscriber_ids.isin(subscriber_ids)

print("\nRecharge rows with subscriber IDs not found:")
print(unmatched.sum())
