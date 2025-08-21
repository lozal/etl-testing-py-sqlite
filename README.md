# ETL Testing Template with SQLite

This repository provides a lightweight but production-style template for building and testing ETL (Extract–Transform–Load) pipelines using **Python**, **Pandas**, and **SQLite**.  
It focuses on **data quality validation**, **automated testing**, and **CI/CD integration**.

---

## Project Overview

The pipeline simulates a real-world data processing flow:
1. **Extract** raw data from CSV files (`customers`, `orders`).
2. **Transform** data with business rules:
   - Calculate revenue, discounts, and taxes.
   - Standardize categorical values (e.g. order status).
   - Validate value ranges and remove duplicates.
3. **Load** the cleaned dataset into a local SQLite database (`fact_orders` table).
4. **Validate** data quality through automated tests and SQL queries.

---

## Tech Stack

- **Python 3.12+**
- **SQLite** (embedded relational database)
- **Pandas** for data processing
- **Pytest** for automated testing
- **GitHub Actions** for CI/CD

---

## Repository Structure

```
etl-testing-template/
│── etl/
│   ├── pipeline.py      # ETL logic (extract, transform, load)
│   └── __init__.py
│
│── scripts/
│   └── preview.py       # Query results and reporting
│
│── tests/
│   └── test_etl.py      # Automated tests for data validation
│
│── queries/             # Example SQL reports
│
│── .github/
│   └── workflows/
│       └── python-tests.yml   # CI pipeline
│
│── requirements.txt
│── README.md
│── .gitignore
```

---

## How to Run Locally

1. Clone repository:
   ```bash
   git clone https://github.com/lozal/etl-testing-py-sqlite.git
   cd etl-testing-py-sqlite
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate    # macOS/Linux
   .venv\Scripts\activate     # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run ETL pipeline:
   ```bash
   python -m etl.pipeline
   ```

5. Preview results:
   ```bash
   python scripts/preview.py
   ```

6. Run queries from file:
   ```bash
   python scripts/preview.py queries/revenue_by_month.sql
   ```

---

## Running Tests

Run all automated tests with:
```bash
pytest -v
```

Test coverage includes:
- Data extraction and loading into SQLite.
- Business logic (discounts, taxes, status normalization).
- Data quality checks:
  - No duplicate `order_id`.
  - No NULL values in key fields.
  - Value ranges for `discount_pct` and `tax_pct`.
  - Valid email format.
  - Valid `YYYYMM` date keys.

---

## CI/CD

A GitHub Actions workflow is included:
- Runs tests automatically on every `push` and `pull_request`.
- Ensures reproducibility and data quality validation.

Future extensions:
- Linting and formatting checks (flake8, black, isort).
- Coverage reports.
- Multi-version Python testing.

---

## Example SQL Reports

Example queries included in `queries/` folder:

- **Revenue by month** (`revenue_by_month.sql`)  
- **Top customers by spend** (`top_customers.sql`)  
- **Orders by status** (`orders_by_status.sql`)  
- **Average order value by month** (`avg_order_value.sql`)

Run them with:
```bash
python scripts/preview.py queries/top_customers.sql
```

