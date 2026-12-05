# TATA Capstone Project – Subscriber Churn Prediction

## 1. Project Overview

This project analyses TATA Play subscriber data to identify customers who are likely to churn. It uses data auditing, data cleaning, SQL analysis, machine learning, customer segmentation, regression modelling, and business cost optimisation.

The objective is to help the retention team identify high-risk subscribers, understand customer behaviour, estimate potential revenue at risk, and prioritise proactive retention calls and offers.

**Project objective:** Predict whether a subscriber will churn in April 2026 using information available as of 31 March 2026.

**Target variable:** `churned`

- `1` = Subscriber churned
- `0` = Subscriber did not churn

**Business context:**

- Cost of missing a subscriber who churns (False Negative): INR 1,200
- Cost of unnecessarily offering a retention incentive (False Positive): INR 300

The model is evaluated using both classification metrics and business cost.

---

# PART A – DATA PREPARATION AND SQL ANALYSIS

## 2. Project Setup and Dataset

The project uses the following raw CSV files:

- `subscribers.csv`
- `recharges.csv`
- `plans.csv`
- `tickets.csv`
- `policy_eval.csv`
- `few_shot_examples.csv`

The original raw datasets were preserved without modification.

## 3. Data Audit

The raw datasets were audited to identify duplicate records, missing values, invalid values, inconsistent categories, and data quality issues.

### Subscribers dataset

| Audit item | Result |
|---|---:|
| Total rows | 2,415 |
| Duplicate rows | 15 |
| Distinct subscriber IDs | 2,400 |
| Blank ages | 99 |
| Ages outside 10–100 | 6 |
| Blank payment modes | 116 |
| Raw city spellings | 22 |
| Auto-renew spellings | 6 |
| Blank next-cycle recharge amounts | 516 |

### Recharges dataset

| Audit item | Result |
|---|---:|
| Total rows | 13,055 |
| Duplicate rows | 60 |
| Distinct recharge IDs | 12,995 |
| Invalid/non-numeric recharge amounts | 366 |
| Status spellings | 6 |
| Recharge records with unmatched subscriber IDs | 10 |

The audit identified data quality issues that needed to be resolved before analysis.

## 4. Data Cleaning

### Subscriber data cleaning

The following operations were performed:

1. Removed 15 duplicate subscriber records.
2. Standardised city names:
   - Bangalore → Bengaluru
   - Bombay → Mumbai
   - Madras → Chennai
   - Calcutta → Kolkata
   - New Delhi → Delhi
   - Hyd → Hyderabad
3. Standardised city names using consistent title case.
4. Standardised `auto_renew` values into Yes and No.
5. Replaced invalid ages outside the 10–100 range with missing values.
6. Preserved missing values in age and payment mode rather than inventing values.

**Final subscriber dataset:**

| Metric | Result |
|---|---:|
| Final subscriber rows | 2,400 |
| Missing ages | 104 |
| Missing payment modes | 114 |
| Auto-renew No | 1,355 |
| Auto-renew Yes | 1,045 |
| Churned subscribers | 514 |
| Churn rate | 21.42% |

The cleaned subscriber data was saved as:

`Project/data/processed/subscribers_clean.csv`

### Recharge data cleaning

The following operations were performed:

1. Removed 60 duplicate recharge records.
2. Removed 10 records with unmatched subscriber IDs.
3. Converted recharge amounts into numeric values.
4. Repaired 364 invalid recharge amounts using the subscriber's monthly recharge amount.
5. Standardised recharge statuses.
6. Checked recharge dates for invalid values.

**Final recharge dataset:**

| Metric | Result |
|---|---:|
| Final recharge rows | 12,985 |
| Repaired recharge amounts | 364 |
| Missing recharge amounts after cleaning | 0 |
| Successful recharges | 11,442 |
| Failed recharges | 1,422 |
| Pending recharges | 121 |
| Invalid dates | 0 |
| Total successful recharge amount | INR 6,457,573 |

The cleaned files were saved in:

`Project/data/clean/`

The original raw CSV files were not modified.

