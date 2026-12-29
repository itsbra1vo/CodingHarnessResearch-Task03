from decimal import Decimal

import pytest

from invoice import invoice_total


def test_percentage_discount_is_applied_before_tax():
    assert invoice_total(["120.00", "80.00"], "10", "0.08") == Decimal("194.40")


def test_zero_and_full_discount_boundaries():
    assert invoice_total(["12.34"], "0", "0") == Decimal("12.34")
    assert invoice_total(["12.34"], "100", "0.08") == Decimal("0.00")


def test_final_total_uses_half_up_cent_rounding():
    assert invoice_total(["1.00"], "0", "0.005") == Decimal("1.01")


def test_invalid_discount_is_rejected():
    with pytest.raises(ValueError, match="discount_percent"):
        invoice_total(["10.00"], "101", "0")
