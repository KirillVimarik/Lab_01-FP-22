"""Чисте ядро лабораторної роботи №1, варіант 1: обробка замовлень інтернет-магазину.

Усі функції модуля чисті: не виконують I/O, не використовують глобальний стан
і не змінюють вхідні дані (завжди повертають нові об'єкти).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import TypedDict, TypeVar

A = TypeVar("A")
B = TypeVar("B")
C = TypeVar("C")


class Item(TypedDict):
    """Товар у замовленні."""

    price: float
    qty: int


class Order(TypedDict, total=False):
    """Замовлення інтернет-магазину."""

    id: int
    items: list[Item]
    paid: bool
    total: float  # з'являється лише в результаті обробки


class Result(TypedDict):
    """Результат обробки замовлень."""

    count: int
    revenue: float
    orders: list[Order]


# Типи політик (Завдання 2)
FilterFn = Callable[[float], bool]  # (subtotal) -> чи приймати замовлення
DiscountFn = Callable[[float], float]  # (subtotal) -> сума зі знижкою
TaxFn = Callable[[float], float]  # (discounted) -> сума з податком
NowFn = Callable[[], float]  # постачальник часу (інжекція залежності)
Processor = Callable[[Iterable[Order]], Result]


# ---------- Базові чисті функції предметної області ----------


def item_cost(item: Item) -> float:
    """Вартість однієї позиції: ціна × кількість."""
    return item["price"] * item["qty"]


def order_subtotal(order: Order) -> float:
    """Сума замовлення без знижки та податку."""
    return sum(item_cost(it) for it in order.get("items", []))


def is_paid(order: Order) -> bool:
    """Чи оплачене замовлення."""
    return bool(order.get("paid", False))


def with_total(order: Order, total: float) -> Order:
    """Повертає НОВЕ замовлення з полем total (вхідне не змінюється)."""
    new_order: Order = {**order, "total": total}
    return new_order


def paid_orders(orders: Iterable[Order]) -> list[Order]:
    """Новий список лише оплачених замовлень (filter замість мутацій)."""
    return [o for o in orders if is_paid(o)]


# ---------- Завдання 1: функціональна версія стартового коду ----------


def process_orders_pure(
    orders: Iterable[Order],
    *,
    min_total: float,
    discount: float,
    tax_rate: float,
) -> Result:
    """Чиста версія process_orders: усі параметри передаються явно."""
    processor = make_processor(
        accept=min_total_filter(min_total),
        apply_discount=percent_discount(discount),
        apply_tax=flat_tax(tax_rate),
    )
    return processor(orders)


# ---------- Завдання 2: параметризація через Callable ----------


def make_processor(
    *,
    accept: FilterFn,
    apply_discount: DiscountFn,
    apply_tax: TaxFn,
) -> Processor:
    """Фабрика (функція вищого порядку), що повертає налаштований обробник."""

    def process(orders: Iterable[Order]) -> Result:
        candidates = [(o, order_subtotal(o)) for o in paid_orders(orders)]
        qualified = [
            with_total(o, apply_tax(apply_discount(subtotal)))
            for o, subtotal in candidates
            if accept(subtotal)
        ]
        revenue = sum(o["total"] for o in qualified)
        return {"count": len(qualified), "revenue": revenue, "orders": qualified}

    return process


# Фабрики політик


def min_total_filter(min_total: float) -> FilterFn:
    """Фільтр: приймати замовлення із сумою не менше min_total."""
    return lambda subtotal: subtotal >= min_total


def percent_discount(rate: float) -> DiscountFn:
    """Відсоткова знижка (rate = 0.1 означає 10 %)."""
    return lambda amount: amount * (1 - rate)


def fixed_discount(amount_off: float) -> DiscountFn:
    """Фіксована знижка (купон), сума не стає від'ємною."""
    return lambda amount: max(amount - amount_off, 0.0)


def threshold_discount(threshold: float, rate: float) -> DiscountFn:
    """Знижка rate діє лише для сум від threshold."""
    return lambda amount: amount * (1 - rate) if amount >= threshold else amount


def flat_tax(rate: float) -> TaxFn:
    """Податок (ПДВ) як надбавка rate до суми."""
    return lambda amount: amount * (1 + rate)


# ---------- Завдання 3: інжекція залежностей ----------


def stamp_total(total: float, now: NowFn) -> tuple[float, float]:
    """Повертає (total, час). Чиста щодо total, а час приходить ззовні."""
    return total, now()


# ---------- Додаткові вправи ----------


def compose(f: Callable[[B], C], g: Callable[[A], B]) -> Callable[[A], C]:
    """Композиція функцій: compose(f, g)(x) == f(g(x))."""
    return lambda x: f(g(x))


def make_multiplier(k: int) -> Callable[[int], int]:
    """Фабрика множників."""
    return lambda x: x * k


def round_money(amount: float) -> float:
    """Округлення до копійок."""
    return round(amount, 2)


def apply_to_items(items: Iterable[Item], fn: Callable[[Item], Item]) -> list[Item]:
    """Повертає новий список товарів, перетворених fn (замість мутації в циклі)."""
    return list(map(fn, items))


def discount_items(items: Iterable[Item], rate: float) -> list[Item]:
    """Нові позиції зі зниженою ціною; вхідний список не змінюється."""
    return apply_to_items(items, lambda it: {"price": it["price"] * (1 - rate), "qty": it["qty"]})
