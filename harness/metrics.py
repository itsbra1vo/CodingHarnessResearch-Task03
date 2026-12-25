"""Usage normalization, cost estimation, and per-run summaries."""

from __future__ import annotations

from typing import Any


def usage_record(usage: Any, latency_ms: float, prices: dict[str, float] | None = None) -> dict[str, Any]:
    """Normalize Anthropic usage and estimate USD cost from per-million prices."""
    data = usage.model_dump() if hasattr(usage, "model_dump") else dict(usage)
    input_tokens = int(data.get("input_tokens", 0) or 0)
    cache_read = int(data.get("cache_read_input_tokens", 0) or 0)
    cache_write = int(data.get("cache_creation_input_tokens", 0) or 0)
    output_tokens = int(data.get("output_tokens", 0) or 0)
    # Cached reads and writes have separate rates. Missing rates yield unknown cost.
    rates = prices or {}
    required = ("input", "cache_read", "cache_write", "output")
    cost = None
    if all(key in rates for key in required):
        cost = sum(tokens * float(rates[key]) / 1_000_000 for key, tokens in (
            ("input", input_tokens), ("cache_read", cache_read),
            ("cache_write", cache_write), ("output", output_tokens),
        ))
    denominator = input_tokens + cache_read + cache_write
    return {
        "input_tokens": input_tokens,
        "cache_read_input_tokens": cache_read,
        "cache_creation_input_tokens": cache_write,
        "output_tokens": output_tokens,
        "latency_ms": round(latency_ms, 2),
        "cache_hit_rate": cache_read / denominator if denominator else 0.0,
        "estimated_cost_usd": round(cost, 8) if cost is not None else None,
    }


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    totals = {key: sum(int(item.get(key, 0) or 0) for item in records) for key in (
        "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens"
    )}
    denominator = totals["input_tokens"] + totals["cache_read_input_tokens"] + totals["cache_creation_input_tokens"]
    costs = [item["estimated_cost_usd"] for item in records if item.get("estimated_cost_usd") is not None]
    totals.update({
        "cache_hit_rate": totals["cache_read_input_tokens"] / denominator if denominator else 0.0,
        "latency_ms": round(sum(float(item.get("latency_ms", 0)) for item in records), 2),
        "estimated_cost_usd": round(sum(costs), 8) if costs else None,
    })
    if totals["cache_read_input_tokens"] == 0:
        if totals["cache_creation_input_tokens"] == 0:
            totals["cache_diagnostic"] = (
                "No cache read or write reported. Check model cache support, the stable prefix token minimum, "
                "and whether tools/system/project rules stay identical between requests."
            )
        else:
            totals["cache_diagnostic"] = (
                "Cache was written but not read. Check that the next request repeats the same stable prefix "
                "within the cache TTL and meets the model token minimum."
            )
    return totals
