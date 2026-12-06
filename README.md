[README.md](https://github.com/user-attachments/files/35944265/README.md)
# TATA Play Capstone: Subscriber Churn, Segmentation & LLM-Powered Retention

An end-to-end data science and GenAI project built on synthetic Tata Play subscriber data. It covers data generation, SQL analysis, churn and spend modelling, customer segmentation, support-ticket intelligence with LLMs, and a RAG-based retention copilot grounded in company policies.

> **Note:** Items marked `TODO` are placeholders. Fill them in with your own results and details.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Key Features](#key-features)
3. [Project Structure](#project-structure)
4. [Setup](#setup)
5. [How to Run](#how-to-run)
6. [Pipeline Stages](#pipeline-stages)
7. [Outputs](#outputs)
8. [Results](#results)
9. [Tech Stack](#tech-stack)
10. [Author](#author)

---

## Project Overview

Subscription businesses lose revenue when customers churn. This project helps a DTH/OTT provider:

- **Predict** which subscribers are likely to churn and estimate their future spend.
- **Segment** subscribers into behavioural clusters for targeted action.
- **Understand** support tickets automatically (classification and structured extraction).
- **Recommend** retention offers using a RAG pipeline over cancellation, plan-change, recharge and retention policies.
- **Quantify** revenue at risk so retention effort can be prioritised.

## Key Features

- Synthetic data generator for subscribers, plans, recharges and tickets (`generate_data.py`)
- Data cleaning and audit scripts for raw → clean → processed layers
- SQL analysis over a SQLite database (`tataplay.db`, `sql/queries.sql`)
- Feature engineering and train/validation/test splits
- Churn model with coefficient-stability checks and model comparison
- Spend prediction model and cost evaluation
- K-Means customer segmentation and cluster profiling
- LLM ticket classification and information extraction with few-shot examples
- RAG pipeline over policy documents with an evaluation set
- Retention copilot that generates retention briefs
- Mock LLM client so the project runs without API keys or cost

## Project Structure

```
TATA_Capstone_masai/
├── .venv/                       # Virtual environment (not tracked)
├── Project/
│   ├── __pycache__/
│   ├── data/
│   │   ├── raw/                 # Generated source data
│   │   │   ├── few_shot_examples.*
│   │   │   ├── plans.csv
│   │   │   ├── policy_eval.csv
│   │   │   ├── recharges.csv
│   │   │   ├── subscribers.csv
│   │   │   └── tickets.csv
│   │   ├── clean/               # Cleaned tables
│   │   │   ├── plans.csv
│   │   │   ├── recharges.csv
│   │   │   └── subscribers.csv
│   │   ├── policies/            # Knowledge base for RAG
│   │   │   ├── cancellation_policy
│   │   │   ├── plan_change_policy
│   │   │   ├── recharge_and_refund_policy
│   │   │   ├── retention_offers
│   │   │   └── technical_support
│   │   └── processed/           # Model-ready datasets
│   │       ├── modeling_table.csv
│   │       ├── subscribers_*.csv
│   │       ├── train.csv
│   │       ├── validation.csv
│   │       └── test.csv
│   ├── outputs/                 # Models, metrics, reports
│   │   ├── churn_model.json
│   │   ├── kmeans_metrics.*
│   │   ├── preprocessor.json
│   │   ├── rag_eval.csv
│   │   ├── retention_briefs.*
│   │   ├── retention_priority.*
│   │   ├── segments.csv
│   │   ├── spend_model_*.json
│   │   ├── test_scores.csv
│   │   ├── ticket_classification.*
│   │   └── ticket_extraction.json
│   ├── sql/
│   │   └── queries.sql
│   ├── tataplay.db              # SQLite database
│   ├── audit_raw.py
│   ├── build_modeling_table.py
│   ├── classify_tickets.py
│   ├── clean_recharges.py
│   ├── clean_subscribers.py
│   ├── cluster_analysis.py
│   ├── coefficient_stability.py
│   ├── compare_models.py
│   ├── copilot.py
│   ├── correlation_analysis.py
│   ├── evaluate_cost.py
│   ├── extract_tickets.py
│   ├── features.py
│   ├── finalize_model.py
│   ├── generate_data.py
│   ├── llm_client.py
│   ├── mock_llm.py
│   ├── preprocess_data.py
│   ├── profile_clusters.py
│   ├── rag_pipeline.py
│   ├── revenue_at_risk.py
│   ├── run_queries.py
│   ├── spend_prediction.py
│   ├── test_llm_client.py
│   └── tune_models.py
├── .gitignore
└── requirements.txt
```

> Some filenames in the data and outputs folders are truncated in the editor view, so exact extensions may differ. Adjust this tree to match your repository.

## Setup

**Prerequisites:** Python 3.10+ and pip.

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd TATA_Capstone_masai

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

**LLM configuration (optional):** The project includes `mock_llm.py`, so it runs offline by default. To use a real LLM provider, set your API key as an environment variable and update `llm_client.py`:

```bash
# TODO: replace with your provider's variable name
export LLM_API_KEY="your-key-here"
```

Verify the LLM client with:

```bash
python Project/test_llm_client.py
```

## How to Run

Run the scripts in the order below from the repository root.

```bash
# 1. Data generation and audit
python Project/generate_data.py
python Project/audit_raw.py

# 2. Cleaning and SQL analysis
python Project/clean_subscribers.py
python Project/clean_recharges.py
python Project/run_queries.py

# 3. Preprocessing and feature engineering
python Project/preprocess_data.py
python Project/features.py
python Project/build_modeling_table.py
python Project/correlation_analysis.py

# 4. Modelling
python Project/compare_models.py
python Project/tune_models.py
python Project/coefficient_stability.py
python Project/finalize_model.py
python Project/spend_prediction.py
python Project/evaluate_cost.py

# 5. Segmentation and business impact
python Project/cluster_analysis.py
python Project/profile_clusters.py
python Project/revenue_at_risk.py

# 6. LLM / GenAI components
python Project/classify_tickets.py
python Project/extract_tickets.py
python Project/rag_pipeline.py
python Project/copilot.py
```

## Pipeline Stages

| Stage | Scripts | Purpose |
|-------|---------|---------|
| Data generation | `generate_data.py` | Creates synthetic subscribers, plans, recharges and tickets |
| Audit and cleaning | `audit_raw.py`, `clean_subscribers.py`, `clean_recharges.py` | Detects data quality issues and produces clean tables |
| SQL analysis | `run_queries.py`, `sql/queries.sql` | Business queries against `tataplay.db` |
| Preprocessing | `preprocess_data.py`, `features.py`, `build_modeling_table.py` | Feature engineering and train/validation/test splits |
| EDA | `correlation_analysis.py` | Feature relationships and multicollinearity checks |
| Churn modelling | `compare_models.py`, `tune_models.py`, `coefficient_stability.py`, `finalize_model.py` | Model selection, tuning, stability checks and final model |
| Spend modelling | `spend_prediction.py`, `evaluate_cost.py` | Predicts subscriber spend and evaluates cost of errors |
| Segmentation | `cluster_analysis.py`, `profile_clusters.py` | K-Means clustering and segment profiles |
| Revenue impact | `revenue_at_risk.py` | Combines churn risk and spend to prioritise retention |
| Ticket intelligence | `classify_tickets.py`, `extract_tickets.py` | LLM-based classification and structured extraction |
| RAG and copilot | `rag_pipeline.py`, `copilot.py` | Policy-grounded answers and retention briefs |
| LLM utilities | `llm_client.py`, `mock_llm.py`, `test_llm_client.py` | Provider wrapper, offline mock and tests |

## Outputs

All generated artefacts are saved in `Project/outputs/`:

- `churn_model.json`, `preprocessor.json`, `spend_model_*.json`: trained model and preprocessing artefacts
- `test_scores.csv`: model predictions on the held-out test set
- `segments.csv`, `kmeans_metrics.*`: cluster assignments and clustering metrics
- `retention_priority.*`: ranked subscribers by revenue at risk
- `retention_briefs.*`: LLM-generated retention briefs
- `ticket_classification.*`, `ticket_extraction.json`: ticket intelligence results
- `rag_eval.csv`: RAG evaluation against `data/raw/policy_eval.csv`

## Results

TODO: Summarise your findings here. Suggested items:

| Metric | Value |
|--------|-------|
| Churn model (ROC-AUC / F1 / Recall) | TODO |
| Spend model (RMSE / MAE / R²) | TODO |
| Number of clusters and silhouette score | TODO |
| Total revenue at risk | TODO |
| Ticket classification accuracy | TODO |
| RAG answer accuracy | TODO |

Key insights:

- TODO
- TODO
- TODO

## Tech Stack

- **Language:** Python
- **Data and ML:** pandas, NumPy, scikit-learn
- **Database:** SQLite, SQL
- **GenAI:** LLM API client with mock fallback, Retrieval-Augmented Generation (RAG), few-shot prompting
- **Tooling:** Git, virtualenv, VS Code

## Author

**TODO: Your Name**
Masai School Capstone Project
[LinkedIn](#) | [GitHub](#)
