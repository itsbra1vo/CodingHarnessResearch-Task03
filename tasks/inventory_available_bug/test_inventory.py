from inventory import available_units


def test_subtracts_reserved_units():
    assert available_units(10, 3) == 7


def test_available_units_never_go_below_zero():
    assert available_units(2, 5) == 0
