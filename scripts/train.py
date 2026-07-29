#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mission_supply.config import ARTIFACT_DIR  # noqa: E402
from mission_supply.service import RiskService  # noqa: E402


def main() -> None:
    service = RiskService.build()
    service.save(ARTIFACT_DIR)
    print(json.dumps(service.metrics, indent=2))


if __name__ == "__main__":
    main()
