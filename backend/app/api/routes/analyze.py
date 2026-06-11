from fastapi import APIRouter, Depends
from app.schemas.soil import AnalyzeResponse, SoilInput
from app.services.analysis_service import AnalysisService

router = APIRouter(tags=["analyze"])
_service: AnalysisService | None = None


def get_service() -> AnalysisService:
    global _service
    if _service is None:
        _service = AnalysisService()
    return _service


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_soil(soil: SoilInput) -> AnalyzeResponse:
    return get_service().analyze(soil)
