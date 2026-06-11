from fastapi import APIRouter

from app.schemas.soil import CropPredictionResponse, SoilInput
from app.services.crop_ml import CropMLService

router = APIRouter(tags=["crop"])
_service: CropMLService | None = None


def get_service() -> CropMLService:
    global _service
    if _service is None:
        _service = CropMLService()
    return _service


@router.post("/predict-crop", response_model=CropPredictionResponse)
def predict_crop(soil: SoilInput) -> CropPredictionResponse:
    return get_service().predict_top_k(soil)
