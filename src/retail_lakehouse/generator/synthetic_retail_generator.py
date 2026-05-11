from __future__ import annotations

import argparse
import csv
import json
import random
import time
import uuid
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from faker import Faker

fake = Faker()


@dataclass(frozen=True)
class Customer:
    customer_id: str
    first_name: str
    last_name: str
    email: str | None
    country: str
    city: str
    signup_ts: str
    customer_segment: str


@dataclass(frozen=True)
class Product:
    product_id: str
    product_name: str
    category: str
    brand: str
    price: float
    active: bool


@dataclass(frozen=True)
class Order:
    order_id: str
    customer_id: str | None
    order_ts: str
    order_status: str
    channel: str
    currency: str
    total_amount: float


@dataclass(frozen=True)
class OrderItem:
    order_item_id: str
    order_id: str
    product_id: str | None
    quantity: int
    unit_price: float
    line_amount: float


@dataclass(frozen=True)
class Payment:
    payment_id: str
    order_id: str
    payment_ts: str
    payment_method: str
    payment_status: str
    amount: float
    fraud_score: float
    anomaly_flag: bool


@dataclass(frozen=True)
class ClickstreamEvent:
    event_id: str
    customer_id: str | None
    session_id: str
    event_ts: str
    event_type: str
    product_id: str | None
    page_url: str
    user_agent: str
    device_type: str


@dataclass(frozen=True)
class InventoryEvent:
    inventory_event_id: str
    product_id: str
    warehouse_id: str
    event_ts: str
    event_type: str
    quantity_delta: int


CUSTOMER_SEGMENTS = ["new", "returning", "vip", "at_risk"]
COUNTRIES = ["PL", "DE", "FR", "NL", "CZ", "ES", "IT"]
CATEGORIES = ["electronics", "fashion", "home", "beauty", "sports", "books", "toys"]
ORDER_STATUSES = ["created", "paid", "shipped", "delivered", "cancelled", "returned"]
CHANNELS = ["web", "mobile_app", "marketplace"]
PAYMENT_METHODS = ["card", "blik", "paypal", "bank_transfer", "gift_card"]
PAYMENT_STATUSES = ["authorized", "captured", "failed", "refunded"]
EVENT_TYPES = ["page_view", "product_view", "add_to_cart", "checkout_start", "purchase"]
DEVICE_TYPES = ["desktop", "mobile", "tablet"]
INVENTORY_EVENT_TYPES = ["stock_received", "stock_reserved", "stock_released", "stock_adjusted"]


def random_datetime(start: datetime, end: datetime) -> datetime:
    delta_seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=random.randint(0, max(delta_seconds, 1)))


def iso(dt: datetime) -> str:
    return dt.astimezone(UTC).isoformat()


def maybe_null(value: Any, probability: float) -> Any:
    return None if random.random() < probability else value


def maybe_late_timestamp(
    original_ts: datetime, late_probability: float, max_late_hours: int
) -> datetime:
    if random.random() < late_probability:
        return original_ts - timedelta(hours=random.randint(1, max_late_hours))
    return original_ts


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    if not rows:
        return

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def add_duplicates(rows: list[dict[str, Any]], duplicate_rate: float) -> list[dict[str, Any]]:
    duplicate_count = int(len(rows) * duplicate_rate)
    if duplicate_count <= 0 or not rows:
        return rows

    duplicates = random.choices(rows, k=duplicate_count)
    return rows + duplicates


def generate_customers(count: int, start: datetime, end: datetime) -> list[Customer]:
    customers: list[Customer] = []

    for _ in range(count):
        first_name = fake.first_name()
        last_name = fake.last_name()
        signup_ts = random_datetime(start - timedelta(days=365), end)

        customer = Customer(
            customer_id=f"cust_{uuid.uuid4().hex}",
            first_name=first_name,
            last_name=last_name,
            email=maybe_null(
                f"{first_name.lower()}.{last_name.lower()}.{random.randint(1, 9999)}@example.com",
                probability=0.02,
            ),
            country=random.choice(COUNTRIES),
            city=fake.city(),
            signup_ts=iso(signup_ts),
            customer_segment=random.choice(CUSTOMER_SEGMENTS),
        )
        customers.append(customer)

    return customers


