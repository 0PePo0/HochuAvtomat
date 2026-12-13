"""Розрахунок вартості замовлення зі знижками та доставкою."""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05
LOWER_DISCOUNT_THRESHOLD = 500
UPPER_DISCOUNT_THRESHOLD = 1000
# Для кожного типу клієнта вказано ставки понад нижній і верхній пороги.
CUSTOMER_DISCOUNTS = {
    "regular": (0.05, 0.10),
    "vip": (0.10, 0.15),
    "staff": (0.15, 0.20),
}

WELCOME_DISCOUNT = 0.05
SPRING_THRESHOLD = 300
SPRING_DISCOUNT = 50
DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
REDUCED_INTERNATIONAL_DELIVERY = 100


def _items_total(items):
    total = 0
    for item in items:
        quantity = item["quantity"]
        if not (quantity > 0 and item["price"] > 0):
            continue
        line = item["price"] * quantity
        if quantity >= BULK_QUANTITY:
            line -= line * BULK_DISCOUNT
        total += line
    return total


def _apply_customer_discount(total, customer_type):
    if not isinstance(customer_type, str):
        return total
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total
    lower_rate, upper_rate = rates
    if total > UPPER_DISCOUNT_THRESHOLD:
        return total - total * upper_rate
    if total > LOWER_DISCOUNT_THRESHOLD:
        return total - total * lower_rate
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_THRESHOLD:
        return total - SPRING_DISCOUNT
    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > DELIVERY_THRESHOLD else NATIONAL_DELIVERY
    if total > DELIVERY_THRESHOLD:
        return REDUCED_INTERNATIONAL_DELIVERY
    return INTERNATIONAL_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    total = _items_total(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total += _delivery_cost(total, region)
    return round(max(total, 0), 2)
