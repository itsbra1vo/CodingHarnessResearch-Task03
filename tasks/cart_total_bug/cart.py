"""Tiny shopping cart used by the sample task."""


def cart_total(items: list[tuple[float, int]]) -> float:
    """Return the sum of each item's unit price times its quantity."""
    # Intentional bug: quantity is ignored. The sample task asks an agent to fix it.
    return round(sum(price for price, _quantity in items), 2)
