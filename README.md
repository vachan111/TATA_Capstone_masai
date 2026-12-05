# TATA_Capstone_masai
TATA Capstone Project

# TATA Capstone Project

## Part A — Data Preparation and SQL Analysis

### 1. Project Setup and Data Generation

- Set up the project environment using Python and a virtual environment.
- Generated the raw datasets required for the project.
- Preserved the original raw CSV files without modification.

### 2. Raw Data Audit

Audited the raw datasets to identify missing values, duplicate records, inconsistent categories, invalid values and data type issues.

| Dataset | Original rows | Key audit findings |
|---|---:|---|
| Subscribers | 2,415 | 15 duplicate rows, 99 blank ages, 6 invalid ages, 116 blank payment modes |
| Recharges | 13,055 | 60 duplicate rows, 366 invalid recharge amounts, 6 status spellings, 10 unmatched subscriber IDs |
| Plans | 6 | Audited for data quality |

### 3. Subscriber Data Cleaning

Cleaned the subscriber dataset using Python and Pandas.

- Removed 15 duplicate rows, retaining 2,400 unique subscriber records.
- Standardised city names, including Bangalore to Bengaluru, Bombay to Mumbai and Madras to Chennai.
- Standardised auto-renew values into Yes and No.
- Replaced invalid ages outside the 10–100 range with missing values.
- Handled missing age and payment-mode values.
- Saved the cleaned dataset as `data/processed/subscribers_clean.csv`.

**Final subscriber statistics:**

| Metric | Result |
|---|---:|
| Clean subscriber records | 2,400 |
| Missing ages | 104 |
| Missing payment modes | 114 |
| Churned subscribers | 514 |
| Churn percentage | 21.42% |

### 4. Recharge Data Cleaning

Cleaned the recharge dataset using Python and Pandas.

- Removed 60 duplicate rows.
- Removed 10 records belonging to unknown subscribers.
- Corrected 364 invalid recharge amounts using the subscriber's monthly recharge amount.
- Standardised recharge status values.
- Converted recharge dates into date format.
- Saved the cleaned recharge dataset in `data/clean/recharges.csv`.

**Final recharge statistics:**

| Metric | Result |
|---|---:|
| Clean recharge records | 12,985 |
| Invalid amounts corrected | 364 |
| Missing recharge amounts remaining | 0 |
| Successful recharges | 11,442 |
| Failed recharges | 1,422 |
| Pending recharges | 121 |
| Total successful recharge amount | INR 6,457,573 |

The cleaned subscriber and plans tables were also stored in `data/clean/`.

### 5. Database Storage and SQL Analysis

Stored the three cleaned datasets in a SQLite database named `data/tataplay.db`.

Tables created:
- `subscribers`
- `recharges`
- `plans`

Created and executed four SQL queries using Python and SQLite.

**Q1: Revenue by Plan**

Calculated total revenue, average recharge amount and unique subscribers for each plan using INNER JOIN and aggregation.

**Q2: Subscribers Who Never Successfully Recharged**

Used LEFT JOIN to identify subscribers without successful recharge records.

- Subscribers identified: 76
- Subscribers with zero tenure: 68

**Q3: Ranking Within Each City**

Used SQL window functions:
- `RANK()`
- `DENSE_RANK()`
- `ROW_NUMBER()`

Compared ranking results and identified top spenders within each city.

**Q4: Running Total**

Used the `SUM() OVER()` window function to calculate the running successful recharge total for subscriber `TP00010`.

- Successful recharge records: 5
- Final running total: INR 2,490

Verified the Q1 SQL results independently using Pandas GroupBy.

---

## Part B — Churn Prediction You Can Trust

### Task 1: Problem Framing

| Framing question | Answer |
|---|---|
| What decision will the prediction drive? | Identify subscribers likely to churn in April 2026 so the retention desk can contact them before they cancel. |
| Who acts on the prediction, and what will they do differently? | The retention desk will prioritise high-risk subscribers for proactive calls and targeted retention offers. |
| What is the exact target column? | `churned` |
| Is the target a number, a category, or absent? | It is a category (binary classification): Yes or No. |
| What does a wrong prediction cost? | Missing a subscriber who leaves costs INR 1,200 in lost revenue. Offering a retention deal to someone who would have stayed costs INR 300. |

### Class Balance

The cleaned subscriber dataset contains 2,400 subscribers.

| Class | Subscribers | Percentage |
|---|---:|---:|
| Churned | 514 | 21.42% |
| Not churned | 1,886 | 78.58% |
| **Total** | **2,400** | **100%** |

The target variable is imbalanced because churned subscribers represent 21.42% of the dataset. Therefore, model evaluation should consider precision, recall and F1-score rather than relying only on accuracy.

*Further Part B tasks will be documented here as they are completed.*
