from __future__ import annotations

import numpy as np
import pandas as pd

PART_GROUPS = ("avionics", "power", "communications", "mobility", "medical")
SUPPLIERS = ("Northstar", "Keystone", "Ridgeway", "Atlas", "Meridian")


def generate_shipments(rows: int = 1800, seed: int = 42) -> pd.DataFrame:
    """Generate realistic but entirely fictional logistics records."""
    rng = np.random.default_rng(seed)
    distance = rng.gamma(2.4, 520, rows).clip(40, 4200)
    reliability = rng.beta(8, 2, rows).clip(0.45, 0.995)
    weather = rng.beta(1.8, 4.5, rows)
    borders = rng.choice([0, 1, 2, 3], rows, p=[0.51, 0.31, 0.14, 0.04])
    inventory = rng.gamma(2.2, 4.2, rows).clip(0, 35)
    criticality = rng.integers(1, 6, rows)
    demand = rng.gamma(2.2, 5.0, rows).clip(0.5, 45)
    expedite = rng.binomial(1, 0.2, rows)

    delay_logit = (
        -3.6
        + distance / 1000
        + (1 - reliability) * 8.0
        + weather * 4.0
        + borders * 0.70
        - expedite * 1.0
        + rng.normal(0, 0.35, rows)
    )
    delay_probability = 1 / (1 + np.exp(-delay_logit))
    delayed = rng.binomial(1, delay_probability)

    return pd.DataFrame(
        {
            "shipment_id": [f"MSR-{10000 + i}" for i in range(rows)],
            "part_group": rng.choice(PART_GROUPS, rows),
            "supplier": rng.choice(SUPPLIERS, rows),
            "distance_km": distance.round(0),
            "supplier_reliability": reliability.round(3),
            "weather_severity": weather.round(3),
            "border_crossings": borders,
            "inventory_days": inventory.round(1),
            "part_criticality": criticality,
            "demand_rate": demand.round(1),
            "expedite": expedite,
            "delayed": delayed,
        }
    )
