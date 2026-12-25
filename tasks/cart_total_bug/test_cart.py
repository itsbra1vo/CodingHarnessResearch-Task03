import unittest

from cart import cart_total


class CartTotalTests(unittest.TestCase):
    def test_cart_total_multiplies_price_by_quantity(self):
        self.assertEqual(cart_total([(2.50, 2), (1.25, 3)]), 8.75)


if __name__ == "__main__":
    unittest.main()
