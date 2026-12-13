"""Розрахунок вартості замовлення зі знижками та доставкою."""

BULK_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05
LOWER_DISCOUNT_THRESHOLD = 500
UPPER_DISCOUNT_THRESHOLD = 1000
# Перевіряємо пороги від вищого до нижчого й беремо першу відповідну ставку.
CUSTOMER_DISCOUNTS = {
    "regular": ((UPPER_DISCOUNT_THRESHOLD, 0.10), (LOWER_DISCOUNT_THRESHOLD, 0.05)),
    "vip": ((UPPER_DISCOUNT_THRESHOLD, 0.15), (LOWER_DISCOUNT_THRESHOLD, 0.10)),
    "staff": ((UPPER_DISCOUNT_THRESHOLD, 0.20), (LOWER_DISCOUNT_THRESHOLD, 0.15)),
}

WELCOME_DISCOUNT_RATE = 0.05
SPRING_THRESHOLD = 300
SPRING_DISCOUNT_AMOUNT = 50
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
            line -= line * BULK_DISCOUNT_RATE
        total += line
    return total


def _apply_customer_discount(total, customer_type):
    try:
        tiers = CUSTOMER_DISCOUNTS.get(customer_type, ())
    except TypeError:
        # Нехешовані значення, як і решта невідомих типів клієнта, не дають знижки.
        return total
    for threshold, rate in tiers:
        if total > threshold:
            return total - total * rate
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT_RATE
    if promo_code == "SPRING" and total > SPRING_THRESHOLD:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _delivery_cost(total, region):
    """Для international та всіх невідомих регіонів діє міжнародний тариф."""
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
