#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mission_supply.data import generate_shipments  # noqa: E402


def main() -> None:
    output = ROOT / "data" / "sample_shipments.csv"
    generate_shipments(rows=200, seed=7).to_csv(output, index=False)
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
