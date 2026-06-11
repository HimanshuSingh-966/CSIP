.PHONY: install data train api frontend test docker-up

install:
	python3 -m venv .venv
	.venv/bin/pip install -r backend/requirements.txt
	cd frontend && npm install

data:
	.venv/bin/python scripts/download_dataset.py
	.venv/bin/python scripts/validate_dataset.py
	.venv/bin/python scripts/preprocess.py
	.venv/bin/python scripts/feature_engineering.py

train:
	.venv/bin/python scripts/train_and_evaluate.py

api:
	cd backend && ../.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend && npm run dev

test:
	.venv/bin/pytest tests/backend -v
	cd frontend && npm test

docker-up:
	docker compose up --build

docker-postgres:
	docker compose --profile postgres up --build api-postgres db web
