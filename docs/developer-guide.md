# Developer Guide

## Adding Fertilizer Rules

Edit `data/fertilizer_rules.json`:

- Adjust `nutrient_targets` thresholds
- Add products under `products` with NPK and application notes

No code changes required unless new rule types are needed.

## Adding Crop Rotation Knowledge

Edit `data/crop_knowledge.json`:

- Add crop entries with `family`, `nitrogen_fixer`, `nutrient_demand`, `water_need`, `good_follow_crops`

## Retraining the Model

```bash
make data
make train
```

Restart the API to reload the joblib artifact (services cache on first request).

## Running Tests

```bash
.venv/bin/pytest tests/backend -v
cd frontend && npm test
```

## Code Conventions

- Pydantic schemas in `backend/app/schemas/`
- One service class per engine in `backend/app/services/`
- API routes stay thin; delegate to services
- Frontend types mirror backend schemas in `frontend/src/types/api.ts`

## Skills

Project uses Cursor agent skills from skills.sh (find-skills, React best practices, TDD). Install with:

```bash
npx skills add vercel-labs/agent-skills --skill vercel-react-best-practices -y -a cursor
```
