"""Shared Decimal helpers for invoice calculations."""

from decimal import Decimal, ROUND_HALF_UP


CENT = Decimal("0.01")


def as_decimal(value: Decimal | str | int) -> Decimal:
    """Convert supported public inputs without introducing float artifacts."""
    if isinstance(value, float):
        raise TypeError("money values must be Decimal, str, or int")
    return value if isinstance(value, Decimal) else Decimal(value)


def round_money(value: Decimal) -> Decimal:
    """Round a monetary amount to cents using the invoice policy."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)