## 5. SQLite Database and SQL Analysis

The cleaned datasets were loaded into a SQLite database:

`Project/data/tataplay.db`

### Database table row counts

| Table | Rows |
|---|---:|
| subscribers | 2,400 |
| recharges | 12,985 |
| plans | 6 |

SQL queries were written in:

`Project/sql/queries.sql`

They were executed using:

`Project/run_queries.py`

### Q1. Revenue by plan

Revenue was calculated by joining subscriber, recharge, and plan information and aggregating successful recharge amounts.

| Plan | Successful recharge revenue (INR) | Average recharge (INR) | Recharge count |
|---|---:|---:|---:|
| Premium | 1,471,199 | 860.35 | 339 |
| Standard | 1,323,622 | 492.60 | 559 |
| Standard HD | 1,283,471 | 645.61 | 407 |
| Premium Plus | 1,262,398 | 1,075.30 | 228 |
| Basic | 782,554 | 326.61 | 493 |
| Basic Lite | 334,329 | 224.83 | 298 |

Premium generated the highest total successful recharge revenue, while Premium Plus had the highest average recharge amount.

### Q2. Subscribers who never successfully recharged

The query identified 76 subscribers who had never completed a successful recharge.

An INNER JOIN was used to connect subscribers with successful recharge records. Subscribers without a successful recharge record were excluded from the joined result.

Of the 76 subscribers identified, 68 had zero tenure.

### Q3. Ranking subscribers by city

The query used SQL window functions:

- `RANK()`
- `DENSE_RANK()`
- `ROW_NUMBER()`

The number of subscribers receiving rank 1 using RANK() in each city was:

| City | Rank 1 count |
|---|---:|
| Bengaluru | 10 |
| Chennai | 10 |
| Delhi | 5 |
| Hyderabad | 5 |
| Kolkata | 2 |
| Mumbai | 6 |
| Pune | 4 |

`ROW_NUMBER()` assigns exactly one first-place row per city when ordered by the selected criteria and a tie-breaking identifier.

`RANK()` and `DENSE_RANK()` preserve ties, which is why multiple subscribers can receive rank 1.

For Kolkata, the first four results included:

| Subscriber ID | Value | RANK | DENSE_RANK | ROW_NUMBER |
|---|---:|---:|---:|---:|
| TP00074 | 6,876 | 1 | 1 | 1 |
| TP00917 | 6,876 | 1 | 1 | 2 |
| TP00143 | 6,582 | 3 | 2 | 3 |
| TP01355 | 6,582 | 3 | 2 | 4 |

### Q4. Running total of successful recharges

For subscriber `TP00010`, the query calculated a running total of successful recharge amounts using a SQL window function.

The subscriber had five successful recharges, with a final running total of INR 2,490.

---

# PART B – MACHINE LEARNING AND CHURN PREDICTION

## 6. Task 1 – Problem Framing

The business objective is to identify subscribers who are likely to churn in April 2026.

The retention team can use the predictions to prioritise proactive calls, customer support, and retention offers.

**Prediction target:** `churned`

This is a binary classification problem:

- Yes / 1: Churned
- No / 0: Not churned

### Class distribution

| Class | Subscribers | Percentage |
|---|---:|---:|
| Churned | 514 | 21.42% |
| Not churned | 1,886 | 78.58% |
| Total | 2,400 | 100% |

The dataset is imbalanced because the majority of subscribers did not churn.

The business costs used for model evaluation are:

- False Negative: INR 1,200
- False Positive: INR 300

Missing a subscriber who is likely to churn is considered more expensive than making an unnecessary retention offer.

## 7. Task 2 – Modelling Table, Data Split and Leakage

A modelling table was created using cleaned subscriber and recharge data.

The prediction cutoff date was 31 March 2026.

### Recharge-based features

The following features were engineered:

- `n_success_6m`: Number of successful recharges in the previous six months.
- `n_failed_6m`: Number of failed recharges in the previous six months.
- `recency_days`: Days since the last successful recharge.

