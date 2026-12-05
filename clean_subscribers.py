
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# STEP 1: LOAD ORIGINAL SUBSCRIBERS DATA
# --------------------------------------------------

DATA_PATH = Path(__file__).parent / "data" / "raw"

subscribers = pd.read_csv(DATA_PATH / "subscribers.csv")

print("Original shape:")
print(subscribers.shape)


# --------------------------------------------------
# STEP 2: REMOVE EXACT DUPLICATE ROWS
# --------------------------------------------------

subscribers = subscribers.drop_duplicates()

print("\nShape after removing duplicates:")
print(subscribers.shape)


# --------------------------------------------------
# STEP 3: STANDARDISE CITY NAMES
# --------------------------------------------------

# Remove extra spaces and convert to lowercase
subscribers["city"] = (
    subscribers["city"].str.strip().str.lower()
)

# Map alternative city names to standard names
city_mapping = {
    "bangalore": "bengaluru",
    "bombay": "mumbai",
    "madras": "chennai",
    "calcutta": "kolkata",
    "new delhi": "delhi",
    "hyd": "hyderabad"
}

subscribers["city"] = subscribers["city"].replace(city_mapping)

# Capitalise city names consistently
subscribers["city"] = subscribers["city"].str.title()

print("\nFinal city counts:")
print(subscribers["city"].value_counts())


# --------------------------------------------------
# STEP 4: STANDARDISE AUTO_RENEW
# --------------------------------------------------

subscribers["auto_renew"] = (
    subscribers["auto_renew"].str.strip().str.lower()
)

auto_renew_mapping = {
    "yes": "Yes",
    "y": "Yes",
    "true": "Yes",
    "1": "Yes",
    "no": "No",
    "n": "No",
    "false": "No",
    "0": "No"
}

subscribers["auto_renew"] = (
    subscribers["auto_renew"].map(auto_renew_mapping)
)

print("\nAuto-renew counts:")
print(subscribers["auto_renew"].value_counts())


# --------------------------------------------------
# STEP 5: CLEAN INVALID AGE VALUES
# --------------------------------------------------

# Replace ages below 10 or above 100 with missing values
subscribers.loc[
    (subscribers["age"] < 10) | (subscribers["age"] > 100),
    "age"
] = pd.NA

print("\nMissing ages after cleaning:")
print(subscribers["age"].isna().sum())


# --------------------------------------------------
# STEP 6: CHECK MISSING PAYMENT MODES
# --------------------------------------------------

print("\nMissing payment modes:")
print(subscribers["payment_mode"].isna().sum())


# --------------------------------------------------
# STEP 7: CHECK CHURN
# --------------------------------------------------

print("\nChurned subscribers:")
print(subscribers["churned"].sum())

print("\nChurn percentage:")
print(round(subscribers["churned"].mean() * 100, 2), "%")


# --------------------------------------------------
# STEP 8: SAVE CLEANED DATA
# --------------------------------------------------

OUTPUT_PATH = Path(__file__).parent / "data" / "processed"

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

subscribers.to_csv(
    OUTPUT_PATH / "subscribers_clean.csv",
    index=False
)

print("\nCleaned subscribers data saved successfully!")
print("Final shape:", subscribers.shape)
