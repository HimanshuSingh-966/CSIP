from __future__ import annotations

from app.schemas.soil import NutrientAnalysis, SoilHealthResponse, SoilInput


class SoilHealthEngine:
    """Computes soil health score and qualitative assessments."""

    OPTIMAL_N = (50, 90)
    OPTIMAL_P = (35, 70)
    OPTIMAL_K = (30, 60)
    OPTIMAL_PH = (6.0, 7.5)
    OPTIMAL_TEMP = (18, 32)
    OPTIMAL_RAIN = (80, 250)
    OPTIMAL_HUMIDITY = (50, 80)

    def assess(self, soil: SoilInput) -> SoilHealthResponse:
        npk_score = self._npk_score(soil)
        ph_score = self._ph_score(soil.ph)
        moisture_score = self._moisture_score(soil.humidity)
        climate_score = self._climate_score(soil.temperature, soil.rainfall)

        total = 0.35 * npk_score + 0.25 * ph_score + 0.20 * moisture_score + 0.20 * climate_score
        score = round(min(100, max(0, total)), 1)

        nutrient_analysis = {
            "nitrogen": self._nutrient_detail(soil.nitrogen, self.OPTIMAL_N, "Nitrogen"),
            "phosphorus": self._nutrient_detail(soil.phosphorus, self.OPTIMAL_P, "Phosphorus"),
            "potassium": self._nutrient_detail(soil.potassium, self.OPTIMAL_K, "Potassium"),
        }
        ph_analysis = self._ph_detail(soil.ph)
        fertility_analysis = self._fertility_detail(score, nutrient_analysis, ph_analysis)

        strengths, weaknesses = self._strengths_weaknesses(
            soil, nutrient_analysis, ph_analysis, moisture_score, climate_score
        )
        actions = self._suggested_actions(weaknesses, nutrient_analysis, ph_analysis, soil)

        return SoilHealthResponse(
            score=score,
            nutrient_analysis=nutrient_analysis,
            ph_analysis=ph_analysis,
            fertility_analysis=fertility_analysis,
            strengths=strengths,
            weaknesses=weaknesses,
            suggested_actions=actions,
        )

    def _range_score(self, value: float, optimal: tuple[float, float], span: float) -> float:
        lo, hi = optimal
        if lo <= value <= hi:
            return 100.0
        if value < lo:
            return max(0, 100 - (lo - value) / span * 100)
        return max(0, 100 - (value - hi) / span * 100)

    def _npk_score(self, soil: SoilInput) -> float:
        return (
            self._range_score(soil.nitrogen, self.OPTIMAL_N, 50)
            + self._range_score(soil.phosphorus, self.OPTIMAL_P, 40)
            + self._range_score(soil.potassium, self.OPTIMAL_K, 40)
        ) / 3

    def _ph_score(self, ph: float) -> float:
        return self._range_score(ph, self.OPTIMAL_PH, 3)

    def _moisture_score(self, humidity: float) -> float:
        return self._range_score(humidity, self.OPTIMAL_HUMIDITY, 30)

    def _climate_score(self, temp: float, rainfall: float) -> float:
        t = self._range_score(temp, self.OPTIMAL_TEMP, 15)
        r = self._range_score(rainfall, self.OPTIMAL_RAIN, 100)
        return (t + r) / 2

    def _nutrient_detail(self, value: float, optimal: tuple[float, float], name: str) -> NutrientAnalysis:
        lo, hi = optimal
        if value < lo:
            status = "deficient"
            detail = f"{name} at {value:.0f} is below optimal range ({lo}-{hi})."
        elif value > hi:
            status = "excessive"
            detail = f"{name} at {value:.0f} exceeds optimal range ({lo}-{hi})."
        else:
            status = "optimal"
            detail = f"{name} at {value:.0f} is within optimal range ({lo}-{hi})."
        return NutrientAnalysis(status=status, detail=detail)

    def _ph_detail(self, ph: float) -> NutrientAnalysis:
        if ph < 5.5:
            return NutrientAnalysis(
                status="acidic",
                detail=f"pH {ph:.1f} is strongly acidic; aluminum toxicity risk and P fixation.",
            )
        if ph < 6.0:
            return NutrientAnalysis(
                status="slightly_acidic",
                detail=f"pH {ph:.1f} is slightly acidic; acceptable for acid-tolerant crops.",
            )
        if ph <= 7.5:
            return NutrientAnalysis(
                status="optimal",
                detail=f"pH {ph:.1f} is in the optimal range for most crops (6.0-7.5).",
            )
        return NutrientAnalysis(
            status="alkaline",
            detail=f"pH {ph:.1f} is alkaline; micronutrient availability may be reduced.",
        )

    def _fertility_detail(
        self,
        score: float,
        nutrients: dict[str, NutrientAnalysis],
        ph: NutrientAnalysis,
    ) -> NutrientAnalysis:
        deficient = sum(1 for n in nutrients.values() if n.status == "deficient")
        if score >= 80:
            status = "high"
            detail = "Overall fertility is high with balanced conditions for productive cropping."
        elif score >= 60:
            status = "moderate"
            detail = "Fertility is moderate; targeted amendments can significantly improve yields."
        else:
            status = "low"
            detail = f"Fertility is low with {deficient} deficient nutrients and {ph.status} pH."
        return NutrientAnalysis(status=status, detail=detail)

    def _strengths_weaknesses(
        self,
        soil: SoilInput,
        nutrients: dict[str, NutrientAnalysis],
        ph: NutrientAnalysis,
        moisture_score: float,
        climate_score: float,
    ) -> tuple[list[str], list[str]]:
        strengths: list[str] = []
        weaknesses: list[str] = []

        for key, analysis in nutrients.items():
            if analysis.status == "optimal":
                strengths.append(analysis.detail)
            elif analysis.status in ("deficient", "excessive"):
                weaknesses.append(analysis.detail)

        if ph.status == "optimal":
            strengths.append(ph.detail)
        else:
            weaknesses.append(ph.detail)

        if moisture_score >= 70:
            strengths.append(f"Humidity ({soil.humidity:.0f}%) supports good moisture availability.")
        elif moisture_score < 50:
            weaknesses.append(f"Humidity ({soil.humidity:.0f}%) may limit crop water uptake.")

        if climate_score >= 70:
            strengths.append(
                f"Temperature ({soil.temperature:.1f}°C) and rainfall ({soil.rainfall:.0f} mm) "
                "are within favorable ranges."
            )
        elif climate_score < 50:
            weaknesses.append(
                f"Climate stress: temperature {soil.temperature:.1f}°C, rainfall {soil.rainfall:.0f} mm."
            )

        return strengths[:5], weaknesses[:5]

    def _suggested_actions(
        self,
        weaknesses: list[str],
        nutrients: dict[str, NutrientAnalysis],
        ph: NutrientAnalysis,
        soil: SoilInput,
    ) -> list[str]:
        actions: list[str] = []
        if nutrients["nitrogen"].status == "deficient":
            actions.append("Apply nitrogen fertilizer (urea or organic compost) before sowing.")
        if nutrients["phosphorus"].status == "deficient":
            actions.append("Apply phosphorus (DAP) at planting to support root development.")
        if nutrients["potassium"].status == "deficient":
            actions.append("Apply potash (MOP) to improve stress tolerance and fruit quality.")
        if ph.status in ("acidic", "slightly_acidic"):
            actions.append("Apply agricultural lime at 1-2 t/ha and retest pH after 4 months.")
        elif ph.status == "alkaline":
            actions.append("Consider elemental sulfur or acidifying fertilizers to lower pH.")
        if soil.humidity < 40:
            actions.append("Install drip irrigation and apply mulch to conserve soil moisture.")
        if soil.rainfall > 300:
            actions.append("Improve field drainage and consider raised beds for sensitive crops.")
        if not actions:
            actions.append("Maintain current fertility program with annual soil testing.")
        return actions[:6]
