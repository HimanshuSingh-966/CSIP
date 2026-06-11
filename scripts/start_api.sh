#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r backend/requirements.txt
fi

if [[ ! -f models/crop_classifier.joblib ]]; then
  echo "Training model..."
  .venv/bin/python scripts/preprocess.py
  .venv/bin/python scripts/feature_engineering.py
  .venv/bin/python scripts/train_and_evaluate.py
fi

echo "Starting API on http://localhost:8000"
cd backend
exec ../.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
