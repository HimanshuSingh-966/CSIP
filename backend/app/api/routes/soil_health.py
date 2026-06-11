from fastapi import APIRouter

from app.schemas.soil import SoilHealthResponse, SoilInput
from app.services.soil_health_engine import SoilHealthEngine

router = APIRouter(tags=["soil-health"])
_engine: SoilHealthEngine | None = None


def get_engine() -> SoilHealthEngine:
    global _engine
    if _engine is None:
        _engine = SoilHealthEngine()
    return _engine


@router.post("/soil-health", response_model=SoilHealthResponse)
def assess_soil_health(soil: SoilInput) -> SoilHealthResponse:
    return get_engine().assess(soil)
