from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from app.config import get_settings
from app.schemas.soil import CropRotationResponse, RotationSuggestion, SoilInput


@lru_cache
def _load_knowledge() -> dict:
    settings = get_settings()
    return json.loads(Path(settings.crop_knowledge_path).read_text())


class RotationEngine:
    def __init__(self) -> None:
        self.knowledge = _load_knowledge()
        self.crops = self.knowledge["crops"]
        self.legumes = set(self.knowledge["legume_bonus_crops"])
        self.n_depleting = set(self.knowledge["n_depleting_crops"])

    def suggest(self, soil: SoilInput, current_crop: str | None = None) -> CropRotationResponse:
        current = (current_crop or "").strip().lower()
        if not current or current not in self.crops:
            current = "rice"

        current_info = self.crops[current]
        principles: list[str] = []
        candidates: dict[str, float] = {}

        for crop_name, info in self.crops.items():
            if crop_name == current:
                continue
            score = 0.0

            if crop_name in current_info.get("good_follow_crops", []):
                score += 40
                principles.append(f"Known good follow crop after {current}")

            if current in self.n_depleting and crop_name in self.legumes:
                score += 35
                principles.append("Legume after N-depleting crop restores soil nitrogen")

            if info["family"] != current_info["family"]:
                score += 15
            else:
                score -= 10

            if info["water_need"] == "low" and soil.rainfall < 100:
                score += 15
            elif info["water_need"] == "high" and soil.rainfall > 150:
                score += 15

            if info["pest_risk"] == "low":
                score += 10

            if info["nutrient_demand"] != current_info["nutrient_demand"]:
                score += 10

            candidates[crop_name] = score

        sorted_crops = sorted(candidates.items(), key=lambda x: x[1], reverse=True)
        unique_principles = list(dict.fromkeys(principles))[:4]
        if not unique_principles:
            unique_principles = [
                "Rotate families to break pest cycles",
                "Alternate nutrient demands to balance soil fertility",
            ]

        suggestions: list[RotationSuggestion] = []
        for i, (crop, score) in enumerate(sorted_crops[:5]):
            info = self.crops[crop]
            rationale = self._build_rationale(current, crop, info, score)
            suggestions.append(
                RotationSuggestion(crop=crop, rationale=rationale, priority=i + 1)
            )

        return CropRotationResponse(
            suggestions=suggestions,
            principles_applied=unique_principles,
        )

    def _build_rationale(self, current: str, candidate: str, info: dict, score: float) -> str:
        parts = [f"Score {score:.0f}/100 for rotation after {current}."]
        if candidate in self.legumes and current in self.n_depleting:
            parts.append("Legume crop fixes atmospheric nitrogen for following cereals.")
        if info["family"] != self.crops[current]["family"]:
            parts.append(f"Different family ({info['family']}) reduces shared pest pressure.")
        if info["water_need"] == "low":
            parts.append("Lower water requirement diversifies field management.")
        elif info["water_need"] == "high":
            parts.append("Higher water need suits irrigated rotation slots.")
        return " ".join(parts)
