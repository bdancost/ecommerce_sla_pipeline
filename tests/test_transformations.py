import sqlite3
from pathlib import Path

SQL_REFINED = Path("sql/refined")
SQL_MARTS = Path("sql/marts")


def test_stg_customers_padroniza_uf():
    conn = sqlite3.connect(":memory:")
    conn.execute(
        """
        CREATE TABLE raw_customers (
            customer_id TEXT,
            name TEXT,
            email TEXT,
            state TEXT,
            city TEXT,
            created_at TEXT
        )
        """
    )
    conn.execute(
        """
        INSERT INTO raw_customers VALUES
            ('CUST-1', ' Ana ', 'ANA@EMAIL.COM', ' sp ', 'Cotia', '2026-10-01 10:00:00')
        """
    )

    sql = (SQL_REFINED / "stg_customers.sql").read_text(encoding="utf-8")
    conn.executescript(sql)

    row = conn.execute(
        "SELECT name, email, state FROM refined_customers"
    ).fetchone()
    assert row == ("Ana", "ana@email.com", "SP")
    conn.close()


def test_stg_orders_deduplica_e_calcula_atraso():
    conn = sqlite3.connect(":memory:")
    conn.execute(
        """
        CREATE TABLE raw_orders (
            order_id TEXT,
            customer_id TEXT,
            order_status TEXT,
            order_purchase_at TEXT,
            order_approved_at TEXT,
            order_shipped_at TEXT,
            order_estimated_delivery_date TEXT,
            order_delivered_at TEXT,
            carrier TEXT,
            freight_value TEXT
        )
        """
    )
    conn.executemany(
        "INSERT INTO raw_orders VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            # Pedido atrasado em 3 dias (duplicado de propósito)
            (
                "ORD-1", "C1", "delivered",
                "2026-10-01 10:00:00", "2026-10-01 12:00:00", "2026-10-02 10:00:00",
                "2026-10-05", "2026-10-08 14:00:00", "Correios", "20.0",
            ),
            (
                "ORD-1", "C1", "delivered",
                "2026-10-01 10:00:00", "2026-10-01 12:00:00", "2026-10-02 10:00:00",
                "2026-10-05", "2026-10-08 14:00:00", "Correios", "20.0",
            ),
            # Pedido entregue 1 dia adiantado
            (
                "ORD-2", "C2", "delivered",
                "2026-10-02 10:00:00", "2026-10-02 11:00:00", "2026-10-03 09:00:00",
                "2026-10-06", "2026-10-05 16:00:00", "Loggi", "15.0",
            ),
            # Pedido cancelado sem data de entrega
            (
                "ORD-3", "C3", "canceled",
                "2026-10-03 10:00:00", "", "",
                "2026-10-08", "", "Jadlog", "18.0",
            ),
        ],
    )

    sql = (SQL_REFINED / "stg_orders.sql").read_text(encoding="utf-8")
    conn.executescript(sql)

    rows = conn.execute(
        "SELECT order_id, delivered_at, is_delayed, delay_days FROM refined_orders ORDER BY order_id"
    ).fetchall()

    assert len(rows) == 3  # 4 linhas na raw viraram 3 na refined
    assert rows[0] == ("ORD-1", "2026-10-08 14:00:00", 1, 3)
    assert rows[1] == ("ORD-2", "2026-10-05 16:00:00", 0, -1)
    assert rows[2] == ("ORD-3", None, 0, None)
    conn.close()


def test_kpi_sla_geral_ignora_cancelados():
    conn = sqlite3.connect(":memory:")
    conn.execute(
        """
        CREATE TABLE refined_orders (
            order_id TEXT,
            order_status TEXT,
            is_delayed INTEGER,
            delay_days INTEGER
        )
        """
    )
    conn.executemany(
        "INSERT INTO refined_orders VALUES (?, ?, ?, ?)",
        [
            ("ORD-1", "delivered", 1, 4),
            ("ORD-2", "delivered", 0, -1),
            ("ORD-3", "canceled", 0, None),
            ("ORD-4", "processing", 0, None),
        ],
    )

    sql = (SQL_MARTS / "kpi_sla_geral.sql").read_text(encoding="utf-8")
    conn.executescript(sql)

    row = conn.execute(
        """
        SELECT total_entregues, total_no_prazo, total_atrasados,
               pct_no_prazo, pct_atrasado, media_dias_atraso
        FROM mart_kpi_sla_geral
        """
    ).fetchone()

    assert row == (2, 1, 1, 50.0, 50.0, 4.0)
    conn.close()


def test_kpi_receita_impactada_atraso():
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE refined_orders (order_id TEXT, order_status TEXT, is_delayed INTEGER)"
    )
    conn.execute(
        "CREATE TABLE refined_order_items (order_id TEXT, product_id TEXT, net_item_value REAL)"
    )
    conn.execute(
        "CREATE TABLE refined_products (product_id TEXT, category TEXT)"
    )

    conn.executemany(
        "INSERT INTO refined_orders VALUES (?, ?, ?)",
        [
            ("ORD-1", "delivered", 1),
            ("ORD-2", "delivered", 0),
            ("ORD-3", "canceled", 0),
        ],
    )
    conn.executemany(
        "INSERT INTO refined_order_items VALUES (?, ?, ?)",
        [
            ("ORD-1", "P1", 100.0),
            ("ORD-2", "P1", 300.0),
            ("ORD-3", "P1", 999.0),  # cancelado: não pode entrar
        ],
    )
    conn.execute("INSERT INTO refined_products VALUES ('P1', 'Eletronicos')")

    sql = (SQL_MARTS / "kpi_receita_impactada_atraso.sql").read_text(encoding="utf-8")
    conn.executescript(sql)

    row = conn.execute(
        """
        SELECT category, pedidos_entregues, receita_total, receita_atrasada, pct_receita_atrasada
        FROM mart_kpi_receita_impactada_atraso
        """
    ).fetchone()

    assert row == ("Eletronicos", 2, 400.0, 100.0, 25.0)
    conn.close()