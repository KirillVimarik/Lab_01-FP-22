# Лабораторна робота №1. Основи функціонального програмування у Python

**Варіант 1 — Обробка замовлень інтернет-магазину**

- **Вхідні дані:** замовлення з товарами (ціна, кількість) та ознакою оплати.
- **Завдання:** відібрати оплачені замовлення, обчислити суму, знижку і податок.
- **Функціональні вимоги:** політики знижки, податку та фільтра передаються через `typing.Callable`;
  результат складається з нових записів, вхідні дані не змінюються.

## Структура

```
lab1/
├── main.py            # точка входу
├── core.py            # ЧИСТЕ ядро: жодного I/O, глобалів і мутацій
├── app.py             # оболонка побічних ефектів (дані, print, time)
├── tests/
│   ├── conftest.py
│   └── test_core.py   # pytest-тести
├── requirements.txt   # pytest, mypy, black, ruff
├── pyproject.toml     # налаштування black/ruff/mypy
└── README.md
```

## Що зроблено

**Завдання 1 (функціональний стиль).** Стартовий `process_orders` переписано як
`process_orders_pure(orders, *, min_total, discount, tax_rate)`:
- глобал `TAX_RATE` замінено явним параметром `tax_rate`;
- `print` винесено в `app.render_report`;
- замість `o["total"] = ...` функція `with_total` повертає **новий** словник;
- цикли з накопиченням замінено на list comprehension і `sum`.

Чисті функції предметної області: `item_cost`, `order_subtotal`, `is_paid`,
`paid_orders`, `with_total`.

**Завдання 2 (`typing.Callable`).** Типи політик `FilterFn`, `DiscountFn` і `TaxFn`.
Фабрика `make_processor(accept=..., apply_discount=..., apply_tax=...)` повертає налаштований
обробник. Фабрики політик: `min_total_filter`, `percent_discount`, `fixed_discount`
(купон), `threshold_discount` і `flat_tax`.

**Завдання 3 (ізоляція ефектів).** Увесь вивід зосереджено в `render_report`.
Час передається ззовні через `NowFn` у `stamp_total(total, now)`.

**Додаткові вправи.** `compose`, `make_multiplier`, а також `discount_items`/`apply_to_items`
(новий список через `map` замість мутації). Знижку в `app.py` складено з двох функцій:
`compose(percent_discount(0.05), fixed_discount(15))`.

## Запуск

```powershell
pip install -r requirements.txt
python main.py
```

## Перевірки

```powershell
python -m pytest -v
python -m mypy core.py app.py main.py tests
python -m ruff check .
python -m black --check .
```
