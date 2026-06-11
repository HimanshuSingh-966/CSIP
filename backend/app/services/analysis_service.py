from __future__ import annotations

import json

from app.schemas.soil import AnalyzeResponse, SoilInput
from app.services.crop_ml import CropMLService
from app.services.fertilizer_engine import FertilizerEngine
from app.services.rotation_engine import RotationEngine
from app.services.soil_health_engine import SoilHealthEngine


class AnalysisService:
    def __init__(self) -> None:
        self.crop_ml = CropMLService()
        self.fertilizer = FertilizerEngine()
        self.soil_health = SoilHealthEngine()
        self.rotation = RotationEngine()

    def analyze(self, soil: SoilInput) -> AnalyzeResponse:
        crop_pred = self.crop_ml.predict_top_k(soil)
        fertilizer = self.fertilizer.recommend(soil)
        health = self.soil_health.assess(soil)
        last_crop = soil.last_crop or crop_pred.predictions[0].crop
        rotation = self.rotation.suggest(soil, current_crop=last_crop)

        return AnalyzeResponse(
            soil_input=soil,
            crop_prediction=crop_pred,
            fertilizer=fertilizer,
            soil_health=health,
            crop_rotation=rotation,
            session_id=None,
        )
