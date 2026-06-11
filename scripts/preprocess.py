#!/usr/bin/env python3
"""Clean dataset and split into train/test sets."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "datasets" / "raw" / "Crop_recommendation.csv"
PROCESSED_DIR = PROJECT_ROOT / "datasets" / "processed"


def preprocess(test_size: float = 0.2, random_state: int = 42) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(RAW_PATH)
    df = df.drop_duplicates().reset_index(drop=True)
    df.columns = [c.strip().lower() for c in df.columns]
    if "label" in df.columns:
        df["label"] = df["label"].str.strip().str.lower()

    train_df, test_df = train_test_split(
        df, test_size=test_size, random_state=random_state, stratify=df["label"]
    )
    train_df.to_csv(PROCESSED_DIR / "train.csv", index=False)
    test_df.to_csv(PROCESSED_DIR / "test.csv", index=False)
    df.to_csv(PROCESSED_DIR / "full.csv", index=False)
    print(f"Train: {len(train_df)}, Test: {len(test_df)}, Full: {len(df)}")


if __name__ == "__main__":
    preprocess()
