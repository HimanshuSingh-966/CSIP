from fastapi import APIRouter

from app.schemas.soil import FertilizerResponse, SoilInput
from app.services.fertilizer_engine import FertilizerEngine

router = APIRouter(tags=["fertilizer"])
_engine: FertilizerEngine | None = None


def get_engine() -> FertilizerEngine:
    global _engine
    if _engine is None:
        _engine = FertilizerEngine()
    return _engine


@router.post("/recommend-fertilizer", response_model=FertilizerResponse)
def recommend_fertilizer(soil: SoilInput) -> FertilizerResponse:
    return get_engine().recommend(soil)
