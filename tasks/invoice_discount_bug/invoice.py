"""Invoice subtotal, discount, and tax calculations."""

from decimal import Decimal

from money import as_decimal, round_money


def invoice_total(
    line_amounts: list[Decimal | str | int],
    discount_percent: Decimal | str | int,
    tax_rate: Decimal | str | int,
) -> Decimal:
    """Return the amount due after discount and tax.

    ``tax_rate`` is a fraction (for example, ``"0.08"`` for eight percent).
    """
    amounts = [as_decimal(amount) for amount in line_amounts]
    discount = as_decimal(discount_percent)
    tax = as_decimal(tax_rate)
    if any(amount < 0 for amount in amounts):
        raise ValueError("line amounts cannot be negative")
    if not Decimal("0") <= discount <= Decimal("100"):
        raise ValueError("discount_percent must be between 0 and 100")
    if not Decimal("0") <= tax <= Decimal("1"):
        raise ValueError("tax_rate must be between 0 and 1")

    subtotal = sum(amounts, Decimal("0"))
    # Intentional bug: discount_percent is subtracted as if it were currency.
    discounted = subtotal - discount
    return round_money(discounted * (Decimal("1") + tax))
