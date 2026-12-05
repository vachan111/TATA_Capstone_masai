
import pandas as pd
from pathlib import Path
import shutil

# --------------------------------------------------
# STEP 1: SET FILE PATHS
# --------------------------------------------------

PROJECT_PATH = Path(__file__).parent
RAW_PATH = PROJECT_PATH / "data" / "raw"
PROCESSED_PATH = PROJECT_PATH / "data" / "processed"
CLEAN_PATH = PROJECT_PATH / "data" / "clean"

# Create the clean folder if it does not exist
CLEAN_PATH.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# STEP 2: LOAD RECHARGES AND CLEAN SUBSCRIBERS
# --------------------------------------------------

recharges = pd.read_csv(RAW_PATH / "recharges.csv")

subscribers = pd.read_csv(
    PROCESSED_PATH / "subscribers_clean.csv"
)

print("Original recharges shape:")
print(recharges.shape)


# --------------------------------------------------
# STEP 3: REMOVE EXACT DUPLICATE ROWS
# --------------------------------------------------

original_rows = len(recharges)

recharges = recharges.drop_duplicates()

duplicate_rows_removed = original_rows - len(recharges)

print("\nDuplicate rows removed:")
print(duplicate_rows_removed)

print("Rows after removing duplicates:")
print(len(recharges))


# --------------------------------------------------
# STEP 4: REMOVE UNKNOWN SUBSCRIBERS
# --------------------------------------------------

valid_subscriber_ids = set(subscribers["subscriber_id"])

unknown_subscriber = ~recharges["subscriber_id"].isin(
    valid_subscriber_ids
)

unknown_rows_removed = unknown_subscriber.sum()

recharges = recharges.loc[~unknown_subscriber].copy()

print("\nRows with unknown subscribers removed:")
print(unknown_rows_removed)

print("Rows after removing unknown subscribers:")
print(len(recharges))


# --------------------------------------------------
# STEP 5: CONVERT AMOUNT_INR TO NUMBERS
# --------------------------------------------------

# Convert valid numeric amounts.
# Text values such as "INR 498" become missing temporarily.

recharges["amount_inr"] = pd.to_numeric(
    recharges["amount_inr"].astype(str).str.strip(),
    errors="coerce"
)

# Count amounts that could not be converted
amounts_rebuilt = recharges["amount_inr"].isna().sum()

# Create a lookup of subscriber ID and monthly recharge amount
monthly_recharge_lookup = subscribers.set_index(
    "subscriber_id"
)["monthly_recharge_inr"]

# Replace invalid amounts with the subscriber's monthly recharge
recharges["amount_inr"] = recharges["amount_inr"].fillna(
    recharges["subscriber_id"].map(monthly_recharge_lookup)
)

print("\nInvalid amounts rebuilt:")
print(amounts_rebuilt)

print("Remaining missing recharge amounts:")
print(recharges["amount_inr"].isna().sum())


# --------------------------------------------------
# STEP 6: STANDARDISE STATUS
# --------------------------------------------------

recharges["status"] = (
    recharges["status"].str.strip().str.lower()
)

print("\nRecharge status counts:")
print(recharges["status"].value_counts())


# --------------------------------------------------
# STEP 7: CONVERT RECHARGE DATE
# --------------------------------------------------

recharges["recharge_date"] = pd.to_datetime(
    recharges["recharge_date"],
    errors="coerce"
)

invalid_dates = recharges["recharge_date"].isna().sum()

print("\nInvalid recharge dates:")
print(invalid_dates)


# --------------------------------------------------
# STEP 8: CHECK SUCCESSFUL RECHARGE AMOUNT
# --------------------------------------------------

successful_recharges = recharges[
    recharges["status"] == "success"
]

successful_amount = successful_recharges["amount_inr"].sum()

print("\nTotal successful recharge amount:")
print("INR", int(successful_amount))


# --------------------------------------------------
# STEP 9: SAVE ALL THREE CLEAN TABLES
# --------------------------------------------------

# Save cleaned recharges
recharges.to_csv(
    CLEAN_PATH / "recharges.csv",
    index=False
)

# Copy cleaned subscribers into the clean folder
shutil.copy2(
    PROCESSED_PATH / "subscribers_clean.csv",
    CLEAN_PATH / "subscribers.csv"
)

# Copy plans unchanged from raw to clean
shutil.copy2(
    RAW_PATH / "plans.csv",
    CLEAN_PATH / "plans.csv"
)

print("\nAll three clean tables saved successfully!")

print("\nFinal recharges shape:")
print(recharges.shape)

print("\nSaved files:")
print(CLEAN_PATH / "subscribers.csv")
print(CLEAN_PATH / "recharges.csv")
print(CLEAN_PATH / "plans.csv")
