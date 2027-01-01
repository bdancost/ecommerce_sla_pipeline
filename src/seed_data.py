import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

from faker import Faker

# Seed fixa para que qualquer pessoa gere os mesmos dados
SEED = 42
random.seed(SEED)
Faker.seed(SEED)
fake = Faker("pt_BR")

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

N_CUSTOMERS = 50
N_PRODUCTS = 25
N_ORDERS = 200

STATES = ["SP", "RJ", "MG", "PR", "SC", "RS", "BA", "PE"]
CARRIERS = ["Correios", "Jadlog", "Loggi", "Total Express"]
CATEGORIES = ["Eletronicos", "Casa", "Esporte", "Livros", "Moda"]


def write_csv(filename: str, fieldnames: list[str], rows: list[dict]) -> None:
    path = RAW_DIR / filename
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Gerado {path} -> {len(rows)} linhas | {len(fieldnames)} campos")


def generate_customers() -> list[dict]:
    rows = []
    for i in range(1, N_CUSTOMERS + 1):
        state = random.choice(STATES)
        # Sujeira proposital em ~20% dos registros para limpar na camada refined
        if random.random() < 0.2:
            state = f" {state.lower()} "

        rows.append(
            {
                "customer_id": f"CUST-{i:04d}",
                "name": fake.name(),
                "email": fake.email(),
                "state": state,
                "city": fake.city(),
                "created_at": fake.date_time_between(
                    start_date="-180d", end_date="-30d"
                ).strftime("%Y-%m-%d %H:%M:%S"),
            }
        )
    return rows


def generate_products() -> list[dict]:
    rows = []
    for i in range(1, N_PRODUCTS + 1):
        rows.append(
            {
                "product_id": f"PROD-{i:04d}",
                "sku": f"SKU-{random.randint(10000, 99999)}",
                "product_name": fake.word().capitalize() + " " + fake.word().capitalize(),
                "category": random.choice(CATEGORIES),
                "unit_price": round(random.uniform(29.90, 499.90), 2),
                "stock_qty": random.randint(0, 120),
            }
        )
    return rows


def generate_orders_and_items(
    customers: list[dict], products: list[dict]
) -> tuple[list[dict], list[dict]]:
    orders = []
    order_items = []
    item_seq = 1

    for i in range(1, N_ORDERS + 1):
        order_id = f"ORD-{i:05d}"
        customer = random.choice(customers)
        carrier = random.choice(CARRIERS)

        # Distribuição de status: maioria entregue para medir SLA real
        status = random.choices(
            ["delivered", "shipped", "processing", "canceled"],
            weights=[0.75, 0.10, 0.08, 0.07],
            k=1,
        )[0]

        purchase_dt = datetime(2026, 10, 1) + timedelta(
            days=random.randint(0, 80),
            hours=random.randint(8, 22),
            minutes=random.randint(0, 59),
        )
        approved_dt = purchase_dt + timedelta(hours=random.randint(1, 12))
        estimated_days = random.randint(4, 10)
        estimated_delivery_date = (purchase_dt + timedelta(days=estimated_days)).date()

        shipped_dt = None
        delivered_dt = None

        if status in ("shipped", "delivered"):
            shipped_dt = approved_dt + timedelta(hours=random.randint(6, 48))

        if status == "delivered":
            # Simula atraso maior em algumas transportadoras para enriquecer a análise
            delay_chance = 0.40 if carrier == "Correios" else 0.18
            if random.random() < delay_chance:
                delta_days = random.randint(1, 6)  # atrasado
            else:
                delta_days = random.randint(-2, 0)  # no prazo ou adiantado

            delivered_date = estimated_delivery_date + timedelta(days=delta_days)
            delivered_dt = datetime.combine(
                delivered_date,
                datetime.min.time(),
            ) + timedelta(hours=random.randint(9, 19))

        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer["customer_id"],
                "order_status": status,
                "order_purchase_at": purchase_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "order_approved_at": (
                    approved_dt.strftime("%Y-%m-%d %H:%M:%S")
                    if status != "canceled"
                    else ""
                ),
                "order_shipped_at": (
                    shipped_dt.strftime("%Y-%m-%d %H:%M:%S") if shipped_dt else ""
                ),
                "order_estimated_delivery_date": estimated_delivery_date.strftime(
                    "%Y-%m-%d"
                ),
                "order_delivered_at": (
                    delivered_dt.strftime("%Y-%m-%d %H:%M:%S") if delivered_dt else ""
                ),
                "carrier": carrier,
                "freight_value": round(random.uniform(12.00, 58.00), 2),
            }
        )

        # De 1 a 3 itens por pedido
        n_items = random.randint(1, 3)
        for _ in range(n_items):
            product = random.choice(products)
            qty = random.randint(1, 3)
            discount = round(
                random.choice([0.0, 0.0, 0.0, 10.0, 20.0, 35.0]), 2
            )
            order_items.append(
                {
                    "order_item_id": f"ITEM-{item_seq:06d}",
                    "order_id": order_id,
                    "product_id": product["product_id"],
                    "quantity": qty,
                    "unit_price_at_purchase": product["unit_price"],
                    "discount_amount": discount,
                    "item_status": "canceled" if status == "canceled" else "active",
                    "sla_prep_hours": random.choice([24, 36, 48]),
                }
            )
            item_seq += 1

    # Duplicatas propositais em orders (3 linhas) para validar deduplicação depois
    orders.extend([orders[0].copy(), orders[10].copy(), orders[25].copy()])

    return orders, order_items


def main() -> None:
    customers = generate_customers()
    products = generate_products()
    orders, order_items = generate_orders_and_items(customers, products)

    write_csv(
        "customers.csv",
        ["customer_id", "name", "email", "state", "city", "created_at"],
        customers,
    )
    write_csv(
        "products.csv",
        ["product_id", "sku", "product_name", "category", "unit_price", "stock_qty"],
        products,
    )
    write_csv(
        "orders.csv",
        [
            "order_id",
            "customer_id",
            "order_status",
            "order_purchase_at",
            "order_approved_at",
            "order_shipped_at",
            "order_estimated_delivery_date",
            "order_delivered_at",
            "carrier",
            "freight_value",
        ],
        orders,
    )
    write_csv(
        "order_items.csv",
        [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
            "unit_price_at_purchase",
            "discount_amount",
            "item_status",
            "sla_prep_hours",
        ],
        order_items,
    )


if __name__ == "__main__":
    main()