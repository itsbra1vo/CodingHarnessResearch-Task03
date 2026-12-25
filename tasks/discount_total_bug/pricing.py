"""Discount calculations for a small checkout."""


def discounted_total(subtotal: float, discount_percent: float) -> float:
    """Return the subtotal after applying a percentage discount."""
    # Intentional bug: the discount is added instead of subtracted.
    return round(subtotal * (1 + discount_percent / 100), 2)
