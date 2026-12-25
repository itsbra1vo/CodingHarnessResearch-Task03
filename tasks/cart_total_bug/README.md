# Sample task: cart total

This project intentionally contains a bug in `cart_total`: it adds unit prices
but ignores quantities. The expected behavior is specified by
`test_cart_total_multiplies_price_by_quantity`.

Run the baseline test from this directory:

```powershell
python -m unittest -v
```

Expected baseline: one failure, where the function returns `3.75` instead of
`8.75`. Fix `cart_total` without changing the test.