def generate_products(count: int) -> list[Product]:
    products: list[Product] = []

    for _ in range(count):
        category = random.choice(CATEGORIES)
        price = round(random.uniform(5.0, 1000.0), 2)

        product = Product(
            product_id=f"prod_{uuid.uuid4().hex}",
            product_name=f"{fake.word().title()} {category.title()} Item",
            category=category,
            brand=fake.company(),
            price=price,
            active=random.random() > 0.05,
        )
        products.append(product)

    return products


def generate_orders(
    count: int,
    customers: list[Customer],
    start: datetime,
    end: datetime,
    null_customer_probability: float,
    late_probability: float,
) -> list[Order]:
    orders: list[Order] = []

    for _ in range(count):
        customer = random.choice(customers)
        order_ts = random_datetime(start, end)
        order_ts = maybe_late_timestamp(order_ts, late_probability, max_late_hours=72)

        status = random.choices(
            ORDER_STATUSES,
            weights=[10, 35, 20, 25, 5, 5],
            k=1,
        )[0]

        order = Order(
            order_id=f"ord_{uuid.uuid4().hex}",
            customer_id=maybe_null(customer.customer_id, probability=null_customer_probability),
            order_ts=iso(order_ts),
            order_status=status,
            channel=random.choice(CHANNELS),
            currency="EUR",
            total_amount=0.0,
        )
        orders.append(order)

    return orders


def generate_order_items(
    orders: list[Order],
    products: list[Product],
    max_items_per_order: int,
    null_product_probability: float,
) -> tuple[list[OrderItem], dict[str, float]]:
    order_items: list[OrderItem] = []
    totals_by_order: dict[str, float] = {}

    for order in orders:
        number_of_items = random.randint(1, max_items_per_order)
        order_total = 0.0

        for _ in range(number_of_items):
            product = random.choice(products)
            quantity = random.randint(1, 5)
            unit_price = product.price

            if random.random() < 0.01:
                unit_price = round(unit_price * random.uniform(5.0, 20.0), 2)

            line_amount = round(quantity * unit_price, 2)
            order_total += line_amount

            item = OrderItem(
                order_item_id=f"item_{uuid.uuid4().hex}",
                order_id=order.order_id,
                product_id=maybe_null(product.product_id, probability=null_product_probability),
                quantity=quantity,
                unit_price=unit_price,
                line_amount=line_amount,
            )
            order_items.append(item)

        totals_by_order[order.order_id] = round(order_total, 2)

    return order_items, totals_by_order


def attach_order_totals(orders: list[Order], totals_by_order: dict[str, float]) -> list[Order]:
    enriched_orders: list[Order] = []

    for order in orders:
        enriched_orders.append(
            Order(
                order_id=order.order_id,
                customer_id=order.customer_id,
                order_ts=order.order_ts,
                order_status=order.order_status,
                channel=order.channel,
                currency=order.currency,
                total_amount=totals_by_order.get(order.order_id, 0.0),
            )
        )

    return enriched_orders


def generate_payments(orders: list[Order], anomaly_probability: float) -> list[Payment]:
    payments: list[Payment] = []

    for order in orders:
        order_ts = datetime.fromisoformat(order.order_ts)
        payment_ts = order_ts + timedelta(minutes=random.randint(1, 60))

        fraud_score = round(random.random(), 4)
        anomaly_flag = random.random() < anomaly_probability or fraud_score > 0.98

        amount = order.total_amount
        if anomaly_flag and random.random() < 0.5:
            amount = round(order.total_amount * random.uniform(1.5, 5.0), 2)

        payment = Payment(
            payment_id=f"pay_{uuid.uuid4().hex}",
            order_id=order.order_id,
            payment_ts=iso(payment_ts),
            payment_method=random.choice(PAYMENT_METHODS),
            payment_status=random.choices(
                PAYMENT_STATUSES,
                weights=[20, 65, 10, 5],
                k=1,
            )[0],
            amount=amount,
            fraud_score=fraud_score,
            anomaly_flag=anomaly_flag,
        )
        payments.append(payment)

    return payments


