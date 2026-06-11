#!/usr/bin/env python3
"""Add derived features to processed datasets."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "datasets" / "processed"

BASE_FEATURES = ["n", "p", "k", "temperature", "humidity", "ph", "rainfall"]


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["npk_sum"] = out["n"] + out["p"] + out["k"]
    out["npk_ratio"] = out["n"] / (out["p"] + out["k"] + 1e-6)
    out["rainfall_per_temp"] = out["rainfall"] / (out["temperature"] + 1e-6)
    out["temp_humidity_index"] = out["temperature"] * out["humidity"] / 100.0
    out["ph_deviation"] = (out["ph"] - 6.5).abs()
    return out


def run() -> None:
    for name in ("train.csv", "test.csv", "full.csv"):
        path = PROCESSED_DIR / name
        if not path.exists():
            continue
        df = pd.read_csv(path)
        df.columns = [c.strip().lower() for c in df.columns]
        engineered = engineer_features(df)
        out_path = PROCESSED_DIR / name.replace(".csv", "_engineered.csv")
        engineered.to_csv(out_path, index=False)
        print(f"Wrote {out_path} with columns: {list(engineered.columns)}")


if __name__ == "__main__":
    run()
