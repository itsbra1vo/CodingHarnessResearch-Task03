"""Per-turn usage records, cost estimation, and per-run summaries."""

from __future__ import annotations

from typing import Any

TOKEN_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
COST_KEYS = ("input_cost_usd", "estimated_cost_usd")
RATE_KEYS = ("input", "cache_write", "cache_read", "output")


def _hit_rate(tokens: dict[str, int]) -> float | None:
    prompt = sum(tokens[key] for key in TOKEN_KEYS[:3])
    return tokens["cache_read_input_tokens"] / prompt if prompt else None


def usage_record(usage: Any, latency_ms: float, prices: dict[str, float] | None = None) -> dict[str, Any]:
    """Read token counts from an API response. Cost is None when rates are unknown."""
    tokens = {key: int(getattr(usage, key, 0) or 0) for key in TOKEN_KEYS}
    input_cost = cost = None
    if prices:
        costs = [tokens[key] * prices[rate] / 1_000_000 for key, rate in zip(TOKEN_KEYS, RATE_KEYS)]
        input_cost, cost = round(sum(costs[:3]), 8), round(sum(costs), 8)
    return {**tokens, "latency_ms": round(latency_ms, 2), "cache_hit_rate": _hit_rate(tokens),
            "input_cost_usd": input_cost, "estimated_cost_usd": cost}


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Total a run. With no completed turn every value is None: not measured, not zero."""
    if not records:
        return dict.fromkeys((*TOKEN_KEYS, "latency_ms", "cache_hit_rate", *COST_KEYS))
    tokens = {key: sum(record[key] for record in records) for key in TOKEN_KEYS}
    costs = {key: [record[key] for record in records] for key in COST_KEYS}
    return {**tokens, "latency_ms": round(sum(record["latency_ms"] for record in records), 2),
            "cache_hit_rate": _hit_rate(tokens),
            **{key: None if None in values else round(sum(values), 8) for key, values in costs.items()}}
