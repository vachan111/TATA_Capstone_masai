
import pandas as pd
import sqlite3
from pathlib import Path
import re

# --------------------------------------------------
# STEP 1: SET PROJECT PATHS
# --------------------------------------------------

PROJECT_PATH = Path(__file__).parent
DATA_PATH = PROJECT_PATH / "data" / "clean"
DB_PATH = PROJECT_PATH / "data" / "tataplay.db"
SQL_PATH = PROJECT_PATH / "sql" / "queries.sql"


# --------------------------------------------------
# STEP 2: LOAD CLEAN CSV FILES
# --------------------------------------------------

subscribers = pd.read_csv(DATA_PATH / "subscribers.csv")
recharges = pd.read_csv(DATA_PATH / "recharges.csv")
plans = pd.read_csv(DATA_PATH / "plans.csv")

# Ensure recharge amounts are numeric
recharges["amount_inr"] = pd.to_numeric(
    recharges["amount_inr"],
    errors="raise"
)

print("Clean CSV files loaded successfully.")


# --------------------------------------------------
# STEP 3: CREATE DATABASE AND STORE TABLES
# --------------------------------------------------

with sqlite3.connect(DB_PATH) as connection:

    subscribers.to_sql(
        "subscribers",
        connection,
        if_exists="replace",
        index=False
    )

    recharges.to_sql(
        "recharges",
        connection,
        if_exists="replace",
        index=False
    )

    plans.to_sql(
        "plans",
        connection,
        if_exists="replace",
        index=False
    )

    print("\nDatabase created and tables stored.")

    for table in ["subscribers", "recharges", "plans"]:
        result = pd.read_sql_query(
            f"SELECT COUNT(*) AS total_rows FROM {table}",
            connection
        )

        print(
            f"{table}: {result.iloc[0]['total_rows']} rows"
        )


    # --------------------------------------------------
    # STEP 4: READ FOUR SQL QUERIES FROM queries.sql
    # --------------------------------------------------

    if not SQL_PATH.exists():
        raise FileNotFoundError(
            f"SQL file not found: {SQL_PATH}"
        )

    sql_text = SQL_PATH.read_text(encoding="utf-8")

    # Split the file using headings such as:
    # -- Q1: REVENUE BY PLAN
    # -- Q2: SUBSCRIBERS WHO NEVER SUCCESSFULLY RECHARGED
    # -- Q3: RANKING WITHIN EACH CITY
    # -- Q4: RUNNING TOTAL

    query_parts = re.split(
        r"(?m)^\s*--\s*Q[1-4]\s*:.*$",
        sql_text
    )

    # Remove empty sections and whitespace
    queries = [
        query.strip()
        for query in query_parts
        if query.strip()
    ]

    if len(queries) != 4:
        raise ValueError(
            f"Expected 4 SQL queries, but found {len(queries)}. "
            "Check the four Q1, Q2, Q3 and Q4 headings "
            "in Project/sql/queries.sql."
        )

    print("\nFour SQL queries loaded successfully.")


    # --------------------------------------------------
    # STEP 5: RUN Q1 - REVENUE BY PLAN
    # --------------------------------------------------

    q1 = pd.read_sql_query(queries[0], connection)

    print("\n========== Q1: REVENUE BY PLAN ==========")
    print(q1.to_string(index=False))


    # --------------------------------------------------
    # STEP 6: RUN Q2 - NEVER SUCCESSFULLY RECHARGED
    # --------------------------------------------------

    q2 = pd.read_sql_query(queries[1], connection)

    print(
        "\n========== Q2: NEVER SUCCESSFULLY RECHARGED =========="
    )

    print(q2.to_string(index=False))

    print(
        "\nTotal subscribers who never successfully recharged:"
    )
    print(len(q2))

    print("\nAmong them, subscribers with zero tenure:")
    print((q2["tenure_months"] == 0).sum())


    # --------------------------------------------------
    # STEP 7: RUN Q3 - RANKING WITHIN EACH CITY
    # --------------------------------------------------

    q3 = pd.read_sql_query(queries[2], connection)

    print("\n========== Q3: RANKING WITHIN EACH CITY ==========")

    print("\nSubscribers with RANK = 1 in each city:")

    rank_counts = (
        q3[q3["rank_position"] == 1]
        .groupby("city")["subscriber_id"]
        .count()
        .sort_index()
    )

    print(rank_counts)

    print("\nROW_NUMBER = 1 in each city:")

    row_number_counts = (
        q3[q3["row_number_position"] == 1]
        .groupby("city")["subscriber_id"]
        .count()
        .sort_index()
    )

    print(row_number_counts)

    print("\nFirst four Kolkata subscribers:")

    kolkata_top_four = (
        q3[q3["city"] == "Kolkata"]
        .head(4)
    )

    print(kolkata_top_four.to_string(index=False))


    # --------------------------------------------------
    # STEP 8: RUN Q4 - RUNNING TOTAL
    # --------------------------------------------------

    q4 = pd.read_sql_query(queries[3], connection)

    print("\n========== Q4: RUNNING TOTAL ==========")
    print(q4.to_string(index=False))

    print("\nNumber of successful recharges for TP00010:")
    print(len(q4))

    if not q4.empty:
        print("\nFinal running total:")
        print(q4["running_total"].iloc[-1])


# --------------------------------------------------
# STEP 9: VERIFY Q1 USING PANDAS GROUPBY
# --------------------------------------------------

successful_recharges = recharges[
    recharges["status"].str.strip().str.lower() == "success"
]

pandas_check = (
    successful_recharges
    .merge(
        subscribers[["subscriber_id", "plan_id"]],
        on="subscriber_id",
        how="inner"
    )
    .merge(
        plans[["plan_id", "plan_name"]],
        on="plan_id",
        how="inner"
    )
    .groupby("plan_name")
    .agg(
        total_revenue=("amount_inr", "sum"),
        average_recharge=("amount_inr", "mean"),
        unique_subscribers=("subscriber_id", "nunique")
    )
)

pandas_check["average_recharge"] = (
    pandas_check["average_recharge"].round(2)
)

print("\n========== PANDAS GROUPBY VERIFICATION ==========")

print("\nPremium plan:")
print(pandas_check.loc["Premium"])


# --------------------------------------------------
# STEP 10: FINISH
# --------------------------------------------------

print("\nAll four SQL queries executed successfully.")
