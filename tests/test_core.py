"""Тести чистого ядра (варіант 1: обробка замовлень інтернет-магазину)."""

from __future__ import annotations

from copy import deepcopy

import pytest

from core import (
    DiscountFn,
    Order,
    TaxFn,
    compose,
    discount_items,
    fixed_discount,
    flat_tax,
    make_multiplier,
    make_processor,
    min_total_filter,
    order_subtotal,
    paid_orders,
    percent_discount,
    process_orders_pure,
    stamp_total,
    threshold_discount,
    with_total,
)


@pytest.fixture
def sample_orders() -> list[Order]:
    return [
        {"id": 1, "items": [{"price": 50.0, "qty": 2}, {"price": 10.0, "qty": 1}], "paid": True},
        {"id": 2, "items": [{"price": 20.0, "qty": 2}], "paid": True},
        {"id": 3, "items": [{"price": 300.0, "qty": 1}], "paid": False},
        {"id": 4, "items": [{"price": 75.5, "qty": 4}], "paid": True},
        {"id": 5, "items": [], "paid": True},
    ]


# ---------- Обов'язкові тести ----------


def test_referential_transparency(sample_orders: list[Order]) -> None:
    args = {"min_total": 100, "discount": 0.1, "tax_rate": 0.2}
    r1 = process_orders_pure(sample_orders, **args)
    r2 = process_orders_pure(sample_orders, **args)
    assert r1 == r2  # той самий вхід -> той самий вихід


def test_no_mutation(sample_orders: list[Order]) -> None:
    original = deepcopy(sample_orders)
    process_orders_pure(sample_orders, min_total=0, discount=0.0, tax_rate=0.0)
    assert sample_orders == original  # вхід не змінюється


def test_callable_policies(sample_orders: list[Order]) -> None:
    accept = lambda s: s >= 50
    apply_discount: DiscountFn = lambda s: s * 0.9
    apply_tax: TaxFn = lambda s: s * 1.2
    processor = make_processor(accept=accept, apply_discount=apply_discount, apply_tax=apply_tax)
    result = processor(sample_orders)

    expected = [
        with_total(o, order_subtotal(o) * 0.9 * 1.2)
        for o in sample_orders
        if o["paid"] and order_subtotal(o) >= 50
    ]
    assert result["count"] == 2
    assert [o["id"] for o in result["orders"]] == [1, 4]
    assert result["revenue"] == pytest.approx(sum(o["total"] for o in expected))
    assert result["revenue"] == pytest.approx(110 * 1.08 + 302 * 1.08)


# ---------- Коректність обчислень ----------


def test_process_orders_values(sample_orders: list[Order]) -> None:
    result = process_orders_pure(sample_orders, min_total=100, discount=0.1, tax_rate=0.2)
    assert result["count"] == 2
    totals = {o["id"]: o["total"] for o in result["orders"]}
    assert totals[1] == pytest.approx(118.8)
    assert totals[4] == pytest.approx(326.16)
    assert result["revenue"] == pytest.approx(444.96)


def test_unpaid_orders_are_skipped(sample_orders: list[Order]) -> None:
    result = process_orders_pure(sample_orders, min_total=0, discount=0.0, tax_rate=0.0)
    assert 3 not in [o["id"] for o in result["orders"]]
    assert [o["id"] for o in paid_orders(sample_orders)] == [1, 2, 4, 5]


def test_result_orders_are_new_objects(sample_orders: list[Order]) -> None:
    result = process_orders_pure(sample_orders, min_total=0, discount=0.0, tax_rate=0.0)
    for new_o in result["orders"]:
        assert all(new_o is not o for o in sample_orders)
    assert all("total" not in o for o in sample_orders)


def test_with_total_returns_new_dict() -> None:
    order: Order = {"id": 1, "items": [], "paid": True}
    new_order = with_total(order, 10.0)
    assert new_order == {"id": 1, "items": [], "paid": True, "total": 10.0}
    assert "total" not in order


def test_swapping_policies_changes_result(sample_orders: list[Order]) -> None:
    no_tax = make_processor(
        accept=min_total_filter(0),
        apply_discount=fixed_discount(1000),
        apply_tax=flat_tax(0.0),
    )
    assert no_tax(sample_orders)["revenue"] == 0.0


# ---------- Політики, compose, фабрики ----------


def test_discount_policies() -> None:
    assert percent_discount(0.25)(200) == pytest.approx(150)
    assert fixed_discount(30)(100) == 70
    assert fixed_discount(30)(10) == 0.0
    assert threshold_discount(100, 0.1)(50) == 50
    assert threshold_discount(100, 0.1)(200) == pytest.approx(180)
    assert flat_tax(0.2)(100) == pytest.approx(120)


def test_compose() -> None:
    coupon_then_percent = compose(percent_discount(0.1), fixed_discount(20))
    assert coupon_then_percent(120) == pytest.approx(90)
    assert compose(str, make_multiplier(3))(4) == "12"


def test_make_multiplier() -> None:
    double = make_multiplier(2)
    assert [double(x) for x in range(4)] == [0, 2, 4, 6]


def test_discount_items_no_mutation() -> None:
    items = [{"price": 100.0, "qty": 1}, {"price": 50.0, "qty": 2}]
    original = deepcopy(items)
    new_items = discount_items(items, 0.5)  # type: ignore[arg-type]
    assert items == original
    assert new_items == [{"price": 50.0, "qty": 1}, {"price": 25.0, "qty": 2}]


def test_stamp_total_with_injected_time() -> None:
    assert stamp_total(42.0, lambda: 1000.0) == (42.0, 1000.0)
