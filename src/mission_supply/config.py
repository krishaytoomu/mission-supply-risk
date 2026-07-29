from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARTIFACT_DIR = PROJECT_ROOT / "artifacts"
WEB_DIR = PROJECT_ROOT / "web"
MODEL_PATH = ARTIFACT_DIR / "delay_model.joblib"
ANOMALY_PATH = ARTIFACT_DIR / "anomaly_model.joblib"
METRICS_PATH = ARTIFACT_DIR / "metrics.json"

FEATURES = [
    "distance_km",
    "supplier_reliability",
    "weather_severity",
    "border_crossings",
    "inventory_days",
    "part_criticality",
    "demand_rate",
    "expedite",
]
