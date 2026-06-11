# Architecture

## Overview

The system follows a modular monorepo layout with clear separation between data/ML, backend services, and frontend UI.

```
┌─────────────┐     HTTP/JSON      ┌──────────────────────────────────┐
│   React UI  │ ◄────────────────► │         FastAPI Backend          │
└─────────────┘                    │  ┌────────────┐  ┌───────────────┐  │
                                   │  │ API Routes │→ │   Services    │  │
                                   │  └────────────┘  │ - CropML      │  │
                                   │                  │ - Fertilizer  │  │
                                   │                  │ - SoilHealth  │  │
                                   │                  │ - Rotation    │  │
                                   │                  │ - Reports     │  │
                                   │                  └───────────────┘  │
                                   │         │              │            │
                                   │         ▼              ▼            │
                                   │    SQLite/ORM    joblib + JSON KB   │
                                   └──────────────────────────────────┘
```

## Backend Layers

| Layer | Responsibility |
|-------|----------------|
| `api/routes` | HTTP handlers, validation via Pydantic |
| `schemas` | Request/response contracts |
| `services` | Business logic and ML inference |
| `models` | SQLAlchemy ORM (soil readings, sessions, users scaffold) |
| `db` | Engine and session management |

## ML Pipeline

1. Download → validate → preprocess → feature engineering
2. Train 4 sklearn models with cross-validation
3. Persist best pipeline (scaler + classifier) as joblib

## Rule Engines

Fertilizer and rotation engines use versioned JSON knowledge bases in `data/` for auditable, explainable recommendations without additional training data.

## Extension Points

- **PostgreSQL:** Set `DATABASE_URL=postgresql+psycopg2://...`
- **Historical tracking:** `soil_readings` table already stores inputs and scores
- **Authentication:** `users` table scaffold ready for future RBAC
