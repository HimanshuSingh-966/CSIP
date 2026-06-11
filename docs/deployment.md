# Deployment Guide

## Local Development

1. Copy `.env.example` to `.env` (optional; defaults work for SQLite).
2. `make install && make data && make train`
3. `make api` and `make frontend` in separate terminals.

## Docker Compose

```bash
docker compose up --build
```

Services:

- **api** — port 8000, SQLite volume at `/app/data`
- **web** — port 80, nginx proxies `/api/` to backend

## PostgreSQL Migration

1. Start Postgres and set:

   ```
   DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/crop_soil
   ```

2. Tables are created on startup via `Base.metadata.create_all`.
3. For production, add Alembic migrations for schema versioning.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| DATABASE_URL | sqlite path | SQLAlchemy connection string |
| CORS_ORIGINS | localhost:5173 | Comma-separated allowed origins |
| MODEL_PATH | models/crop_classifier.joblib | Trained classifier |
| VITE_API_URL | (empty in Docker) | Frontend API base URL |

## Production Checklist

- [ ] Use PostgreSQL instead of SQLite
- [ ] Set strong CORS origins
- [ ] Run `make train` in CI and artifact models
- [ ] Enable HTTPS reverse proxy
- [ ] Monitor `/api/v1/health`
