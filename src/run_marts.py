import sqlite3
from pathlib import Path

DB_PATH = Path("data/warehouse.db")
SQL_DIR = Path("sql/marts")

MARTS = [
    ("mart_kpi_sla_geral", "kpi_sla_geral.sql"),
    ("mart_kpi_sla_por_transportadora", "kpi_sla_por_transportadora.sql"),
    ("mart_kpi_sla_por_uf", "kpi_sla_por_uf.sql"),
    ("mart_kpi_receita_impactada_atraso", "kpi_receita_impactada_atraso.sql"),
]


def main() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        for table_name, sql_file in MARTS:
            sql = (SQL_DIR / sql_file).read_text(encoding="utf-8")
            conn.executescript(sql)

            cursor = conn.execute(f"SELECT * FROM {table_name}")
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()

            print(f"\n=== {table_name} ({len(rows)} linhas) ===")
            print(columns)
            for row in rows:
                print(row)

        conn.commit()


if __name__ == "__main__":
    main()