Subscribers without recharge records were assigned zero for successful and failed recharge counts. Recency remained missing when no successful recharge was available.

### Model input features

**Numeric features (12):**

- tenure_months
- age
- add_on_count
- monthly_recharge_inr
- hours_watched_per_week
- hd_hours_per_week
- sports_hours_per_week
- channels_watched
- support_calls_90d
- n_success_6m
- n_failed_6m
- recency_days

**Categorical features (4):**

- city
- plan_id
- payment_mode
- auto_renew

### Train, validation and test split

A stratified split was used to preserve the churn class distribution.

| Dataset | Rows | Churners |
|---|---:|---:|
| Training | 1,440 | 308 |
| Validation | 480 | 103 |
| Test | 480 | 103 |
| Total | 2,400 | 514 |

The split used `random_state=42`.

The test dataset was kept separate from model training and validation-based selection.

### Data leakage investigation

Two columns were identified as leakage risks because they would not be available at prediction time:

- `closure_request_logged`
- `next_cycle_recharge_inr`

A Random Forest model was compared with and without these columns.

| Model features | Accuracy | F1-score |
|---|---:|---:|
| With leakage features | 0.983 | 0.961 |
| Without leakage features | 0.823 | 0.514 |

The unusually high performance with leakage features indicated that the model was using information unavailable at the actual prediction time.

Both leakage columns were therefore excluded from the final modelling features.

## 8. Task 3 – Data Preprocessing

A preprocessing pipeline was built using `ColumnTransformer` and `Pipeline`.

### Numeric preprocessing

- Missing values were filled using median imputation.
- Numeric features were standardised using `StandardScaler`.

### Categorical preprocessing

- Missing values were filled using the most frequent category.
- Categorical features were encoded using `OneHotEncoder(handle_unknown="ignore")`.

The preprocessing steps were fitted using training data only.

The transformed feature matrix contained 31 columns.

Examples of learned preprocessing values:

- Median age: 38.0
- Mean tenure used by the scaler: approximately 22.65 months

The fitted preprocessor was saved as:

`Project/outputs/preprocessor.joblib`

## 9. Task 4 – Baseline Models and Overfitting

The following models were compared using the validation dataset.

### Majority-class baseline

The baseline predicted that every subscriber would stay.

| Metric | Result |
|---|---:|
| Accuracy | 0.785 |
| F1-score | 0.000 |

The baseline achieved reasonable accuracy because most subscribers did not churn, but it failed to identify churners.

### Model comparison

| Model | Training accuracy | Validation accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | — | 0.833 | 0.646 | 0.495 | 0.560 |
| Decision Tree | 1.000 | 0.750 | 0.429 | 0.495 | 0.459 |
| Random Forest | 1.000 | 0.823 | 0.625 | 0.437 | 0.514 |

### Decision Tree depth experiment

The Decision Tree was evaluated at different maximum depths.

| Max depth | Training accuracy | Validation F1 |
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

The training accuracy increased as tree depth increased, while validation F1 peaked at depth 6 and then declined.

This indicates overfitting at greater tree depths.

## 10. Task 5 – Cross-Validation and Hyperparameter Tuning

Stratified 5-fold cross-validation was used for hyperparameter tuning.

The scoring metric was F1-score.

### Logistic Regression

The parameter `C` was tested using:

`[0.01, 0.1, 1, 10, 100]`

Best parameter:

- C = 100

Cross-validation results:

- Mean F1-score: 0.507
- Standard deviation: 0.035

### Random Forest

The following parameters were tested:

- `n_estimators`: 50, 100, 150
- `max_depth`: 3, 4, 5, 6, 8
- `max_features`: 3, 4, 5

This resulted in 45 parameter combinations and 225 cross-validation fits.

Best parameters:

- `n_estimators`: 100
- `max_depth`: 8
- `max_features`: 5
- `random_state`: 42

Cross-validation results:

- Mean F1-score: 0.439
- Standard deviation: 0.061

Logistic Regression achieved a higher mean cross-validation F1-score and lower variation across folds.

The tuned models were then evaluated using validation data and business cost.

