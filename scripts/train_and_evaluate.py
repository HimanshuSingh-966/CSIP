#!/usr/bin/env python3
"""Train and compare crop classifiers; save best model."""

from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "datasets" / "processed"
MODELS_DIR = PROJECT_ROOT / "models"

FEATURE_COLUMNS = [
    "n",
    "p",
    "k",
    "temperature",
    "humidity",
    "ph",
    "rainfall",
    "npk_sum",
    "npk_ratio",
    "rainfall_per_temp",
    "temp_humidity_index",
    "ph_deviation",
]
TARGET = "label"


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    train_path = PROCESSED_DIR / "train_engineered.csv"
    test_path = PROCESSED_DIR / "test_engineered.csv"
    if not train_path.exists():
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "feature_engineering",
            PROJECT_ROOT / "scripts" / "feature_engineering.py",
        )
        fe_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fe_mod)
        engineer_features = fe_mod.engineer_features

        train_raw = pd.read_csv(PROCESSED_DIR / "train.csv")
        test_raw = pd.read_csv(PROCESSED_DIR / "test.csv")
        train_raw.columns = [c.strip().lower() for c in train_raw.columns]
        test_raw.columns = [c.strip().lower() for c in test_raw.columns]
        train_df = engineer_features(train_raw)
        test_df = engineer_features(test_raw)
    else:
        train_df = pd.read_csv(train_path)
        test_df = pd.read_csv(test_path)
    return train_df, test_df


def build_models() -> dict[str, Pipeline]:
    return {
        "decision_tree": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("clf", DecisionTreeClassifier(max_depth=12, random_state=42)),
            ]
        ),
        "knn": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("clf", KNeighborsClassifier(n_neighbors=5)),
            ]
        ),
        "random_forest": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    RandomForestClassifier(
                        n_estimators=200, max_depth=16, random_state=42, n_jobs=-1
                    ),
                ),
            ]
        ),
        "gradient_boosting": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    GradientBoostingClassifier(
                        n_estimators=150, max_depth=6, random_state=42
                    ),
                ),
            ]
        ),
    }


def main() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    train_df, test_df = load_data()

    X_train = train_df[FEATURE_COLUMNS].values
    y_train = train_df[TARGET].values
    X_test = test_df[FEATURE_COLUMNS].values
    y_test = test_df[TARGET].values

    results: dict[str, dict] = {}
    best_name = ""
    best_f1 = -1.0
    best_latency = float("inf")
    best_pipeline = None

    for name, pipeline in build_models().items():
        cv_scores = cross_val_score(
            pipeline, X_train, y_train, cv=5, scoring="f1_macro", n_jobs=-1
        )
        start = time.perf_counter()
        pipeline.fit(X_train, y_train)
        latency_ms = (time.perf_counter() - start) * 1000

        y_pred = pipeline.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average="macro")
        report = classification_report(y_test, y_pred, output_dict=True)

        results[name] = {
            "accuracy": round(acc, 4),
            "macro_f1": round(f1, 4),
            "cv_f1_mean": round(float(cv_scores.mean()), 4),
            "cv_f1_std": round(float(cv_scores.std()), 4),
            "train_latency_ms": round(latency_ms, 2),
            "classification_report": report,
        }
        print(f"{name}: acc={acc:.4f}, macro_f1={f1:.4f}, cv_f1={cv_scores.mean():.4f}")

        if f1 > best_f1 or (f1 == best_f1 and latency_ms < best_latency):
            best_f1 = f1
            best_latency = latency_ms
            best_name = name
            best_pipeline = pipeline

    assert best_pipeline is not None
    model_path = MODELS_DIR / "crop_classifier.joblib"
    joblib.dump(best_pipeline, model_path)

    metadata = {
        "best_model": best_name,
        "feature_columns": FEATURE_COLUMNS,
        "target": TARGET,
        "classes": sorted(train_df[TARGET].unique().tolist()),
        "metrics": results[best_name],
        "all_models": results,
    }
    metadata_path = MODELS_DIR / "metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2))

    report_md = MODELS_DIR / "evaluation_report.md"
    lines = [
        "# Crop Classifier Evaluation Report\n",
        f"**Best model:** {best_name}\n",
        f"**Macro F1:** {results[best_name]['macro_f1']}\n",
        f"**Accuracy:** {results[best_name]['accuracy']}\n\n",
        "## Model Comparison\n",
        "| Model | Accuracy | Macro F1 | CV F1 Mean |\n",
        "|-------|----------|----------|------------|\n",
    ]
    for name, m in results.items():
        marker = " **" if name == best_name else ""
        end = "**" if name == best_name else ""
        lines.append(
            f"| {marker}{name}{end} | {m['accuracy']} | {m['macro_f1']} | {m['cv_f1_mean']} |\n"
        )
    report_md.write_text("".join(lines))
    (MODELS_DIR / "evaluation_report.json").write_text(json.dumps(results, indent=2))

    print(f"\nBest model: {best_name} saved to {model_path}")


if __name__ == "__main__":
    main()
