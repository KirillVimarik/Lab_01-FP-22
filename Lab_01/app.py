"""Оболонка побічних ефектів: дані, конфігурація політик і виведення звіту."""

from __future__ import annotations

import time

from core import (
    Order,
    Result,
    compose,
    fixed_discount,
    flat_tax,
    make_processor,
    min_total_filter,
    percent_discount,
    process_orders_pure,
    round_money,
    stamp_total,
)

SAMPLE_ORDERS: list[Order] = [
    {"id": 1, "items": [{"price": 50.0, "qty": 2}, {"price": 10.0, "qty": 1}], "paid": True},
    {"id": 2, "items": [{"price": 20.0, "qty": 2}], "paid": True},
    {"id": 3, "items": [{"price": 300.0, "qty": 1}], "paid": False},
    {"id": 4, "items": [{"price": 75.5, "qty": 4}], "paid": True},
    {"id": 5, "items": [], "paid": True},
]


def render_report(title: str, result: Result) -> None:
    """Друкує звіт; лише споживає чистий результат."""
    print(f"=== {title} ===")
    for order in result["orders"]:
        print(f"Processed: {order['id']:>3}  total: {order['total']:10.2f}")
    print(f"Orders: {result['count']}  Revenue: {result['revenue']:.2f}")
    print()


def run(orders: list[Order] | None = None) -> None:
    """Запускає обробку замовлень з кількома політиками."""
    data = SAMPLE_ORDERS if orders is None else orders

    # Завдання 1: явні параметри
    basic = process_orders_pure(data, min_total=100, discount=0.1, tax_rate=0.2)
    render_report("Завдання 1: min 100, знижка 10%, ПДВ 20%", basic)

    # Завдання 2: політики через Callable + compose (купон 15 грн, потім 5 %)
    coupon_then_percent = compose(percent_discount(0.05), fixed_discount(15.0))
    processor = make_processor(
        accept=min_total_filter(50),
        apply_discount=coupon_then_percent,
        apply_tax=compose(round_money, flat_tax(0.2)),
    )
    render_report("Завдання 2: min 50, купон 15 + 5%, ПДВ 20%", processor(data))

    # Завдання 3: час передається ззовні
    total, ts = stamp_total(basic["revenue"], time.time)
    print(f"Revenue {total:.2f} зафіксовано о {time.ctime(ts)}")


if __name__ == "__main__":
    run()
