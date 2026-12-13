import pytest

from legacy.pricing import calculate_order_total


def test_empty_order_has_no_local_charge():
    assert calculate_order_total([], "regular", None, "local") == 0


@pytest.mark.parametrize(("price", "quantity"), [(30, 0), (30, -1), (-10, 2), (-10, -2)])
def test_invalid_lines_do_not_change_the_subtotal(price, quantity):
    items = [{"price": 100, "quantity": 1}, {"price": price, "quantity": quantity}]
    assert calculate_order_total(items, "regular", None, "local") == 100


@pytest.mark.parametrize(("quantity", "expected"), [(1, 20), (9, 180), (10, 190), (11, 209)])
def test_bulk_discount_starts_at_ten_units(quantity, expected):
    items = [{"price": 20, "quantity": quantity}]
    assert calculate_order_total(items, "regular", None, "local") == expected


def test_quantities_from_separate_lines_do_not_combine_for_bulk_discount():
    items = [{"price": 20, "quantity": 5}, {"price": 30, "quantity": 5}]
    assert calculate_order_total(items, "regular", None, "local") == 250


@pytest.mark.parametrize(
    ("customer", "subtotal", "expected"),
    [
        ("regular", 500, 500),
        ("regular", 501, 475.95),
        ("regular", 1000, 950),
        ("regular", 1001, 900.90),
        ("vip", 500, 500),
        ("vip", 600, 540),
        ("vip", 1000, 900),
        ("vip", 1200, 1020),
        ("staff", 500, 500),
        ("staff", 600, 510),
        ("staff", 1000, 850),
        ("staff", 1200, 960),
        ("guest", 1200, 1200),
    ],
)
def test_customer_discount_requires_exceeding_the_threshold(customer, subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]
    assert calculate_order_total(items, customer, None, "local") == expected


def test_bulk_discount_can_drop_subtotal_below_customer_threshold():
    items = [{"price": 52, "quantity": 10}]
    assert calculate_order_total(items, "regular", None, "local") == 494


@pytest.mark.parametrize(
    ("promo", "subtotal", "expected"),
    [
        ("WELCOME", 200, 190),
        ("SPRING", 299, 299),
        ("SPRING", 300, 300),
        ("SPRING", 301, 251),
        ("UNKNOWN", 400, 400),
    ],
)
def test_promo_amount_and_eligibility(promo, subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]
    assert calculate_order_total(items, "regular", promo, "local") == expected


@pytest.mark.parametrize(
    ("region", "subtotal", "expected"),
    [
        ("national", 799, 859),
        ("national", 800, 860),
        ("national", 801, 801),
        ("international", 799, 949),
        ("international", 800, 950),
        ("international", 801, 901),
        ("other", 801, 901),
    ],
)
def test_delivery_tariff_depends_on_final_subtotal(region, subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, region) == expected


def test_delivery_uses_subtotal_after_customer_discount_and_promo():
    items = [{"price": 850, "quantity": 1}]
    # 850 → 807.50 після знижки → 757.50 після SPRING → 817.50 з доставкою.
    assert calculate_order_total(items, "regular", "SPRING", "national") == 817.50


def test_welcome_stacks_with_customer_discount():
    items = [{"price": 600, "quantity": 1}]
    assert calculate_order_total(items, "vip", "WELCOME", "local") == 513


def test_rounding_happens_after_summing_lines():
    items = [{"price": 1.234, "quantity": 1}, {"price": 2.234, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 3.47