## 11. Task 6 – Cost-Based Threshold Selection and Final Test Evaluation

The default classification threshold of 0.50 was not assumed to be optimal.

Instead, thresholds from 0.10 to 0.90 were evaluated using validation probabilities.

The business cost formula was:

**Total cost = (False Negatives × INR 1,200) + (False Positives × INR 300)**

### Best validation thresholds

| Model | Best threshold | Validation cost |
|---|---:|---:|
| Logistic Regression | 0.20 | INR 56,400 |
| Random Forest | 0.30 | INR 53,100 |

Random Forest was selected because it achieved the lowest validation business cost.

### Final test evaluation

The selected thresholds were applied to the test dataset.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Threshold | 0.20 | 0.30 |
| True Negatives (TN) | 275 | 310 |
| False Positives (FP) | 102 | 67 |
| False Negatives (FN) | 17 | 29 |
| True Positives (TP) | 86 | 74 |
| Accuracy | 0.752 | 0.800 |
| Precision | 0.457 | 0.525 |
| Recall | 0.835 | 0.718 |
| F1-score | 0.591 | 0.607 |
| Test business cost | INR 51,000 | INR 54,900 |

### Business strategy comparison

The test dataset contained 103 churners and 377 non-churners.

| Strategy | Business cost |
|---|---:|
| No action | INR 123,600 |
| Offer everyone | INR 113,100 |
| Selected Random Forest | INR 54,900 |

The selected Random Forest model reduced business cost by approximately 55.6% compared with taking no action.

Although Logistic Regression achieved a lower test cost and higher recall, model selection was based on validation cost, not test results.

Random Forest was selected because it achieved the lowest validation cost and met the required test performance criteria:

- Test cost below INR 74,160
- Recall of at least 0.55
- F1-score of at least 0.50

## 12. Task 7 – Model Explainability, Persistence and Final Scoring

### Random Forest feature importance

The five most important features were:

| Rank | Feature | Importance |
|---:|---|---:|
| 1 | support_calls_90d | 0.196122 |
| 2 | recency_days | 0.090646 |
| 3 | tenure_months | 0.081846 |
| 4 | n_success_6m | 0.078591 |
| 5 | hd_hours_per_week | 0.066802 |

**Business interpretation:**

The number of support calls in the previous 90 days was the strongest predictor of churn. Recent recharge behaviour and subscriber tenure were also important. This suggests that customer support activity and recharge engagement can help identify subscribers who may need retention attention.

### Logistic Regression coefficient interpretation

Selected coefficients:

| Feature | Coefficient | Interpretation |
|---|---:|---|
| support_calls_90d | +1.074682 | More support calls are associated with higher churn probability. |
| tenure_months | -0.511159 | Longer subscriber tenure is associated with lower churn probability. |
| auto_renew_Yes | -1.323716 | Auto-renew enabled is associated with lower churn probability. |

Positive coefficients increase the model's log-odds of churn, while negative coefficients decrease them, holding other encoded features constant.

These are model associations and do not establish causation.

### Model persistence

The selected Random Forest pipeline was saved using Joblib:

`Project/outputs/churn_model.joblib`

The pipeline includes preprocessing and the trained classifier.

The saved model was reloaded successfully.

Verification results:

- Probability predictions matched: True
- Class predictions matched: True

### Final test scoring

The reloaded model generated predictions for all 480 test subscribers using a classification threshold of 0.30.

The output file was saved as:

`Project/outputs/test_scores.csv`

The CSV contains:

| Column | Description |
|---|---|
| subscriber_id | Subscriber identifier |
| churn_probability | Predicted probability of churn |
| churned | Predicted class using threshold 0.30 |

Final scoring results:

| Metric | Result |
|---|---:|
| Test subscribers scored | 480 |
| Predicted churners | 141 |
| Predicted non-churners | 339 |

All Task 7 verification checks passed successfully.

---

# PART C – CUSTOMER SEGMENTATION, REGRESSION AND REVENUE AT RISK

## 13. Task 1 – K-Means Customer Segmentation

