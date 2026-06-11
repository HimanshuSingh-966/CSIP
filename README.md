# CSIP

AI-powered agricultural decision-support platform for crop selection, fertilizer recommendations, soil health assessment, and crop rotation planning.

## Features

- **Crop prediction** — Random Forest classifier (99%+ accuracy on test set) with top-3 crops and explanations
- **Fertilizer engine** — Rule-based chemical, organic, and amendment recommendations
- **Soil health score** — 0–100 composite index with strengths, weaknesses, and actions
- **Crop rotation** — Knowledge-graph rotation suggestions
- **PDF reports** — Downloadable analysis summary
- **Modern UI** — React + Tailwind, dark/light mode, responsive charts

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+

### Setup

```bash
make install
make data
make train
```

### Run locally

Terminal 1 — API:

```bash
./scripts/start_api.sh
# or: make api
```

Terminal 2 — Frontend:

```bash
./scripts/start_frontend.sh
# or: cd frontend && npm run dev
```

Open http://localhost:5173

### Docker

```bash
docker compose up --build
```

- API: http://localhost:8000/docs
- UI: http://localhost:80

### Tests

```bash
make test
```

## Project Structure

| Path | Description |
|------|-------------|
| `backend/` | FastAPI application |
| `frontend/` | React + Vite dashboard |
| `scripts/` | Data pipeline and ML training |
| `models/` | Trained classifier and evaluation reports |
| `data/` | Fertilizer rules and crop knowledge JSON |
| `datasets/` | Raw and processed CSV data |
| `docs/` | Architecture, API, and deployment guides |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/predict-crop` | Top 3 crop predictions |
| POST | `/api/v1/recommend-fertilizer` | Fertilizer recommendations |
| POST | `/api/v1/soil-health` | Soil health assessment |
| POST | `/api/v1/crop-rotation` | Rotation suggestions |
| POST | `/api/v1/analyze` | Full analysis (persisted) |
| POST | `/api/v1/reports/generate` | PDF report download |

See [docs/api.md](docs/api.md) for request/response examples.

## License

Dataset sourced from public crop recommendation research (see [datasets/README.md](datasets/README.md)).
