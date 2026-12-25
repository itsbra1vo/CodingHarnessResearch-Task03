from pricing import discounted_total


def test_applies_percentage_discount():
    assert discounted_total(100, 15) == 85


def test_rounds_discounted_total_to_cents():
    assert discounted_total(19.99, 12.5) == 17.49