K-Means clustering was used to group subscribers based on their tenure, viewing behaviour, and monthly recharge amount.

### Features used

Exactly three numeric features were used:

- `tenure_months`
- `hours_watched_per_week`
- `monthly_recharge_inr`

All 2,400 cleaned subscribers were included.

The features were standardised using `StandardScaler` before clustering.

### Choosing the number of clusters

K-Means was evaluated for K values from 2 to 8 using:

- Inertia
- Silhouette score

The model used `n_init=10` and `random_state=42`.

| K | Inertia | Silhouette score |
|---:|---:|---:|
| 2 | 3728.219 | 0.420 |
| 3 | 2812.958 | 0.346 |
| 4 | 2193.933 | 0.340 |
| 5 | 1781.092 | 0.343 |
| 6 | 1502.476 | 0.344 |
| 7 | 1292.830 | 0.364 |
| 8 | 1191.417 | 0.336 |

### Cluster selection

K=2 achieved the highest silhouette score, indicating stronger average separation between two broad groups.

However, the inertia curve showed a useful elbow around K=4. Four clusters provide more actionable customer segments for retention and marketing activities.

Therefore, **K=4 was selected** based on the elbow pattern and business interpretability rather than relying on one metric alone.

The evaluation results were saved in:

`Project/outputs/kmeans_metrics.csv`

## 14. Task 2 – Cluster Profiling, Naming and Assignment

The four clusters were profiled using average tenure, weekly viewing hours, monthly recharge amount, and churn rate.

### Cluster profiles

| Segment ID | Subscribers | Mean tenure (months) | Weekly viewing hours | Monthly recharge (INR) | Churn rate |
|---:|---:|---:|---:|---:|---:|
| 0 | 593 | 23.58 | 7.08 | 301.33 | 22.43% |
| 1 | 543 | 34.16 | 22.24 | 559.73 | 13.44% |
| 2 | 480 | 34.20 | 33.64 | 942.32 | 10.62% |
| 3 | 784 | 6.32 | 14.85 | 513.51 | 32.78% |

### Business segment names and recommended actions

**Segment 0 – Budget Light Viewers**

- Lowest average recharge and viewing activity.
- Suitable for affordable add-on packs and targeted content bundles.

**Segment 1 – Loyal Mainstream**

- Long tenure with moderate viewing and recharge activity.
- Suitable for loyalty benefits, renewal incentives, and relevant content offers.

**Segment 2 – Premium Engaged**

- Highest average recharge and viewing activity.
- Lowest churn rate among the four segments.
- Suitable for premium service, exclusive content, and loyalty protection.

**Segment 3 – At-Risk New Subscribers**

- Lowest average tenure and highest churn rate.
- Should receive priority for onboarding calls, early engagement, and renewal incentives.

### New subscriber assignment

A hypothetical subscriber was tested using:

| Feature | Value |
|---|---:|
| Tenure | 4 months |
| Weekly viewing hours | 15 |
| Monthly recharge | INR 520 |

The new subscriber was standardised using the fitted scaler and assigned to the nearest cluster.

| Segment | Distance |
|---|---:|
| Budget Light Viewers | 1.7083 |
| Loyal Mainstream | 2.0937 |
| Premium Engaged | 3.1170 |
| At-Risk New Subscribers | 0.1529 |

The nearest cluster was Segment 3 – At-Risk New Subscribers.

The `KMeans.predict()` result also assigned the subscriber to Segment 3. Both assignment methods agreed.

### Segment assignment output

The segment labels were saved in:

`Project/outputs/segments.csv`

The file contains 2,400 subscribers.

| Segment | Subscribers |
|---|---:|
| At-Risk New Subscribers | 784 |
| Budget Light Viewers | 593 |
| Loyal Mainstream | 543 |
| Premium Engaged | 480 |

Subscriber IDs were checked for uniqueness, and all subscribers received a segment label.

## 15. Task 3 – Multicollinearity and Spend Prediction

### 15.1 Correlation analysis

Correlation analysis was performed to identify relationships among subscriber viewing features.

The following strong correlations were observed:

