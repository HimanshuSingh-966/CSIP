from fastapi import APIRouter

from app.schemas.soil import CropRotationResponse, SoilInput
from app.services.rotation_engine import RotationEngine

router = APIRouter(tags=["rotation"])
_engine: RotationEngine | None = None


def get_engine() -> RotationEngine:
    global _engine
    if _engine is None:
        _engine = RotationEngine()
    return _engine


@router.post("/crop-rotation", response_model=CropRotationResponse)
def crop_rotation(soil: SoilInput) -> CropRotationResponse:
    current = soil.last_crop
    return get_engine().suggest(soil, current_crop=current)
