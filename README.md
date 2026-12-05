# TATA_Capstone_masai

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

### Task 2: Modelling Table, Data Splitting and Leakage Detection

Created a modelling table using cleaned subscriber and recharge datasets, with a prediction cutoff date of 31 March 2026.

**Recharge features created:**

- `n_success_6m`: Number of successful recharges in the previous six months.
- `n_failed_6m`: Number of failed recharges in the previous six months.
- `recency_days`: Number of days since the subscriber's most recent successful recharge.

Subscribers without recharge records were assigned zero for both recharge counts. Subscribers without a successful recharge retained missing recency values.

The final modelling table contained 2,400 rows and 20 columns.

**Selected prediction features:**

- 12 numeric features, including tenure, age, recharge amounts, viewing hours, support calls and recharge behaviour.
- 4 categorical features: city, plan ID, payment mode and auto-renew status.

**Train, validation and test split**

Used stratified splitting with `random_state=42`.

| Dataset | Rows | Churned subscribers |
|---|---:|---:|
| Training | 1,440 | 308 |
| Validation | 480 | 103 |
| Test | 480 | 103 |
| **Total** | **2,400** | **514** |

The training dataset is used to fit models, the validation dataset is used for model selection and tuning, and the test dataset is reserved for final evaluation.

**Data Leakage Experiment**

Identified two columns that contain information unavailable or inappropriate at prediction time:

- `closure_request_logged`
- `next_cycle_recharge_inr`

Compared Random Forest performance with and without these leakage columns.

| Experiment | Validation Accuracy | Churn F1 |
|---|---:|---:|
| With leakage columns | 0.983 | 0.961 |
| Without leakage columns | 0.823 | 0.514 |

The extremely high performance with leakage is misleading because these columns contain information associated with the churn outcome that should not be available to the model at prediction time. Therefore, both columns were excluded from the normal prediction features to ensure realistic model evaluation.

### Task 3: Preprocessing Without Data Leakage

Created a preprocessing pipeline using Scikit-learn's `ColumnTransformer` and `Pipeline`.

**Numeric preprocessing:**
- Missing values were replaced using median imputation.
- Numeric features were standardised using `StandardScaler`.

**Categorical preprocessing:**
- Missing values were replaced using the most frequent category.
- Categorical features were transformed using `OneHotEncoder(handle_unknown="ignore")`.

The preprocessing pipeline was fitted only on training data. The same fitted transformations were then applied to validation and test datasets.

**Preprocessing results:**

| Dataset | Transformed shape |
|---|---|
| Training | 1,440 × 31 |
| Validation | 480 × 31 |
| Test | 480 × 31 |

**Learned training statistics:**

| Metric | Result |
|---|---:|
| Total transformed features | 31 |
| Training median age | 38.0 |
| Training mean tenure | 22.65 |
| Missing values after transformation | 0 |

The preprocessing pipeline successfully transformed all three datasets without missing values. Fitting preprocessing only on training data prevents information leakage from validation and test datasets.

The fitted preprocessor was saved as `outputs/preprocessor.joblib`.

### Task 4: Baseline Models and Overfitting

Evaluated multiple classification models using the training and validation datasets.

**Model comparison**

| Model | Validation Accuracy | Precision | Recall | Churn F1 |
|---|---:|---:|---:|---:|
| Majority baseline | 0.785 | — | — | 0.000 |
| Logistic Regression | 0.833 | 0.646 | 0.495 | 0.560 |
| Decision Tree | 0.750 | 0.429 | 0.495 | 0.459 |
| Random Forest | 0.823 | 0.625 | 0.437 | 0.514 |

The majority-class baseline predicted every subscriber as non-churn. Although it achieved 78.5% accuracy, its churn F1-score was zero because it failed to identify churners.

Logistic Regression achieved the highest validation churn F1-score of 0.560 among the initial models.

**Decision Tree Overfitting Experiment**

Evaluated Decision Trees with maximum depths ranging from 1 to 10.

| Maximum Depth | Training Accuracy | Validation Churn F1 |
|---:|---:|---:|
| 1 | 0.815 | 0.434 |
| 2 | 0.832 | 0.413 |
| 3 | 0.839 | 0.408 |
| 4 | 0.844 | 0.422 |
| 5 | 0.863 | 0.529 |
| 6 | 0.883 | 0.545 |
| 7 | 0.908 | 0.488 |
| 8 | 0.924 | 0.489 |
| 9 | 0.944 | 0.468 |
| 10 | 0.957 | 0.440 |

The best validation churn F1-score was 0.545 at maximum depth 6.

As tree depth increased, training accuracy continued to improve while validation F1 declined after depth 6. This indicates overfitting, where the decision tree learns specific patterns in the training data but generalises less effectively to unseen data.

**Task 4 Conclusion**

Logistic Regression performed best among the initial classification models, while a Decision Tree with maximum depth 6 achieved the best result in the depth experiment. Further cross-validation and hyperparameter tuning will be used to improve model performance.

---

## Part B Progress

| Task | Description | Status |
|---|---|---|
| Task 1 | Problem framing | Completed |
| Task 2 | Modelling table, data split and leakage detection | Completed |
| Task 3 | Preprocessing without data leakage | Completed |
| Task 4 | Baseline models and overfitting | Completed |
| Task 5 | Cross-validation and hyperparameter tuning | Pending |
| Task 6 | Cost-based threshold selection and final test evaluation | Pending |
| Task 7 | Model explanation, persistence and scoring | Pending |