| Feature pair | Correlation |
|---|---:|
| hours_watched_per_week and hd_hours_per_week | 0.979 |
| hours_watched_per_week and sports_hours_per_week | 0.947 |
| hours_watched_per_week and channels_watched | 0.938 |
| hd_hours_per_week and sports_hours_per_week | 0.927 |
| hd_hours_per_week and channels_watched | 0.921 |
| sports_hours_per_week and channels_watched | 0.891 |

Five feature pairs had an absolute correlation greater than 0.90.

This indicates substantial multicollinearity among several viewing-related variables. These features contain overlapping information, which can make individual regression coefficients difficult to interpret.

### 15.2 Next-cycle recharge prediction

The objective was to predict `next_cycle_recharge_inr` for subscribers who had not churned.

Only subscribers with `churned = 0` were used for model training and evaluation.

**Dataset:**

| Metric | Result |
|---|---:|
| Non-churned subscribers | 1,886 |
| Training rows | 1,508 |
| Test rows | 378 |

The split used `test_size=0.20` and `random_state=42`.

### Features used

- `monthly_recharge_inr`
- `tenure_months`
- `hours_watched_per_week`
- `hd_hours_per_week`
- `sports_hours_per_week`
- `channels_watched`
- `support_calls_90d`

All models used standardised numeric features.

### Models compared

- Linear Regression
- Ridge Regression
- Lasso Regression

Ridge and Lasso hyperparameters were tuned using 5-fold cross-validation with R² as the scoring metric.

The alpha search values were:

`[0.001, 0.01, 0.1, 0.5, 1, 2, 3, 10, 30, 100]`

### Model performance

| Model | Best alpha | CV R² | Test R² | Test MAE | Test RMSE |
|---|---:|---:|---:|---:|---:|
| Linear Regression | — | 0.9941 | 0.993 | 20.1567 | 24.7015 |
| Ridge | 0.01 | 0.9941 | 0.993 | 20.1564 | 24.7010 |
| Lasso | 0.1 | 0.9941 | 0.993 | 20.1135 | 24.6488 |

All three models achieved very similar performance.

Lasso produced the lowest test MAE and RMSE among the three models.

### Lasso coefficient analysis

The fitted Lasso model produced the following coefficients:

| Feature | Coefficient |
|---|---:|
| monthly_recharge_inr | 269.6000 |
| tenure_months | 0.0000 |
| hours_watched_per_week | -0.0000 |
| hd_hours_per_week | 30.9803 |
| sports_hours_per_week | 23.8672 |
| channels_watched | 0.0000 |
| support_calls_90d | -0.9309 |

Lasso uses L1 regularisation, which can shrink less useful or redundant coefficients exactly to zero.

The coefficients for tenure, total viewing hours, and channels watched were reduced to zero. This demonstrates how Lasso can perform feature selection when predictors contain overlapping information.

### 15.3 Coefficient stability experiment

To examine coefficient stability under multicollinearity, five random 80% samples of the training data were created.

Linear Regression and Ridge Regression were fitted on each sample using the standardised features.

The coefficient for `hours_watched_per_week` was compared across the five samples.

| Sample | Linear Regression coefficient | Ridge coefficient |
|---:|---:|---:|
| 1 | -5.7315 | 13.2598 |
| 2 | -1.7122 | 15.5537 |
| 3 | -4.8386 | 13.5812 |
| 4 | -7.7364 | 13.0237 |
| 5 | -4.7335 | 13.7861 |

### Coefficient standard deviation

| Model | Coefficient standard deviation |
|---|---:|
| Linear Regression | 1.9451 |
| Ridge Regression | 0.8955 |

Ridge Regression produced a lower coefficient standard deviation, indicating more stable coefficients across the samples.

This is because Ridge uses L2 regularisation to shrink coefficients and reduce their sensitivity to changes in the training data.

Ridge does not eliminate multicollinearity, but it helps improve coefficient stability.

## 16. Task 4 – Revenue at Risk and Retention Prioritisation

Revenue at risk was estimated by combining:

