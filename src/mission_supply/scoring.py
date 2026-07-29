from __future__ import annotations

import pandas as pd

from .config import FEATURES


def priority_score(frame: pd.DataFrame) -> pd.Series:
    """Combine likelihood and consequence into a transparent 0-100 score."""
    stock_pressure = (1 - (frame["inventory_days"] / 21).clip(0, 1))
    criticality = frame["part_criticality"] / 5
    demand_pressure = (frame["demand_rate"] / 35).clip(0, 1)
    score = (
        frame["delay_probability"] * 0.46
        + stock_pressure * 0.24
        + criticality * 0.20
        + demand_pressure * 0.10
    )
    return (score * 100).round(1).clip(0, 100)


def risk_band(score: float) -> str:
    if score >= 72:
        return "critical"
    if score >= 52:
        return "high"
    if score >= 32:
        return "guarded"
    return "low"


def explain(record: pd.Series) -> list[str]:
    factors: list[tuple[float, str]] = []
    factors.append(((1 - record["supplier_reliability"]) * 2, "supplier reliability"))
    factors.append((record["weather_severity"], "weather exposure"))
    factors.append((record["distance_km"] / 4200, "route distance"))
    factors.append((record["border_crossings"] / 3, "border complexity"))
    factors.append(((1 - min(record["inventory_days"] / 21, 1)) * 1.3, "low inventory coverage"))
    factors.append((record["part_criticality"] / 5, "part criticality"))
    return [label for _, label in sorted(factors, reverse=True)[:3]]


def validate_payload(payload: dict) -> dict[str, float]:
    expected = set(FEATURES)
    missing = expected - payload.keys()
    unknown = payload.keys() - expected
    if missing:
        raise ValueError(f"Missing fields: {', '.join(sorted(missing))}")
    if unknown:
        raise ValueError(f"Unexpected fields: {', '.join(sorted(unknown))}")

    values = {name: float(payload[name]) for name in FEATURES}
    bounds = {
        "distance_km": (0, 10000),
        "supplier_reliability": (0, 1),
        "weather_severity": (0, 1),
        "border_crossings": (0, 10),
        "inventory_days": (0, 365),
        "part_criticality": (1, 5),
        "demand_rate": (0, 10000),
        "expedite": (0, 1),
    }
    for name, value in values.items():
        low, high = bounds[name]
        if not low <= value <= high:
            raise ValueError(f"{name} must be between {low} and {high}")
    return values
