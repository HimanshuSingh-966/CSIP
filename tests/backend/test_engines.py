import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.schemas.soil import SoilInput
from app.services.fertilizer_engine import FertilizerEngine
from app.services.rotation_engine import RotationEngine
from app.services.soil_health_engine import SoilHealthEngine


def _sample() -> SoilInput:
    return SoilInput(
        nitrogen=30,
        phosphorus=25,
        potassium=20,
        ph=5.2,
        humidity=35,
        temperature=28,
        rainfall=50,
    )


def test_fertilizer_deficient_n():
    result = FertilizerEngine().recommend(_sample())
    products = [r.product for r in result.recommendations]
    assert any("Urea" in p or "lime" in p.lower() or "Compost" in p for p in products)


def test_soil_health_low_score():
    health = SoilHealthEngine().assess(_sample())
    assert health.score < 70
    assert len(health.weaknesses) >= 1
    assert len(health.suggested_actions) >= 1


def test_rotation_after_rice():
    soil = _sample()
    soil.last_crop = "rice"
    rot = RotationEngine().suggest(soil, current_crop="rice")
    crops = [s.crop for s in rot.suggestions]
    assert "rice" not in crops
    assert len(rot.suggestions) >= 3