def generate_clickstream_events(
    count: int,
    customers: list[Customer],
    products: list[Product],
    start: datetime,
    end: datetime,
    anonymous_probability: float,
    late_probability: float,
) -> list[ClickstreamEvent]:
    events: list[ClickstreamEvent] = []

    for _ in range(count):
        customer = random.choice(customers)
        product = random.choice(products)
        event_ts = random_datetime(start, end)
        event_ts = maybe_late_timestamp(event_ts, late_probability, max_late_hours=48)

        event_type = random.choices(
            EVENT_TYPES,
            weights=[40, 30, 15, 10, 5],
            k=1,
        )[0]

        event = ClickstreamEvent(
            event_id=f"evt_{uuid.uuid4().hex}",
            customer_id=None if random.random() < anonymous_probability else customer.customer_id,
            session_id=f"sess_{uuid.uuid4().hex}",
            event_ts=iso(event_ts),
            event_type=event_type,
            product_id=product.product_id
            if event_type in {"product_view", "add_to_cart", "purchase"}
            else None,
            page_url=f"/{product.category}/{product.product_id}",
            user_agent=fake.user_agent(),
            device_type=random.choice(DEVICE_TYPES),
        )
        events.append(event)

    return events


def generate_inventory_events(
    count: int,
    products: list[Product],
    start: datetime,
    end: datetime,
) -> list[InventoryEvent]:
    events: list[InventoryEvent] = []

    for _ in range(count):
        product = random.choice(products)
        event_type = random.choice(INVENTORY_EVENT_TYPES)

        if event_type == "stock_received":
            quantity_delta = random.randint(10, 500)
        elif event_type == "stock_reserved":
            quantity_delta = -random.randint(1, 10)
        elif event_type == "stock_released":
            quantity_delta = random.randint(1, 10)
        else:
            quantity_delta = random.randint(-50, 50)

        event = InventoryEvent(
            inventory_event_id=f"inv_{uuid.uuid4().hex}",
            product_id=product.product_id,
            warehouse_id=f"wh_{random.randint(1, 5)}",
            event_ts=iso(random_datetime(start, end)),
            event_type=event_type,
            quantity_delta=quantity_delta,
        )
        events.append(event)

    return events


def write_dataset(
    output_dir: Path,
    dataset_name: str,
    rows: list[dict[str, Any]],
    output_format: str,
    batch_id: str,
) -> None:
    file_name = f"{dataset_name}_{batch_id}.{output_format}"
    path = output_dir / dataset_name / file_name

    if output_format == "jsonl":
        write_jsonl(path, rows)
    elif output_format == "csv":
        write_csv(path, rows)
    else:
        raise ValueError(f"Unsupported output format: {output_format}")


def generate_batch(
    output_dir: Path,
    start_date: str,
    end_date: str,
    customers_count: int,
    products_count: int,
    orders_count: int,
    clickstream_count: int,
    inventory_count: int,
    output_format: str,
    duplicate_rate: float,
    null_customer_probability: float,
    null_product_probability: float,
    late_probability: float,
    anomaly_probability: float,
) -> None:
    start = datetime.fromisoformat(start_date).replace(tzinfo=UTC)
    end = datetime.fromisoformat(end_date).replace(tzinfo=UTC)
    batch_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%S")

    customers = generate_customers(customers_count, start, end)
    products = generate_products(products_count)
    orders = generate_orders(
        orders_count,
        customers,
        start,
        end,
        null_customer_probability,
        late_probability,
    )
    order_items, totals_by_order = generate_order_items(
        orders,
        products,
        max_items_per_order=5,
        null_product_probability=null_product_probability,
    )
    orders = attach_order_totals(orders, totals_by_order)
    payments = generate_payments(orders, anomaly_probability)
    clickstream_events = generate_clickstream_events(
        clickstream_count,
        customers,
        products,
        start,
        end,
        anonymous_probability=0.25,
        late_probability=late_probability,
    )
    inventory_events = generate_inventory_events(inventory_count, products, start, end)

    datasets: dict[str, list[dict[str, Any]]] = {
        "customers": [asdict(row) for row in customers],
        "products": [asdict(row) for row in products],
        "orders": [asdict(row) for row in orders],
        "order_items": [asdict(row) for row in order_items],
        "payments": [asdict(row) for row in payments],
        "clickstream_events": [asdict(row) for row in clickstream_events],
        "inventory_events": [asdict(row) for row in inventory_events],
    }

    for dataset_name, rows in datasets.items():
        rows_with_duplicates = add_duplicates(rows, duplicate_rate)
        random.shuffle(rows_with_duplicates)
        write_dataset(output_dir, dataset_name, rows_with_duplicates, output_format, batch_id)

    print(f"Generated batch {batch_id} into {output_dir}")


