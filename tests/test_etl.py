import sqlite3
import pandas as pd
from etl.pipeline import extract, transform, load, DB_PATH

# --- End-to-end and basic DataFrame-level checks ---

def test_end_to_end():
    customers, orders = extract()
    fact_orders = transform(customers, orders)
    load(fact_orders)

    # After cleaning we expect 3 rows:
    # 6 raw -> minus duplicate (50003) -> 5 -> minus invalid customer_id (9999) -> 4 -> minus subtotal=0 (50005) -> 3
    assert len(fact_orders) == 3

    # order_id should be unique
    assert fact_orders["order_id"].is_unique

    # Only active customers should remain
    assert set(fact_orders["customer_id"]).issubset({1001, 1002, 1004})

    # Calculation check for order 50001
    row = fact_orders.set_index("order_id").loc[50001]
    assert round(row["net_subtotal"], 2) == 108.00
    assert round(row["tax_amount"], 2) == 8.91
    assert round(row["total_amount"], 2) == 116.91

    # Status should be standardized to uppercase
    assert set(fact_orders["status"]).issubset({"PAID", "REFUNDED"})


def test_load_creates_sqlite_db():
    # Create a minimal DataFrame and ensure it is loaded into SQLite
    df = pd.DataFrame([{
        "order_id": 1, "order_date": "2024-12-01", "order_yyyymm": "202412",
        "customer_id": 1001, "first_name": "Jane", "last_name": "Doe", "email": "jane.doe@example.com",
        "subtotal": 10.0, "discount_code": "", "discount_pct": 0.0,
        "net_subtotal": 10.0, "tax_pct": 0.08, "tax_amount": 0.8, "total_amount": 10.8, "status": "PAID"
    }])
    load(df)
    assert DB_PATH.exists()
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM fact_orders")
    count = cur.fetchone()[0]
    con.close()
    assert count == 1


def test_not_nulls_and_positive_amounts():
    customers, orders = extract()
    fact_orders = transform(customers, orders)
    # order_date should not be NULL
    assert fact_orders["order_date"].notna().all()
    # total_amount should always be positive
    assert (fact_orders["total_amount"] > 0).all()


def test_basic_email_format():
    customers, orders = extract()
    fact_orders = transform(customers, orders)
    import re
    email_re = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    # All emails must match a simple valid format
    assert fact_orders["email"].apply(lambda e: bool(email_re.match(str(e)))).all()

# --- Additional data quality checks ---

def test_discount_and_tax_in_range():
    """discount_pct and tax_pct should always be in [0, 1]"""
    customers, orders = extract()
    fact_orders = transform(customers, orders)
    assert fact_orders["discount_pct"].between(0, 1).all()
    assert fact_orders["tax_pct"].between(0, 1).all()


def test_no_duplicate_order_ids_in_db():
    """No duplicate order_id values should exist in the warehouse table"""
    customers, orders = extract()
    fact_orders = transform(customers, orders)
    load(fact_orders)

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""
        SELECT order_id, COUNT(*)
        FROM fact_orders
        GROUP BY order_id
        HAVING COUNT(*) > 1
    """)
    duplicates = cur.fetchall()
    con.close()

    assert duplicates == [], f"Found duplicate order_ids in DB: {duplicates}"


def test_not_null_constraints():
    """Key fields should never contain NULL values (SQL-level check)"""
    customers, orders = extract()
    fact_orders = transform(customers, orders)
    load(fact_orders)

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""
        SELECT COUNT(*)
        FROM fact_orders
        WHERE order_id IS NULL 
           OR customer_id IS NULL 
           OR order_date IS NULL 
           OR total_amount IS NULL
    """)
    count = cur.fetchone()[0]
    con.close()

    assert count == 0, f"Found {count} rows with NULLs in key fields"
