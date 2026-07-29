from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd

from .config import ANOMALY_PATH, FEATURES, METRICS_PATH, MODEL_PATH
from .data import generate_shipments
from .model import feature_importance, train_models
from .scoring import explain, priority_score, risk_band, validate_payload


@dataclass
class RiskService:
    frame: pd.DataFrame
    model: object
    anomaly_model: object
    metrics: dict

    @classmethod
    def build(cls, rows: int = 1800, seed: int = 42) -> "RiskService":
        frame = generate_shipments(rows=rows, seed=seed)
        result = train_models(frame, seed=seed)
        return cls(frame, result.model, result.anomaly_model, result.metrics)

    @classmethod
    def load_or_build(cls) -> "RiskService":
        frame = generate_shipments()
        if MODEL_PATH.exists() and ANOMALY_PATH.exists() and METRICS_PATH.exists():
            return cls(
                frame,
                joblib.load(MODEL_PATH),
                joblib.load(ANOMALY_PATH),
                json.loads(METRICS_PATH.read_text()),
            )
        return cls.build()

    def ranked_shipments(self) -> pd.DataFrame:
        ranked = self.frame.copy()
        ranked["delay_probability"] = self.model.predict_proba(ranked[FEATURES])[:, 1]
        ranked["anomaly"] = self.anomaly_model.predict(ranked[FEATURES]) == -1
        ranked["priority_score"] = priority_score(ranked)
        ranked["risk_band"] = ranked["priority_score"].map(risk_band)
        ranked["drivers"] = ranked.apply(explain, axis=1)
        return ranked.sort_values("priority_score", ascending=False)

    def summary(self) -> dict:
        ranked = self.ranked_shipments()
        counts = ranked["risk_band"].value_counts().to_dict()
        return {
            "shipments": int(len(ranked)),
            "critical": int(counts.get("critical", 0)),
            "high": int(counts.get("high", 0)),
            "anomalies": int(ranked["anomaly"].sum()),
            "average_delay_probability": round(float(ranked["delay_probability"].mean()), 3),
            "model": self.metrics,
            "feature_importance": feature_importance(self.model),
        }

    def score(self, payload: dict) -> dict:
        clean = validate_payload(payload)
        row = pd.DataFrame([clean], columns=FEATURES)
        probability = float(self.model.predict_proba(row)[0, 1])
        anomaly = bool(self.anomaly_model.predict(row)[0] == -1)
        scored = row.assign(delay_probability=probability)
        priority = float(priority_score(scored).iloc[0])
        record = scored.iloc[0]
        return {
            "delay_probability": round(probability, 3),
            "priority_score": priority,
            "risk_band": risk_band(priority),
            "anomaly": anomaly,
            "drivers": explain(record),
        }

    def save(self, directory: Path) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, directory / MODEL_PATH.name)
        joblib.dump(self.anomaly_model, directory / ANOMALY_PATH.name)
        (directory / METRICS_PATH.name).write_text(json.dumps(self.metrics, indent=2) + "\n")