def run_streaming_simulator(
    output_dir: Path,
    interval_seconds: int,
    customers_count: int,
    products_count: int,
    events_per_batch: int,
    output_format: str,
) -> None:
    start = datetime.now(UTC) - timedelta(days=30)
    end = datetime.now(UTC)

    customers = generate_customers(customers_count, start, end)
    products = generate_products(products_count)

    print("Starting streaming simulator. Press CTRL+C to stop.")

    while True:
        current_start = datetime.now(UTC) - timedelta(minutes=5)
        current_end = datetime.now(UTC)

        batch_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%S")

        clickstream_events = generate_clickstream_events(
            count=events_per_batch,
            customers=customers,
            products=products,
            start=current_start,
            end=current_end,
            anonymous_probability=0.25,
            late_probability=0.10,
        )

        inventory_events = generate_inventory_events(
            count=max(1, events_per_batch // 10),
            products=products,
            start=current_start,
            end=current_end,
        )

        write_dataset(
            output_dir,
            "clickstream_events_stream",
            [asdict(row) for row in clickstream_events],
            output_format,
            batch_id,
        )

        write_dataset(
            output_dir,
            "inventory_events_stream",
            [asdict(row) for row in inventory_events],
            output_format,
            batch_id,
        )

        print(f"Wrote streaming micro-batch {batch_id}")
        time.sleep(interval_seconds)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Synthetic retail data generator for Spark learning project."
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    batch = subparsers.add_parser("batch", help="Generate one batch of synthetic data.")
    batch.add_argument("--output-dir", type=Path, required=True)
    batch.add_argument("--start-date", type=str, required=True)
    batch.add_argument("--end-date", type=str, required=True)
    batch.add_argument("--customers", type=int, default=1000)
    batch.add_argument("--products", type=int, default=250)
    batch.add_argument("--orders", type=int, default=5000)
    batch.add_argument("--clickstream-events", type=int, default=20000)
    batch.add_argument("--inventory-events", type=int, default=1000)
    batch.add_argument("--format", choices=["jsonl", "csv"], default="jsonl")
    batch.add_argument("--duplicate-rate", type=float, default=0.02)
    batch.add_argument("--null-customer-probability", type=float, default=0.01)
    batch.add_argument("--null-product-probability", type=float, default=0.01)
    batch.add_argument("--late-probability", type=float, default=0.05)
    batch.add_argument("--anomaly-probability", type=float, default=0.02)

    stream = subparsers.add_parser("stream", help="Continuously generate event micro-batches.")
    stream.add_argument("--output-dir", type=Path, required=True)
    stream.add_argument("--interval-seconds", type=int, default=10)
    stream.add_argument("--customers", type=int, default=1000)
    stream.add_argument("--products", type=int, default=250)
    stream.add_argument("--events-per-batch", type=int, default=100)
    stream.add_argument("--format", choices=["jsonl", "csv"], default="jsonl")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "batch":
        generate_batch(
            output_dir=args.output_dir,
            start_date=args.start_date,
            end_date=args.end_date,
            customers_count=args.customers,
            products_count=args.products,
            orders_count=args.orders,
            clickstream_count=args.clickstream_events,
            inventory_count=args.inventory_events,
            output_format=args.format,
            duplicate_rate=args.duplicate_rate,
            null_customer_probability=args.null_customer_probability,
            null_product_probability=args.null_product_probability,
            late_probability=args.late_probability,
            anomaly_probability=args.anomaly_probability,
        )

    elif args.command == "stream":
        run_streaming_simulator(
            output_dir=args.output_dir,
            interval_seconds=args.interval_seconds,
            customers_count=args.customers,
            products_count=args.products,
            events_per_batch=args.events_per_batch,
            output_format=args.format,
        )


if __name__ == "__main__":
    main()