- Churn probabilities from the selected Random Forest model.
- Predicted next-cycle recharge amounts from the Ridge regression model.
- Customer segment labels from K-Means clustering.

### Revenue-at-risk calculation

The calculation used was:

**Revenue at risk = Churn probability × Predicted next-cycle recharge amount**

Subscribers with higher predicted churn probabilities and higher predicted recharge amounts receive higher revenue-at-risk values.

The analysis recreated the Part B test split and trained the selected Ridge model using non-churned training subscribers.

The best Ridge alpha was 0.01.

The revenue-at-risk results were joined with churn scores and customer segments.

### Top 15 retention priorities

| Subscriber ID | Churn probability | Predicted next recharge (INR) | Revenue at risk (INR) | Segment | Actual churned |
|---|---:|---:|---:|---|---:|
| TP00798 | 0.82 | 973.55 | 796.00 | Premium Engaged | 1 |
| TP02346 | 0.73 | 1,012.06 | 735.79 | Premium Engaged | 1 |
| TP02228 | 0.58 | 1,194.10 | 695.89 | Premium Engaged | 1 |
| TP00923 | 0.53 | 1,298.76 | 690.81 | Premium Engaged | 1 |
| TP00986 | 0.70 | 908.66 | 640.20 | At-Risk New Subscribers | 1 |
| TP00453 | 0.58 | 1,037.07 | 597.15 | At-Risk New Subscribers | 1 |
| TP00061 | 0.69 | 866.39 | 596.67 | At-Risk New Subscribers | 1 |
| TP01620 | 0.65 | 893.39 | 583.63 | At-Risk New Subscribers | 1 |
| TP00188 | 0.66 | 784.09 | 515.33 | Loyal Mainstream | 1 |
| TP02317 | 0.44 | 1,116.04 | 494.27 | Premium Engaged | 1 |
| TP01548 | 0.37 | 1,320.75 | 483.71 | Premium Engaged | 0 |
| TP01015 | 0.40 | 1,195.13 | 480.60 | Premium Engaged | 0 |
| TP00834 | 0.65 | 726.82 | 473.37 | At-Risk New Subscribers | 1 |
| TP00447 | 0.44 | 1,059.25 | 469.76 | At-Risk New Subscribers | 0 |
| TP02113 | 0.75 | 621.59 | 463.35 | Loyal Mainstream | 1 |

### Key findings

- Combined revenue at risk for the top 15 subscribers: **INR 8,716.53**
- Subscribers who actually churned among the top 15: **12**
- Percentage who actually churned: **80%**

The results show that high-value subscribers can appear among the highest revenue-at-risk priorities even when their churn probability is not the highest.

The retention team can use this ranking to prioritise customers based on both churn risk and potential revenue impact.

**Important evaluation note:** This priority list was created using test-set subscribers whose actual churn outcomes are already known. It demonstrates the revenue-at-risk calculation and prioritisation method; it is not a forward-looking evaluation of future subscribers.

The final output was saved as:

`Project/outputs/retention_priority.csv`

The CSV contains the following six columns:

- `subscriber_id`
- `churn_probability`
- `predicted_next_recharge_inr`
- `revenue_at_risk_inr`
- `segment_name`
- `churned`

The file contains 15 retention-priority records.

---

# 17. Project Structure

