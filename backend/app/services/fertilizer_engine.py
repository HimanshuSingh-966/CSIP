from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from app.config import get_settings
from app.schemas.soil import FertilizerRecommendation, FertilizerResponse, SoilInput


@lru_cache
def _load_rules() -> dict:
    settings = get_settings()
    return json.loads(Path(settings.fertilizer_rules_path).read_text())


class FertilizerEngine:
    def __init__(self) -> None:
        self.rules = _load_rules()
        self.targets = self.rules["nutrient_targets"]
        self.products = self.rules["products"]

    def _nutrient_status(self, value: float, nutrient: str) -> str:
        t = self.targets[nutrient]
        if value < t["low"]:
            return "deficient"
        if value < t["optimal_min"]:
            return "low"
        if value > t["high"]:
            return "excessive"
        if value > t["optimal_max"]:
            return "high"
        return "optimal"

    def recommend(self, soil: SoilInput) -> FertilizerResponse:
        recommendations: list[FertilizerRecommendation] = []
        summary: dict[str, str] = {}

        n_status = self._nutrient_status(soil.nitrogen, "nitrogen")
        p_status = self._nutrient_status(soil.phosphorus, "phosphorus")
        k_status = self._nutrient_status(soil.potassium, "potassium")
        summary["nitrogen"] = n_status
        summary["phosphorus"] = p_status
        summary["potassium"] = k_status

        ph_bands = self.rules["ph_bands"]
        if soil.ph < ph_bands["acidic"]["max"]:
            rec = self._ph_recommendation("acidic", soil.ph)
            recommendations.append(rec)
        elif soil.ph < ph_bands["slightly_acidic"]["max"]:
            rec = self._ph_recommendation("slightly_acidic", soil.ph)
            recommendations.append(rec)
        elif soil.ph >= ph_bands["alkaline"]["min"]:
            rec = self._ph_recommendation("alkaline", soil.ph)
            recommendations.append(rec)

        if n_status in ("deficient", "low"):
            recommendations.append(self._product_rec("urea", soil.nitrogen, "nitrogen", n_status))
        if p_status in ("deficient", "low"):
            recommendations.append(self._product_rec("dap", soil.phosphorus, "phosphorus", p_status))
        if k_status in ("deficient", "low"):
            recommendations.append(self._product_rec("mop", soil.potassium, "potassium", k_status))

        if n_status == "optimal" and p_status == "optimal" and k_status == "optimal":
            recommendations.append(
                FertilizerRecommendation(
                    product=self.products["compost"]["name"],
                    type="organic",
                    reason="NPK levels are within optimal range; maintenance application recommended.",
                    expected_improvement="Sustains soil organic matter and microbial health for long-term fertility.",
                    application_notes=self.products["compost"]["application_notes"],
                )
            )
        elif len([r for r in recommendations if r.type == "chemical"]) >= 2:
            recommendations.append(
                FertilizerRecommendation(
                    product=self.products["npk_complex"]["name"],
                    type="chemical",
                    reason="Multiple nutrient deficiencies detected; balanced application may be efficient.",
                    expected_improvement="Addresses combined NPK gaps in a single application window.",
                    application_notes=self.products["npk_complex"]["application_notes"],
                )
            )

        humidity_bands = self.rules["humidity_bands"]
        if soil.humidity < humidity_bands["low"]["max"]:
            recommendations.append(
                FertilizerRecommendation(
                    product="Mulching + Drip Irrigation",
                    type="organic",
                    reason=f"Low humidity ({soil.humidity:.0f}%) increases moisture stress risk.",
                    expected_improvement="Reduces evaporation and stabilizes root-zone moisture for nutrient uptake.",
                    application_notes="Apply organic mulch 5-8 cm deep; schedule irrigation during early morning.",
                )
            )
        elif soil.humidity >= humidity_bands["high"]["min"]:
            recommendations.append(
                FertilizerRecommendation(
                    product=self.products["gypsum"]["name"],
                    type="amendment",
                    reason=humidity_bands["high"]["issue"],
                    expected_improvement="Improves soil structure and drainage, reducing waterlogging-related nutrient lockout.",
                    application_notes=self.products["gypsum"]["application_notes"],
                )
            )

        if not any(r.type == "organic" for r in recommendations):
            recommendations.append(
                FertilizerRecommendation(
                    product=self.products["vermicompost"]["name"],
                    type="organic",
                    reason="Organic amendment supports sustained nutrient release and soil biology.",
                    expected_improvement="Improves cation exchange capacity and buffers against chemical fertilizer shock.",
                    application_notes=self.products["vermicompost"]["application_notes"],
                )
            )

        seen = set()
        unique: list[FertilizerRecommendation] = []
        for r in recommendations:
            key = r.product
            if key not in seen:
                seen.add(key)
                unique.append(r)

        return FertilizerResponse(recommendations=unique[:6], nutrient_summary=summary)

    def _ph_recommendation(self, band: str, ph: float) -> FertilizerRecommendation:
        info = self.rules["ph_bands"][band]
        if band in ("acidic", "slightly_acidic"):
            prod = self.products["agricultural_lime"]
            return FertilizerRecommendation(
                product=prod["name"],
                type="amendment",
                reason=f"Soil pH {ph:.1f} is {band.replace('_', ' ')}; limits nutrient availability.",
                expected_improvement="Raises pH toward 6.0-7.0, unlocking phosphorus and micronutrients.",
                application_notes=info["action"],
            )
        prod = self.products["elemental_sulfur"]
        return FertilizerRecommendation(
            product=prod["name"],
            type="amendment",
            reason=f"Soil pH {ph:.1f} is alkaline; may cause micronutrient deficiencies.",
            expected_improvement="Gradually lowers pH, improving iron and zinc availability.",
            application_notes=info["action"],
        )

    def _product_rec(
        self, key: str, current: float, nutrient: str, status: str
    ) -> FertilizerRecommendation:
        prod = self.products[key]
        target = self.targets[nutrient]
        gap = target["optimal_min"] - current
        return FertilizerRecommendation(
            product=prod["name"],
            type=prod["type"],
            reason=f"{nutrient.capitalize()} is {status} (current: {current:.0f}, target min: {target['optimal_min']}).",
            expected_improvement=(
                f"Expected to raise {nutrient} by ~{max(gap, 10):.0f} units over 1-2 growing cycles "
                f"with proper application."
            ),
            application_notes=prod["application_notes"],
        )
