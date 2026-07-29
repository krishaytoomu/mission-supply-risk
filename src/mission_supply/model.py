from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import FEATURES


@dataclass
class TrainingResult:
    model: RandomForestClassifier
    anomaly_model: IsolationForest
    metrics: dict[str, float | str]


def train_models(frame: pd.DataFrame, seed: int = 42) -> TrainingResult:
    x_train, x_test, y_train, y_test = train_test_split(
        frame[FEATURES],
        frame["delayed"],
        test_size=0.25,
        random_state=seed,
        stratify=frame["delayed"],
    )

    candidates = {
        "logistic_regression": Pipeline(
            [
                ("scale", StandardScaler()),
                ("model", LogisticRegression(max_iter=1000, random_state=seed)),
            ]
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=240,
            max_depth=10,
            min_samples_leaf=4,
            class_weight="balanced",
            random_state=seed,
            n_jobs=-1,
        ),
    }

    scored: dict[str, tuple[object, float]] = {}
    for name, model in candidates.items():
        model.fit(x_train, y_train)
        probability = model.predict_proba(x_test)[:, 1]
        scored[name] = (model, float(roc_auc_score(y_test, probability)))

    winner_name = max(scored, key=lambda name: scored[name][1])
    winner = scored[winner_name][0]
    probability = winner.predict_proba(x_test)[:, 1]
    prediction = (probability >= 0.5).astype(int)

    anomaly_model = IsolationForest(
        n_estimators=180,
        contamination=0.04,
        random_state=seed,
        n_jobs=-1,
    )
    anomaly_model.fit(frame[FEATURES])

    metrics: dict[str, float | str] = {
        "selected_model": winner_name,
        "roc_auc": round(float(roc_auc_score(y_test, probability)), 4),
        "precision": round(float(precision_score(y_test, prediction)), 4),
        "recall": round(float(recall_score(y_test, prediction)), 4),
        "f1": round(float(f1_score(y_test, prediction)), 4),
        "test_rows": int(len(y_test)),
    }
    return TrainingResult(winner, anomaly_model, metrics)


def feature_importance(model: object) -> dict[str, float]:
    if hasattr(model, "feature_importances_"):
        values = model.feature_importances_
    elif hasattr(model, "named_steps") and hasattr(model.named_steps["model"], "coef_"):
        values = np.abs(model.named_steps["model"].coef_[0])
        values = values / values.sum()
    else:
        return {}
    pairs = zip(FEATURES, values, strict=True)
    return {
        name: round(float(value), 4)
        for name, value in sorted(pairs, key=lambda item: item[1], reverse=True)
    }
