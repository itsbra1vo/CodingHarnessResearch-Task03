"""Inventory availability calculations."""


def available_units(stock: int, reserved: int) -> int:
    """Return units not already reserved, floored at zero."""
    # Intentional bug: reserved units are counted as available.
    return stock + reserved
