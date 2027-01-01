import sqlite3
from pathlib import Path

DB_PATH = Path("data/warehouse.db")
SQL_DIR = Path("sql/refined")

PIPELINE = [
    ("customers", "stg_customers.sql"),
    ("products", "stg_products.sql"),
    ("orders", "stg_orders.sql"),
    ("order_items", "stg_order_items.sql"),
]


def main() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        for table_name, sql_file in PIPELINE:
            sql = (SQL_DIR / sql_file).read_text(encoding="utf-8")
            conn.executescript(sql)

            raw_count = conn.execute(f"SELECT COUNT(*) FROM raw_{table_name}").fetchone()[0]
            ref_count = conn.execute(f"SELECT COUNT(*) FROM refined_{table_name}").fetchone()[0]
            print(f"{sql_file} -> raw_{table_name}: {raw_count} | refined_{table_name}: {ref_count}")

        conn.commit()


if __name__ == "__main__":
    main()