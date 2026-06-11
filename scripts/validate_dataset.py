#!/usr/bin/env python3
"""Validate crop recommendation dataset schema and ranges."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATH = PROJECT_ROOT / "datasets" / "raw" / "Crop_recommendation.csv"

REQUIRED_COLUMNS = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall", "label"]
RANGES = {
    "N": (0, 140),
    "P": (0, 145),
    "K": (0, 205),
    "temperature": (-5, 55),
    "humidity": (0, 100),
    "ph": (0, 14),
    "rainfall": (0, 500),
}


def validate(path: Path = DEFAULT_PATH) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    df = pd.read_csv(path)
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if df.duplicated().any():
        dup_count = int(df.duplicated().sum())
        print(f"Warning: {dup_count} duplicate rows found")

    for col, (lo, hi) in RANGES.items():
        if df[col].min() < lo or df[col].max() > hi:
            raise ValueError(
                f"Column {col} out of range [{lo}, {hi}]: "
                f"min={df[col].min()}, max={df[col].max()}"
            )

    labels = df["label"].nunique()
    print(f"Validation passed: {len(df)} rows, {labels} crop classes")
    print(f"Classes: {sorted(df['label'].unique())}")


if __name__ == "__main__":
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PATH
    validate(p)
