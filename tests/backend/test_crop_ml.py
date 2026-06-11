import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.schemas.soil import SoilInput
from app.services.crop_ml import CropMLService


def test_predict_top_k():
    service = CropMLService()
    soil = SoilInput(
        nitrogen=90,
        phosphorus=42,
        potassium=43,
        ph=6.5,
        humidity=82,
        temperature=21,
        rainfall=203,
    )
    result = service.predict_top_k(soil, k=3)
    assert len(result.predictions) == 3
    assert all(0 < p.confidence <= 1 for p in result.predictions)
    assert result.predictions[0].crop == "rice"
