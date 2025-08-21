
import pandas as pd
import sqlite3
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
WAREHOUSE_DIR = Path(__file__).resolve().parents[1] / "data" / "warehouse"
DB_PATH = WAREHOUSE_DIR / "warehouse.db"

def extract():
    customers = pd.read_csv(RAW_DIR / "customers.csv", dtype={"customer_id": int})
    orders = pd.read_csv(RAW_DIR / "orders.csv", dtype={"order_id": int, "customer_id": int})
    return customers, orders

def transform(customers: pd.DataFrame, orders: pd.DataFrame) -> pd.DataFrame:
    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    customers["signup_date"] = pd.to_datetime(customers["signup_date"], errors="coerce")

    # Drop full duplicates and invalid/zero subtotals
    orders = orders.drop_duplicates()
    orders = orders[orders["subtotal"] > 0]

    # Clamp percentages and compute amounts
    orders["discount_pct"] = orders["discount_pct"].fillna(0.0).clip(lower=0.0, upper=1.0)
    orders["tax_pct"] = orders["tax_pct"].fillna(0.0).clip(lower=0.0, upper=1.0)

    orders["net_subtotal"] = orders["subtotal"] * (1 - orders["discount_pct"])
    orders["tax_amount"] = (orders["net_subtotal"] * orders["tax_pct"]).round(2)
    orders["total_amount"] = (orders["net_subtotal"] + orders["tax_amount"]).round(2)

    # Keep only active customers
    dim_customers = customers[customers["is_active"] == True].copy()
    fact_orders = orders.merge(dim_customers[["customer_id","first_name","last_name","email"]],
                               on="customer_id", how="inner")

    # Normalize and derive
    fact_orders["status"] = fact_orders["status"].str.upper().str.strip()
    fact_orders["order_yyyymm"] = fact_orders["order_date"].dt.strftime("%Y%m")

    cols = [
        "order_id","order_date","order_yyyymm","customer_id","first_name","last_name","email",
        "subtotal","discount_code","discount_pct","net_subtotal","tax_pct","tax_amount","total_amount","status"
    ]
    fact_orders = fact_orders[cols]
    return fact_orders

def load(fact_orders: pd.DataFrame):
    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS fact_orders ("
        "order_id INTEGER PRIMARY KEY,"
        "order_date TEXT,"
        "order_yyyymm TEXT,"
        "customer_id INTEGER,"
        "first_name TEXT,"
        "last_name TEXT,"
        "email TEXT,"
        "subtotal REAL,"
        "discount_code TEXT,"
        "discount_pct REAL,"
        "net_subtotal REAL,"
        "tax_pct REAL,"
        "tax_amount REAL,"
        "total_amount REAL,"
        "status TEXT"
        ")"
    )
    fact_orders.to_sql("fact_orders", con, if_exists="replace", index=False)
    con.commit()
    con.close()

def run():
    customers, orders = extract()
    fact_orders = transform(customers, orders)
    load(fact_orders)

if __name__ == "__main__":
    run()
