import csv
import sqlite3
from pathlib import Path

RAW_DIR = Path("data/raw")
DB_PATH = Path("data/warehouse.db")

TABLES = ["customers", "products", "orders", "order_items"]


def load_csv_to_raw(conn: sqlite3.Connection, table_name: str) -> None:
    csv_path = RAW_DIR / f"{table_name}.csv"
    raw_table = f"raw_{table_name}"

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        columns = next(reader)
        rows = list(reader)

    col_defs = ", ".join(f'"{col}" TEXT' for col in columns)
    placeholders = ", ".join("?" for _ in columns)

    conn.execute(f'DROP TABLE IF EXISTS "{raw_table}"')
    conn.execute(f'CREATE TABLE "{raw_table}" ({col_defs})')
    conn.executemany(
        f'INSERT INTO "{raw_table}" VALUES ({placeholders})',
        rows,
    )

    count = conn.execute(f'SELECT COUNT(*) FROM "{raw_table}"').fetchone()[0]
    print(f"Carregado {raw_table} -> {count} linhas | {len(columns)} campos")


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        for table in TABLES:
            load_csv_to_raw(conn, table)
        conn.commit()


if __name__ == "__main__":
    main()