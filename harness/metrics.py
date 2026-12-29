"""Per-turn usage records, cost estimation, and per-run summaries."""

from __future__ import annotations

from typing import Any

TOKEN_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
RATE_KEYS = ("input", "cache_write", "cache_read", "output")


def _hit_rate(tokens: dict[str, int]) -> float | None:
    prompt = sum(tokens[key] for key in TOKEN_KEYS[:3])
    return tokens["cache_read_input_tokens"] / prompt if prompt else None


def usage_record(usage: Any, latency_ms: float, prices: dict[str, float] | None = None) -> dict[str, Any]:
    """Read token counts from an API response. Cost is None when rates are unknown."""
    tokens = {key: int(getattr(usage, key, 0) or 0) for key in TOKEN_KEYS}
    cost = None
    if prices:
        cost = round(sum(tokens[key] * prices[rate] for key, rate in zip(TOKEN_KEYS, RATE_KEYS)) / 1_000_000, 8)
    return {**tokens, "latency_ms": round(latency_ms, 2), "cache_hit_rate": _hit_rate(tokens),
            "estimated_cost_usd": cost}


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Total a run. With no completed turn every value is None: not measured, not zero."""
    if not records:
        return dict.fromkeys((*TOKEN_KEYS, "latency_ms", "cache_hit_rate", "estimated_cost_usd"))
    tokens = {key: sum(record[key] for record in records) for key in TOKEN_KEYS}
    costs = [record["estimated_cost_usd"] for record in records]
    return {**tokens, "latency_ms": round(sum(record["latency_ms"] for record in records), 2),
            "cache_hit_rate": _hit_rate(tokens),
            "estimated_cost_usd": None if None in costs else round(sum(costs), 8)}
