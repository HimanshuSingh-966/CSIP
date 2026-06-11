import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

os.environ.setdefault("DATABASE_URL", f"sqlite:///{ROOT / 'data' / 'test.db'}")
os.environ.setdefault("MODEL_PATH", str(ROOT / "models" / "crop_classifier.joblib"))
os.environ.setdefault("MODEL_METADATA_PATH", str(ROOT / "models" / "metadata.json"))
os.environ.setdefault("FERTILIZER_RULES_PATH", str(ROOT / "data" / "fertilizer_rules.json"))
os.environ.setdefault("CROP_KNOWLEDGE_PATH", str(ROOT / "data" / "crop_knowledge.json"))


@pytest.fixture(scope="session")
def client():
    from app.db.base import Base
    from app.db.session import engine
    from app.main import app

    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c


@pytest.fixture
def sample_soil():
    return {
        "nitrogen": 90,
        "phosphorus": 42,
        "potassium": 43,
        "ph": 6.5,
        "humidity": 82,
        "temperature": 21,
        "rainfall": 203,
    }