```text
TATA_Capstone_masai/
│
├── Project/
│   │
│   ├── data/
│   │   ├── raw/
│   │   │   ├── subscribers.csv
│   │   │   ├── recharges.csv
│   │   │   ├── plans.csv
│   │   │   ├── tickets.csv
│   │   │   ├── policy_eval.csv
│   │   │   └── few_shot_examples.csv
│   │   │
│   │   ├── clean/
│   │   │   ├── subscribers.csv
│   │   │   ├── recharges.csv
│   │   │   └── plans.csv
│   │   │
│   │   └── processed/
│   │       ├── subscribers_clean.csv
│   │       └── modelling datasets and splits
│   │
│   ├── outputs/
│   │   ├── preprocessor.joblib
│   │   ├── churn_model.joblib
│   │   ├── test_scores.csv
│   │   ├── kmeans_metrics.csv
│   │   ├── segments.csv
│   │   └── retention_priority.csv
│   │
│   ├── sql/
│   │   └── queries.sql
│   │
│   ├── audit_raw.py
│   ├── clean_subscribers.py
│   ├── clean_recharges.py
│   ├── run_queries.py
│   ├── build_modeling_table.py
│   ├── preprocess_data.py
│   ├── compare_models.py
│   ├── tune_models.py
│   ├── evaluate_cost.py
│   ├── finalize_model.py
│   ├── cluster_analysis.py
│   ├── profile_clusters.py
│   ├── correlation_analysis.py
│   ├── spend_prediction.py
│   ├── coefficient_stability.py
│   ├── revenue_at_risk.py
│   └── tataplay.db
│
└── README.md
```

---

# 18. Technologies Used

- Python
- Pandas
- NumPy
- SQLite
- SQL
- Scikit-learn
- Joblib
- VS Code
- GitHub

## 19. How to Run the Project

Run the Python scripts from the project root directory.

### Install required libraries

```powershell
py -m pip install pandas numpy scikit-learn joblib
```

### Run the data audit and cleaning

```powershell
py Project/audit_raw.py
py Project/clean_subscribers.py
py Project/clean_recharges.py
```

### Run SQL analysis

```powershell
py Project/run_queries.py
```

### Run the machine learning workflow

```powershell
py Project/build_modeling_table.py
py Project/preprocess_data.py
py Project/compare_models.py
py Project/tune_models.py
py Project/evaluate_cost.py
py Project/finalize_model.py
```

### Run Part C – Customer segmentation and regression

```powershell
py Project/cluster_analysis.py
py Project/profile_clusters.py
py Project/correlation_analysis.py
py Project/spend_prediction.py
py Project/coefficient_stability.py
py Project/revenue_at_risk.py
```

The Part C revenue-at-risk script uses the churn scores and segment assignments generated by the earlier workflows. Therefore, complete the Part B scoring and Part C segmentation steps before running it.

---

# 20. Final Conclusion

This project demonstrates an end-to-end subscriber analytics and churn prediction workflow, beginning with raw data auditing and cleaning and progressing through SQL analysis, feature engineering, preprocessing, classification, customer segmentation, regression modelling, revenue-at-risk estimation, explainability, and model persistence.

### Key project outcomes

**Data preparation and SQL analysis**

- Audited and cleaned 2,400 subscriber records.
- Cleaned 12,985 recharge records.
- Built a SQLite database and completed four SQL analyses.

**Churn prediction**

- Compared Logistic Regression, Decision Tree, and Random Forest.
- Selected a tuned Random Forest using validation business cost.
- Achieved test accuracy of 0.800, recall of 0.718, and F1-score of 0.607.
- Reduced test business cost by approximately 55.6% compared with taking no action.

**Customer segmentation**

- Used K-Means with four customer segments.
- Identified Budget Light Viewers, Loyal Mainstream, Premium Engaged, and At-Risk New Subscribers.
- Assigned all 2,400 subscribers to a segment.

**Recharge prediction and regularisation**

- Compared Linear Regression, Ridge, and Lasso.
- Achieved test R² of approximately 0.993.
- Found that Ridge produced more stable coefficients than ordinary Linear Regression in the stability experiment.
- Observed that Lasso reduced some correlated feature coefficients to zero.

**Revenue at risk**

- Combined churn probabilities, predicted next-cycle recharge amounts, and customer segments.
- Identified the 15 highest revenue-at-risk subscribers.
- Calculated INR 8,716.53 in combined estimated revenue at risk for this shortlist.

The final selected churn model is a tuned Random Forest classifier with a probability threshold of 0.30.

The project demonstrates how data science can support retention decisions by identifying subscribers at risk, understanding customer segments, estimating future recharge value, and helping the retention team prioritise its efforts.

**Overall, the project provides a data-driven approach to improving subscriber retention and reducing the potential financial impact of churn.**
