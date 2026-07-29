# Mission Supply Risk

Mission Supply Risk is a small decision-support system for logistics teams. It estimates whether an inbound part will arrive late, flags unusual shipment behavior, and ranks open shortages by operational impact.

The project uses generated data only. It is a portfolio demonstration, not a production defense system, and it contains no sensitive or operational information.

## What it does

- generates repeatable synthetic shipment and inventory records
- trains and benchmarks logistic regression and random forest classifiers
- detects unusual shipment events with Isolation Forest
- combines delivery probability, inventory coverage, part criticality, and demand into a priority score
- serves results through a standard-library Python API
- includes a browser dashboard for reviewing risks and testing scenarios

## Why it matters

A delayed low-priority shipment and a delayed flight-critical component should not receive the same response. The scoring layer makes that distinction explicit and gives planners a ranked worklist with the factors behind each score.

## Architecture

```mermaid
flowchart TD
    A[Synthetic logistics records] --> B[Feature pipeline]
    B --> C[Delay classifier]
    B --> D[Anomaly detector]
    C --> E[Mission priority score]
    D --> E
    E --> F[Python API]
    F --> G[Operations dashboard]
```

## Run locally

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/train.py
python -m mission_supply.api
```

Open `http://localhost:8080`.

## Test

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /api/health` | Service status and model metadata |
| `GET /api/summary` | Portfolio-level risk counts and model metrics |
| `GET /api/shipments?limit=20` | Ranked shipment worklist |
| `POST /api/score` | Score a new logistics scenario |

Example:

```bash
curl -X POST http://localhost:8080/api/score \
  -H "Content-Type: application/json" \
  -d '{"distance_km":1800,"supplier_reliability":0.72,"weather_severity":0.6,"border_crossings":2,"inventory_days":3,"part_criticality":5,"demand_rate":18,"expedite":0}'
```

## Engineering notes

- Fixed random seeds make training and tests reproducible.
- The API validates ranges and rejects unexpected fields.
- Explanations report the strongest risk factors rather than presenting a probability without context.
- The model card documents intended use, limitations, and evaluation results.
- The repository intentionally excludes generated model binaries; `scripts/train.py` recreates them.

## Responsible use

This project is intended for logistics planning, resilience analysis, and engineering demonstrations. It should not be used for targeting, autonomous weapons, surveillance, or real operational decisions without domain validation, security review, and human oversight.
